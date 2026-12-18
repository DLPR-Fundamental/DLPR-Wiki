# DLPR-Wiki 기여 가이드 (CONTRIBUTING)

`DLPR-Wiki`는 **"AI가 이미 알고 있는 교과서 지식"이 아니라, 우리 팀이 직접 실행하고 부딪혀 검증한 실전 레시피·실험 인사이트·연구 맥락**을 축적하는 지식 백엔드입니다.

---

## 1. Public 저장소 안전 수칙 (가장 중요)

`DLPR-Wiki`는 **Public 저장소**입니다.  
`raw/`는 웹사이트에 배포되지 않을 뿐, **GitHub 저장소와 Git 히스토리에서는 전 세계에 그대로 공개**됩니다.

아래 정보는 `raw/`, `wiki/`, `blog/` 어디에도 절대 커밋하지 마세요:
- 사내/내부 전용 Git 서버 URL, 내부 IP 대역, SSH 호스트 정보, 포트/방화벽 구성
- API 키, 토큰, 비밀번호, 인증서
- 공개 권한이 없는 데이터셋 샘플, 미공개 논문/특허 초안, NDA 대상 코드
- 공개를 원하지 않는 개인 식별 정보

---

## 2. `raw/` vs `wiki/` vs `blog/` 역할 구분

| 폴더 | 역할 | 웹 배포 | 작성·갱신 규칙 |
| :--- | :--- | :---: | :--- |
| **`raw/`** | 원천 메모, 논문 클리핑, 에러 로그, 초안 아이디어 | ❌ | 형식 부담 없이 기록. **단, Public-safe 필수 & 바이너리(PDF/영상) 커밋 금지** |
| **`wiki/`** | 사람과 AI가 컴파일한 **주제 중심 정제 지식** | ✅ (`/wiki/`) | 새 사실이 확인되면 **기존 문서를 계속 수정·갱신** |
| **`blog/`** | 외부 소통용 **시점 중심 스토리텔링 포스트** | ✅ (`/blog/`) | 발행 후 고정. 기술 세부는 중복 작성하지 않고 **`../wiki/...md` 상대 링크로 연결** |

---

## 3. 문서 작성 규칙 (Frontend 호환 계약)

이 저장소의 `wiki/`와 `blog/`는 Frontend(`DLPR-Fundamental.github.io`, Docusaurus v3)가 그대로 가져가 빌드합니다. 아래 5가지를 지켜주세요.

1. **표준 마크다운 + YAML Frontmatter 사용**
   - `wiki/` 문서 상단 필수 필드:
     ```yaml
     ---
     title: 문서 제목
     description: 한 줄 요약 (검색 및 AI 인덱스에 사용)
     tags: [isaac-sim, docker]
     status: draft          # draft | active | verified | deprecated
     last_verified: 2026-12-06
     ---
     ```
   - `blog/` 포스트(`blog/YYYY-MM-DD-slug/index.md`) 상단 필수 필드:
     ```yaml
     ---
     title: 블로그 글 제목
     description: 한 줄 요약
     authors: [dlpr-team]   # blog/authors.yaml 에 등록된 키
     tags: [isaac-sim]
     date: 2026-12-06
     ---
     ```
2. **이미지는 문서 옆에 함께 저장 (Co-location)**
   - Wiki: 같은 폴더의 `img/` 아래에 두고 `![설명](./img/diagram.png)`처럼 참조합니다.
   - Blog: 포스트 폴더(`blog/YYYY-MM-DD-slug/`) 안에 두고 `![설명](./cover.png)`처럼 참조합니다.
   - 루트 `/assets/...` 식의 절대 경로나 상위 공유 폴더 참조는 사용하지 마세요.
3. **표준 상대 경로 링크만 사용 (`[[wikilink]]` 금지)**
   - 문서 간 연결은 `[제목](./other-doc.md)` 또는 `[Isaac Sim 개요](../../wiki/simulators/isaac-sim/index.md)` 같은 표준 상대 링크를 사용합니다.
   - **`wiki/`나 `blog/` 안에서 `raw/` 또는 `templates/` 파일을 링크하지 마세요** (웹사이트에는 `raw/`와 `templates/`가 배포되지 않아 빌드가 깨집니다).
4. **Docusaurus 전용 메타 파일(`_category_.json`) 금지**
   - 사이드바 순서는 각 폴더의 `index.md` Frontmatter `sidebar_position`으로만 지정합니다.
5. **대용량/바이너리 파일 커밋 금지 (팀 발표 슬라이드 PDF 예외)**
   - **팀 발표 슬라이드 PDF (`<= 10MB`)**: `wiki/papers/<domain>/slides/` 아래에 영문 소문자 슬러그 파일명(예: `20250907_rdt-1b.pdf`)으로 커밋할 수 있습니다.
   - **원본 논문 PDF & `.pptx` 원본**: 용량 절감을 위해 Git에 커밋하지 않습니다. 원본 논문은 arXiv/공식 URL로 링크하고, `.pptx`·원본 PDF 작업물은 로컬 `raw/papers/presentation/`(`.gitignore` 제외)에 보관합니다.
   - 그 외 이미지(`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.svg`, 최대 2MB)를 제외한 동영상·데이터셋·체크포인트 파일은 커밋하지 말고 외부 링크로 남깁니다.

---

## 4. 2-Track 기여 절차

상황에 맞춰 두 가지 경로 중 편한 쪽으로 기여할 수 있습니다.

### Fast Track — 1분 메모 제보 (로컬 클론 불필요)
실험 중 에러를 해결했거나 공유할 논문 링크가 생겼을 때, 완벽히 정리할 시간이 없다면 먼저 원천 메모만 남깁니다.
1. GitHub의 **[지식 제보 Issue 템플릿](https://github.com/DLPR-Fundamental/DLPR-Wiki/issues/new/choose)**에 메모를 등록하거나, 웹 UI에서 `raw/` 아래에 메모 파일을 추가합니다.
2. 추후 본인이나 담당자가 AI 에이전트(`AGENTS.md` 규칙 기반)에게 *"이 Issue/`raw/` 메모를 `templates/` 양식에 맞춰 `wiki/` PR로 컴파일해줘"*라고 요청해 정식 문서화합니다.

### Direct Track — 웹사이트 바로 수정 / 정식 PR
- **빠른 수정**: 웹사이트(`https://dlpr-fundamental.github.io/wiki`) 각 문서 하단의 **"이 페이지 수정하기"** 버튼을 누르면 바로 GitHub 웹 편집 → PR 생성으로 이어집니다. (PR을 올리면 CI가 `validate.py`와 Docusaurus 실제 빌드까지 자동 검증합니다.)
- **새 문서 작성 (로컬)**:
  1. [templates/README.md](./templates/README.md)에서 목적에 맞는 템플릿을 복사해 시작합니다.
  2. 브랜치에서 작업 후 로컬 검증을 실행합니다.
     ```bash
     git checkout -b docs/isaac-sim-install
     python3 scripts/validate.py
     ```
  3. 검증을 통과하면 PR을 생성하고, PR 체크리스트에서 **직접 실행/원문 검증 여부**를 표시합니다.
     - 아직 직접 실행/확인을 못 한 초안은 `status: draft`로 유지하세요. (웹사이트 문서 상단에 `Draft` / `Verified` 상태와 `last_verified` 날짜가 자동으로 표시됩니다.)
