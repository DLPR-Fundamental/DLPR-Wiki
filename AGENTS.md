# AGENTS.md — AI Agent Rules for DLPR-Wiki (LLM-Wiki Backend)

This repository (`DLPR-Fundamental/DLPR-Wiki`) is the **pure-Markdown LLM-Wiki backend** for `DLPR-Fundamental`.
A separate frontend repository (`DLPR-Fundamental/DLPR-Fundamental.github.io`, Docusaurus v3) consumes `wiki/` and `blog/` to build the public website at `/wiki/` and `/blog/`.

Any AI coding or research agent operating here MUST follow these rules.

## 1. Public-Safety Hard Rule
- This entire repository—including `raw/` and Git commit history—is **PUBLIC**.
- Never write internal/private hostnames, internal IP addresses, credentials, API keys, proprietary repository URLs, or unpublished confidential data/results anywhere in `raw/`, `wiki/`, or `blog/`.
- When distilling notes from internal workspaces, sanitize and generalize environment details (`<HOST_IP>`, `<REGISTRY>`, etc.) before writing here.

## 2. LLM-Wiki Compilation Philosophy
- **Layer 1 (`raw/` & GitHub Issues — Fast Track)**: Uncompiled public-safe raw notes, paper clippings, error logs, and `knowledge-inbox` Issues. Never commit raw paper PDFs, `.pptx` decks, videos, bags, or checkpoints; keep local presentation source archives under `raw/papers/presentation/` (git-ignored) and link official arXiv/code URLs in Markdown.
- **Layer 2 (`wiki/` — Compiled Knowledge)**: Evergreen, topic-oriented knowledge compiled from `raw/` / Issues and verified experience. Focus on **reproducible recipes, verified version matrices, troubleshooting logs, failure/ablation insights, and team-contextualized paper analyses**—not generic textbook summaries. Team presentation slide PDFs (`<= 10 MB`, lowercase ASCII slug filenames) may be stored under `wiki/papers/<domain>/slides/`. Note: the Frontend automatically renders each page's `status` and `last_verified` badge beneath the title.
  - **Paper & Seminar Slide Compilation Standard**: When compiling papers or seminar decks from `raw/papers/presentation/` or `wiki/papers/**/slides/`:
    1. Inspect slide visuals, diagrams, equations, and tables directly — never settle for a high-level text-only skim.
    2. Document exact **Tensor Shapes & Fusion/Alignment Mechanics** (channel matching, sequence concatenation, pooling/upsampling, padding masks, projection MLPs) in a structured table (`templates/paper-review.md`).
    3. Preserve **exact quantitative benchmark & ablation numbers** in Markdown tables rather than qualitative-only summaries.
    4. Capture **"Why this design?"** implementation rationale (conditioning injection point, relative vs absolute targets, normalization/masking tricks, intermediate layer selection).
    5. Extract 1–3 high-value diagrams/plots from the slide PDF into co-located `./img/<slug>_*.png` (`<= 2 MB` each) and embed them in the Markdown document.
    6. Cross-check against the primary paper when slides omit an implementation detail, and never fabricate unverified numbers or shapes.
- **Layer 3 (`blog/` — External Communication)**: Point-in-time storytelling for external communication. Avoid duplicating technical steps already in `wiki/`; link to `../wiki/...md` (or `../../wiki/...md` from nested post folders) instead.
- **No Framework Pollution**: Never add `package.json`, Node/React code, or `_category_.json` to this repository. Keep it 100% pure Markdown + lightweight Python stdlib validation.

## 3. Verification & Anti-Hallucination Rules
- Never fabricate version compatibility claims, benchmark numbers, CLI flags, or error logs.
- Use `status: draft` whenever commands or findings have **not** been directly executed or verified against primary sources.
- Mark unverified placeholders clearly as `TODO`.
- When linking from `raw/` to `wiki/` is requested, never create links in the reverse direction (`wiki/` or `blog/` MUST NEVER link to `raw/` or `templates/`).

## 4. Formatting & Link Contract (Frontend-Safe)
- Required frontmatter for `wiki/**/*.md`:
  ```yaml
  ---
  title: Clear Page Title
  description: One-sentence summary for search and AI index
  tags: [domain, topic]
  status: draft # draft | active | verified | deprecated
  last_verified: YYYY-MM-DD
  ---
  ```
- Required frontmatter for `blog/` posts (`blog/YYYY-MM-DD-slug/index.md`):
  ```yaml
  ---
  title: Post Title
  description: One-sentence summary
  authors: [dlpr-team]
  tags: [topic]
  date: YYYY-MM-DD
  ---
  ```
- Use standard relative Markdown links (`[title](./file.md)`). **Never** use `[[wikilink]]` syntax.
- Co-locate images next to the Markdown file (`./img/foo.png` for `wiki/`, `./cover.png` for `blog/` posts). Never use root-relative `/img/...` or `/assets/...` paths.
- Keep `AGENTS.md` / `CONTRIBUTING.md` rules intact when updating content.

## 5. Mandatory Validation Before Finishing
Always run the validation suite before concluding work:

```bash
python3 scripts/validate.py
```

All checks (frontmatter schema, relative links, boundary rules, binary/size limits, and secret-pattern scan) must pass with zero errors.
