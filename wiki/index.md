---
sidebar_position: 1
title: DLPR-Wiki 시작하기
description: DLPR-Fundamental 팀의 순수 마크다운 기반 지식 뱅크 구조, 2-Track 기여 흐름 및 검증 생명주기 안내
tags: [onboarding, guide, workflow]
status: active
last_verified: 2026-12-10
---

# DLPR-Wiki 시작하기

**DLPR-Wiki**는 [DLPR-Fundamental](https://github.com/DLPR-Fundamental) 팀이 논문 분석, 시뮬레이터 구축, 실험·Ablation을 수행하며 검증한 실전 지식을 축적하는 **지식 뱅크(LLM-Wiki)**입니다.

## 무엇을 기록하나요?

일반적인 개념 설명이나 공식 문서 요약은 AI가 이미 잘 알고 있습니다.  
DLPR-Wiki는 **AI에게 없는 우리 팀의 검증된 실전 맥락**을 자산으로 남기는 데 집중합니다.

- **재현 가능한 레시피**: 실제 동작을 확인한 버전 조합, Docker/GPU 환경, 실행 명령어
- **삽질과 트러블슈팅 기록**: 공식 문서에 없는 오류 원인과 해결 과정
- **연구 맥락이 담긴 논문·실험 기록**: 왜 이 논문을 보았는지, 재현 결과와 실패 사례(Ablation)

## 지식 관리 전체 워크플로우

```mermaid
flowchart LR
  subgraph S1["1. 수집 · 제보 (2-Track)"]
    I1["Fast Track<br/>Issue 제보 · raw/ 메모"]
    I2["Direct Track<br/>웹 Edit · PR 직접 작성"]
  end

  subgraph S2["2. 지식 백엔드 (DLPR-Wiki)"]
    RAW["raw/<br/>원천 메모 · 웹 미노출"]
    WIKI["wiki/<br/>Draft → Verified 정제 지식"]
    BLOG["blog/<br/>외부 소통용 포스트 원문"]
    RAW -->|"Human + AI Agent<br/>템플릿 컴파일"| WIKI
    WIKI -. "상대 링크 참조" .-> BLOG
  end

  subgraph S3["3. 자동 검증 · 동기화 (CI/CD)"]
    VAL["validate.py +<br/>Docusaurus Dry-run"]
    SYNC["sync-content.mjs<br/>링크 변환 · 배지 · llms.txt"]
    VAL -->|"main 머지"| SYNC
  end

  subgraph S4["4. 퍼블리싱 · 재활용"]
    PW["/wiki<br/>상시 갱신 레퍼런스"]
    PB["/blog<br/>엔지니어링 블로그"]
    PA["/llms.txt<br/>AI 에이전트 컨텍스트"]
  end

  I1 --> RAW
  I2 --> WIKI
  WIKI & BLOG --> VAL
  SYNC --> PW & PB & PA
  PA -. "다음 연구·코딩·초안 작성에 재활용" .-> S2
```

## 2-Track 기여 방식

상황에 따라 부담이 가장 적은 트랙을 선택해 기여할 수 있습니다.

| 트랙 | 언제 쓰나요? | 진행 방법 |
| :--- | :--- | :--- |
| **Fast Track (1분 기록)** | 실험 중 에러 해결, 논문 링크·아이디어가 떠올랐을 때 | [지식 제보 Issue](https://github.com/DLPR-Fundamental/DLPR-Wiki/issues/new/choose)에 메모를 남기거나 `raw/`에 기록 → 이후 본인 또는 AI 에이전트(`AGENTS.md`)가 `wiki/` PR로 컴파일 |
| **Direct Track (정식 PR)** | 기존 문서 오타·버전 보완, 정제된 가이드/블로그 작성 | 웹사이트 하단 **"이 페이지 수정하기"** 클릭(브라우저 바로 수정) 또는 로컬 브랜치에서 `wiki/`·`blog/` PR 생성 |

## 문서 검증 상태 (`status`) 기준

모든 Wiki 문서는 상단에 현재 검증 상태와 최종 확인일(`last_verified`)을 함께 표시합니다.

- **`verified`**: 명령어·환경·수치를 팀원이 직접 실행하거나 원문 대조까지 완료한 신뢰 레시피
- **`active`**: 개요·아카이브 안내·로드맵 등 상시 운영되는 기준 문서
- **`draft`**: 구조 초안이거나 AI가 컴파일한 뒤 아직 직접 실행 검증 전인 문서
- **`deprecated`**: 구버전 환경 등으로 더 이상 권장하지 않는 문서

## 주요 섹션

- **[Simulators](./simulators/index.md)** — 로보틱스/자율주행 시뮬레이터 가이드 ([Isaac Sim 1차 목차 바로가기](./simulators/isaac-sim/index.md))
- **[Papers](./papers/index.md)** — Manipulation, Autonomous Driving, Vision 논문 분석
- **[Experiments](./experiments/index.md)** — 모델 재현 로그, 벤치마크 및 Ablation 기록
- **[Foundations](./foundations/index.md)** — Docker/GPU, 데이터셋 포맷, 학습 파이프라인 공통 기반

:::tip 기여 가이드 및 템플릿
세부 규칙은 [CONTRIBUTING.md](https://github.com/DLPR-Fundamental/DLPR-Wiki/blob/main/CONTRIBUTING.md)를, 복사해 바로 쓸 수 있는 표준 양식 5종은 [templates/](https://github.com/DLPR-Fundamental/DLPR-Wiki/tree/main/templates)를 참고하세요.
:::
