---
sidebar_position: 1
title: DLPR-Wiki 시작하기
description: DLPR-Fundamental 팀의 순수 마크다운 기반 지식 뱅크 소개 및 활용 안내
tags: [onboarding, guide]
status: active
last_verified: 2026-12-06
---

# DLPR-Wiki 시작하기

**DLPR-Wiki**는 [DLPR-Fundamental](https://github.com/DLPR-Fundamental) 팀이 논문 분석, 시뮬레이터 구축, 실험·Ablation을 수행하며 검증한 실전 지식을 축적하는 **지식 뱅크(LLM-Wiki)**입니다.

## 무엇을 기록하나요?

일반적인 개념 설명이나 공식 문서 요약은 AI가 이미 잘 알고 있습니다.  
DLPR-Wiki는 **AI에게 없는 우리 팀의 검증된 실전 맥락**을 자산으로 남기는 데 집중합니다.

- **재현 가능한 레시피**: 실제 동작을 확인한 버전 조합, Docker/GPU 환경, 실행 명령어
- **삽질과 트러블슈팅 기록**: 공식 문서에 없는 오류 원인과 해결 과정
- **연구 맥락이 담긴 논문·실험 기록**: 왜 이 논문을 보았는지, 재현 결과와 실패 사례(Ablation)

## 지식 축적 및 배포 흐름

```mermaid
flowchart LR
  R["raw/<br/>원천 메모 · 클리핑 · 에러 로그"] -->|"사람 & AI 컴파일 (PR 리뷰)"| W["wiki/<br/>상시 갱신되는 정제 지식"]
  W -->|"외부 스토리텔링"| B["blog/<br/>외부 소통용 기술 블로그"]
  W -->|"표준 Frontmatter · llms.txt"| A["AI Agents<br/>팀 연구 어시스턴트"]
  B -. "기술 세부는 상대 링크로 연결" .-> W
```

## 주요 섹션

- **[Simulators](./simulators/index.md)** — 로보틱스/자율주행 시뮬레이터 가이드 ([Isaac Sim 1차 목차 바로가기](./simulators/isaac-sim/index.md))
- **[Papers](./papers/index.md)** — Manipulation, Autonomous Driving, Vision 논문 분석
- **[Experiments](./experiments/index.md)** — 모델 재현 로그, 벤치마크 및 Ablation 기록
- **[Foundations](./foundations/index.md)** — Docker/GPU, 데이터셋 포맷, 학습 파이프라인 공통 기반

:::tip 기여 방법 및 템플릿 안내
문서 작성 규칙과 PR 절차는 저장소 루트의 [기여 가이드 (CONTRIBUTING.md)](https://github.com/DLPR-Fundamental/DLPR-Wiki/blob/main/CONTRIBUTING.md)에서 확인할 수 있고, 새 문서 양식은 [표준 템플릿 모음 (templates/)](https://github.com/DLPR-Fundamental/DLPR-Wiki/tree/main/templates)에서 복사해 바로 시작할 수 있습니다.
:::
