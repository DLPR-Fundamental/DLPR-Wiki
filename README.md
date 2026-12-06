# DLPR-Wiki

**DLPR-Fundamental** 팀의 연구·엔지니어링 지식을 축적하고 외부와 소통하기 위한 **순수 마크다운 기반 LLM-Wiki 콘텐츠 저장소(Backend)**입니다.

- **웹사이트 / 블로그 (Frontend, 구축 예정)**: `https://dlpr-fundamental.github.io/`
  - Wiki 웹 경로: `https://dlpr-fundamental.github.io/wiki/`
  - Blog 웹 경로: `https://dlpr-fundamental.github.io/blog/`
- **설계/아키텍처 문서**: [`DLPR-Fundamental/docs`](https://github.com/DLPR-Fundamental/docs)

> 이 저장소에는 웹 프레임워크 코드(`package.json`, React 등)를 두지 않습니다.  
> 팀원과 AI 에이전트는 순수 마크다운 작성과 검증에만 집중하며, Frontend(`DLPR-Fundamental.github.io`)가 `wiki/`와 `blog/`를 소비해 웹사이트로 빌드·배포합니다.

## 디렉토리 구조

```text
DLPR-Wiki/
├── raw/               # [비배포] 원천 메모, 논문 클리핑, 실험/삽질 로그 (Public-safe 필수)
├── wiki/              # [웹 → /wiki/] 사람과 AI가 컴파일한 정제 지식
│   ├── simulators/    #   1차 우선 구축: isaac-sim/
│   ├── papers/        #   논문 분석 (manipulation / autonomous-driving / vision)
│   ├── experiments/   #   재현 로그 & Ablation 결과
│   └── foundations/   #   공통 인프라, 데이터셋 포맷, 학습 파이프라인
├── blog/              # [웹 → /blog/] 외부 소통용 블로그 원문 + authors.yaml
├── templates/         # 새 문서를 빠르게 시작하기 위한 표준 템플릿 5종
├── scripts/           # 순수 Python 3 표준 라이브러리 기반 검증 스크립트 (validate.py)
├── CONTRIBUTING.md    # 팀원 기여 가이드
└── AGENTS.md          # AI 에이전트 작업·검증 규칙
```

## 로컬 검증 방법 (의존성 설치 불필요)

Python 3만 있으면 추가 패키지 설치 없이 PR 전 검증을 바로 실행할 수 있습니다.

```bash
python3 scripts/validate.py
```

검증 항목:
- `wiki/`·`blog/` YAML Frontmatter 필수 필드 및 형식 확인
- `[[wikilink]]` 비호환 문법 차단 및 상대 경로 링크/이미지 유효성 검사
- `wiki/`·`blog/`에서 `raw/` 또는 `templates/`를 참조하는 잘못된 경계 링크 차단
- 대용량 파일(> 2MB) 및 허용되지 않은 바이너리(`.pdf`, `.mp4` 등) 차단
- 명백한 인증키/토큰 패턴 유입 검사

## 기여하기

- 팀원용 안내: [CONTRIBUTING.md](./CONTRIBUTING.md)
- AI 에이전트 규칙: [AGENTS.md](./AGENTS.md)
- 문서 템플릿 모음: [templates/README.md](./templates/README.md)
