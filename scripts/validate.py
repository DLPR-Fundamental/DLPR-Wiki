#!/usr/bin/env python3
"""
Pure Python 3 standard-library validator for DLPR-Wiki (LLM-Wiki Backend).

Validates:
1. No frontend framework pollution (package.json, _category_.json, etc.).
2. File size (<= 2 MB) and banned binary extensions across content folders.
3. Public-safety secret/leak patterns.
4. YAML frontmatter schema for wiki/**/*.md and blog/**/*.md.
5. Author key consistency against blog/authors.yaml.
6. Standard relative Markdown links, co-located images, no [[wikilink]],
   and no boundary-crossing links into raw/ or templates/.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_FILE_BYTES = 2 * 1024 * 1024  # 2 MB
MAX_SLIDE_PDF_BYTES = 10 * 1024 * 1024  # 10 MB for team presentation PDFs under wiki/papers/**/slides/
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
BANNED_BINARY_EXTENSIONS = {
    ".pdf",
    ".pptx",
    ".ppt",
    ".key",
    ".mp4",
    ".mov",
    ".avi",
    ".mkv",
    ".webm",
    ".bag",
    ".mcap",
    ".db3",
    ".pt",
    ".pth",
    ".ckpt",
    ".safetensors",
    ".onnx",
    ".zip",
    ".tar",
    ".gz",
    ".7z",
}

FORBIDDEN_ROOT_ENTRIES = {
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "node_modules",
    "docusaurus.config.ts",
    "docusaurus.config.js",
    "sidebars.ts",
    "sidebars.js",
    "tsconfig.json",
}

VALID_WIKI_STATUSES = {"draft", "active", "verified", "deprecated"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FRONTMATTER_RE = re.compile(r"^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)")
WIKILINK_RE = re.compile(r"\[\[[^\]\n]+\]\]")
MD_LINK_RE = re.compile(r"(!?)\[[^\]]*\]\(([^)\n]+)\)")

SECRET_PATTERNS = [
    ("Private key block", re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")),
    ("GitHub classic PAT", re.compile(r"\bghp_[A-Za-z0-9]{30,}\b")),
    ("GitHub fine-grained PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("OpenAI-style secret key", re.compile(r"\bsk-[A-Za-z0-9]{30,}\b")),
    ("Internal enterprise host", re.compile(r"mod\.lge\.com", re.IGNORECASE)),
]


def parse_frontmatter(text: str) -> tuple[dict[str, object] | None, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, text
    raw_yaml = match.group(1)
    body = text[match.end() :]
    meta: dict[str, object] = {}
    current_list_key: str | None = None

    for line in raw_yaml.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        list_item = re.match(r"^\s+-\s+(.*)$", line)
        if list_item and current_list_key:
            val = list_item.group(1).strip().strip("'\"")
            existing = meta.get(current_list_key)
            if isinstance(existing, list) and val:
                existing.append(val)
            continue

        kv = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not kv:
            current_list_key = None
            continue

        key, raw_val = kv.group(1), kv.group(2).strip()
        if raw_val == "":
            meta[key] = []
            current_list_key = key
        elif raw_val.startswith("[") and raw_val.endswith("]"):
            inner = raw_val[1:-1].strip()
            items = [
                item.strip().strip("'\"")
                for item in inner.split(",")
                if item.strip()
            ]
            meta[key] = items
            current_list_key = None
        else:
            meta[key] = raw_val.strip("'\"")
            current_list_key = None

    return meta, body


def strip_code_blocks_and_spans(markdown: str) -> str:
    """Remove fenced code blocks and inline code spans before scanning links."""
    lines: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in markdown.splitlines():
        stripped = line.lstrip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            elif marker[0] == fence_char and len(marker) >= fence_len and stripped[len(marker) :].strip() == "":
                in_fence = False
                continue
        if not in_fence:
            lines.append(line)

    no_fences = "\n".join(lines)
    return re.sub(r"`[^`\n]+`", "", no_fences)


def load_blog_authors(authors_path: Path, errors: list[str]) -> set[str]:
    if not authors_path.exists():
        errors.append("blog/authors.yaml: missing author profile file")
        return set()
    authors: set[str] = set()
    for line in authors_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(?:#.*)?$", line)
        if match:
            authors.add(match.group(1))
    if not authors:
        errors.append("blog/authors.yaml: no author entries found")
    return authors


def check_framework_purity(errors: list[str]) -> None:
    for entry in FORBIDDEN_ROOT_ENTRIES:
        if (ROOT / entry).exists():
            errors.append(
                f"{entry}: frontend framework artifact found in pure-Markdown backend"
            )
    for cat_file in ROOT.rglob("_category_.json"):
        if ".git" in cat_file.parts:
            continue
        rel = cat_file.relative_to(ROOT).as_posix()
        errors.append(
            f"{rel}: _category_.json is Docusaurus-specific; use index.md frontmatter instead"
        )


def is_allowed_slide_pdf(path: Path) -> bool:
    if path.suffix.lower() != ".pdf" or path.parent.name != "slides":
        return False
    papers_root = (ROOT / "wiki" / "papers").resolve()
    return papers_root in path.resolve().parents


def load_gitignored_paths(paths: list[Path]) -> set[Path]:
    if not paths or not (ROOT / ".git").exists():
        return set()
    rel_map: dict[str, Path] = {}
    for p in paths:
        try:
            rel_map[p.relative_to(ROOT).as_posix()] = p
        except ValueError:
            continue
    if not rel_map:
        return set()
    payload = "\0".join(rel_map.keys()) + "\0"
    try:
        proc = subprocess.run(
            ["git", "-C", str(ROOT), "check-ignore", "-z", "--stdin"],
            input=payload.encode("utf-8"),
            capture_output=True,
            check=False,
        )
    except OSError:
        return set()
    if proc.returncode not in (0, 1):
        return set()
    ignored: set[Path] = set()
    for entry in proc.stdout.decode("utf-8", errors="replace").split("\0"):
        if entry and entry in rel_map:
            ignored.add(rel_map[entry])
    return ignored


def check_files_and_secrets(errors: list[str]) -> int:
    checked = 0
    content_dirs = [ROOT / name for name in ("raw", "wiki", "blog", "templates")]
    content_files = [
        path
        for base in content_dirs
        if base.exists()
        for path in sorted(base.rglob("*"))
        if path.is_file()
    ]
    all_files = [
        path
        for path in sorted(ROOT.rglob("*"))
        if path.is_file() and ".git" not in path.parts
    ]
    ignored_files = load_gitignored_paths(all_files)

    for path in content_files:
        if path in ignored_files:
            continue
        checked += 1
        rel = path.relative_to(ROOT).as_posix()
        size = path.stat().st_size
        ext = path.suffix.lower()

        if is_allowed_slide_pdf(path):
            if size > MAX_SLIDE_PDF_BYTES:
                errors.append(
                    f"{rel}: slide PDF size {size / (1024 * 1024):.2f} MB exceeds 10.00 MB limit"
                )
            continue

        if size > MAX_FILE_BYTES:
            errors.append(
                f"{rel}: file size {size / (1024 * 1024):.2f} MB exceeds 2.00 MB limit"
            )
        if ext in BANNED_BINARY_EXTENSIONS:
            errors.append(
                f"{rel}: binary extension '{ext}' is not allowed in Git; store an external URL instead"
            )

    for path in all_files:
        if path in ignored_files:
            continue
        if path == Path(__file__).resolve():
            continue
        if path.suffix.lower() in IMAGE_EXTENSIONS | BANNED_BINARY_EXTENSIONS:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(ROOT).as_posix()
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: detected forbidden pattern ({label})")
    return checked


def check_links(
    md_file: Path,
    body: str,
    zone: str,
    wiki_root: Path,
    blog_root: Path,
    errors: list[str],
) -> None:
    rel = md_file.relative_to(ROOT).as_posix()
    cleaned = strip_code_blocks_and_spans(body)

    for match in WIKILINK_RE.finditer(cleaned):
        errors.append(
            f"{rel}: non-standard wikilink syntax '{match.group(0)}' is forbidden; use relative Markdown links"
        )

    for match in MD_LINK_RE.finditer(cleaned):
        is_image = match.group(1) == "!"
        raw_target = match.group(2).strip()
        if raw_target.startswith("<") and ">" in raw_target:
            raw_target = raw_target[1 : raw_target.index(">")].strip()
        else:
            raw_target = raw_target.split()[0]

        if raw_target.startswith(("http://", "https://", "mailto:", "tel:")):
            continue

        path_part = raw_target.split("#", 1)[0].split("?", 1)[0].strip()
        if not path_part:
            continue

        if path_part.startswith("/"):
            errors.append(
                f"{rel}: root-relative path '{raw_target}' is forbidden; use relative paths"
            )
            continue

        resolved = (md_file.parent / path_part).resolve()
        try:
            resolved_rel = resolved.relative_to(ROOT.resolve()).as_posix()
        except ValueError:
            errors.append(f"{rel}: link '{raw_target}' escapes repository root")
            continue

        if not resolved.exists():
            errors.append(f"{rel}: broken relative link '{raw_target}' -> '{resolved_rel}'")
            continue

        in_wiki = resolved == wiki_root.resolve() or wiki_root.resolve() in resolved.parents
        in_blog = resolved == blog_root.resolve() or blog_root.resolve() in resolved.parents

        if zone == "wiki" and not in_wiki:
            errors.append(
                f"{rel}: wiki page links outside wiki/ to '{resolved_rel}' (raw/ and templates/ are not deployed)"
            )
        elif zone == "blog":
            if is_image and not in_blog:
                errors.append(
                    f"{rel}: blog image '{raw_target}' must be co-located inside blog/ (resolved to '{resolved_rel}')"
                )
            elif not is_image and not (in_wiki or in_blog):
                errors.append(
                    f"{rel}: blog post links outside wiki/ and blog/ to '{resolved_rel}'"
                )


def validate_wiki(wiki_root: Path, blog_root: Path, errors: list[str]) -> int:
    if not wiki_root.exists():
        errors.append("wiki/: missing directory")
        return 0
    files = sorted(list(wiki_root.rglob("*.md")) + list(wiki_root.rglob("*.mdx")))
    for md_file in files:
        rel = md_file.relative_to(ROOT).as_posix()
        text = md_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        if meta is None:
            errors.append(f"{rel}: missing YAML frontmatter block")
            continue

        for field in ("title", "description", "tags", "status", "last_verified"):
            val = meta.get(field)
            if not val:
                errors.append(f"{rel}: missing required frontmatter field '{field}'")

        status = meta.get("status")
        if isinstance(status, str) and status not in VALID_WIKI_STATUSES:
            errors.append(
                f"{rel}: invalid status '{status}' (expected one of {sorted(VALID_WIKI_STATUSES)})"
            )

        last_verified = meta.get("last_verified")
        if isinstance(last_verified, str) and not DATE_RE.match(last_verified):
            errors.append(
                f"{rel}: last_verified '{last_verified}' must follow YYYY-MM-DD format"
            )

        check_links(md_file, body, "wiki", wiki_root, blog_root, errors)
    return len(files)


def validate_blog(
    blog_root: Path, wiki_root: Path, known_authors: set[str], errors: list[str]
) -> int:
    if not blog_root.exists():
        errors.append("blog/: missing directory")
        return 0
    files = sorted(
        p
        for p in list(blog_root.rglob("*.md")) + list(blog_root.rglob("*.mdx"))
        if p.name.lower() != "readme.md"
    )
    for md_file in files:
        rel = md_file.relative_to(ROOT).as_posix()
        text = md_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        if meta is None:
            errors.append(f"{rel}: missing YAML frontmatter block")
            continue

        for field in ("title", "description", "authors", "tags", "date"):
            val = meta.get(field)
            if not val:
                errors.append(f"{rel}: missing required frontmatter field '{field}'")

        date_val = meta.get("date")
        if isinstance(date_val, str) and not DATE_RE.match(date_val):
            errors.append(f"{rel}: date '{date_val}' must follow YYYY-MM-DD format")

        authors_val = meta.get("authors")
        if isinstance(authors_val, str):
            author_list = [authors_val]
        elif isinstance(authors_val, list):
            author_list = [str(a) for a in authors_val]
        else:
            author_list = []

        for author in author_list:
            if known_authors and author not in known_authors:
                errors.append(
                    f"{rel}: author '{author}' is not defined in blog/authors.yaml"
                )

        if "<!-- truncate -->" not in body:
            errors.append(
                f"{rel}: missing '<!-- truncate -->' marker required for clean blog excerpts"
            )

        check_links(md_file, body, "blog", wiki_root, blog_root, errors)
    return len(files)


def main() -> int:
    errors: list[str] = []
    wiki_root = ROOT / "wiki"
    blog_root = ROOT / "blog"

    check_framework_purity(errors)
    file_count = check_files_and_secrets(errors)
    known_authors = load_blog_authors(blog_root / "authors.yaml", errors)
    wiki_count = validate_wiki(wiki_root, blog_root, errors)
    blog_count = validate_blog(blog_root, wiki_root, known_authors, errors)

    if errors:
        print("[validate] FAILED with errors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"[validate] PASSED: {wiki_count} wiki docs, {blog_count} blog posts, "
        f"{file_count} content files checked."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
