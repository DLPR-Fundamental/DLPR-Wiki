---
sidebar_position: 3
title: 논문 분석 & 세미나 아카이브 (Papers)
description: DLPR-Fundamental 팀의 Manipulation, Autonomous Driving, Foundation Models, Vision 논문 분석 및 세미나 발표 아카이브
tags: [papers, research, seminar]
status: active
last_verified: 2026-12-17
---

# 논문 분석 & 세미나 아카이브 (Papers)

단순 논문 번역이나 초록 요약이 아니라, **우리 연구에 왜 중요한지 · 핵심 수식/구조 · 재현 난이도와 한계점**을 중심으로 팀 세미나 발표 자료와 함께 정리합니다.

## 도메인별 분류

| 도메인 | 편수 | 관련 DLPR-Fundamental 저장소 | 바로가기 |
| :--- | :---: | :--- | :--- |
| **Manipulation & VLA** | 9 | `RoboticsDiffusionTransformer`, `RDT-1B-Ablation`, `lerobot`, `r3m` | [Manipulation & VLA](./manipulation/index.md) |
| **Autonomous Driving** | 5 | `TCP`, `e2etransfuser`, `end-to-end-driving` | [Autonomous Driving](./autonomous-driving/index.md) |
| **Foundation & Generative Models** | 7 | - | [Foundation & Generative Models](./foundation-models/index.md) |
| **Vision & Optimization** | 3 | `sparsevit` | [Vision & Optimization](./vision/index.md) |

---

## DLPR 세미나 발표 아카이브 (2024.10 ~ 2026.01, 최신순 24편)

> **자료 운영 원칙**: 원본 논문 PDF와 편집용 `.pptx`는 로컬 `raw/papers/presentation/`(비추적)에 보관하고, 웹에는 **마크다운 컴파일 본문 + arXiv/코드 링크 + 팀 발표 슬라이드 PDF**만 연결합니다.

| 발표일 | 논문 | 도메인 | 발표자 | 링크 / 자료 |
| :---: | :--- | :--- | :--- | :--- |
| `2026-01-25` | mHC | Foundation Models | 강민규 | 정리 예정 |
| `2026-01-04` | VL-JEPA | Foundation Models | 임정환 | 정리 예정 |
| `2026-01-04` | Titans | Foundation Models | 신혜주 | 정리 예정 |
| `2025-12-14` | TinyVLA | Manipulation | 김민정 | 정리 예정 |
| `2025-11-23` | Stable Diffusion | Foundation Models | 강민규 | 정리 예정 |
| `2025-11-23` | Freeze-Omni | Foundation Models | 임정환 | 정리 예정 |
| `2025-11-02` | DiT | Foundation Models | 신혜주 | 정리 예정 |
| `2025-09-28` | SmolVLA | Manipulation | 신혜주, 강민규, 정영석 | 정리 예정 |
| `2025-09-28` | RLAIF vs RLHF | Foundation Models | 임정환 | 정리 예정 |
| `2025-09-07` | **[RDT-1B](./manipulation/rdt-1b.md)** | Manipulation | 강민규, 정영석, 임정환 | [arXiv](https://arxiv.org/abs/2410.07864) · [슬라이드 PDF](./manipulation/slides/20250907_rdt-1b.pdf) · [DLPR Repo](https://github.com/DLPR-Fundamental/RDT-1B-Ablation) |
| `2025-09-07` | UniPi | Manipulation | 김민정 | 정리 예정 |
| `2025-08-10` | RIP / AdaRIP | Autonomous Driving | 정영석, 강민규 | 정리 예정 |
| `2025-07-20` | **[GR00T N1](./manipulation/groot-n1.md)** | Manipulation | 강민규, 신혜주, 정영석 | [arXiv](https://arxiv.org/abs/2503.14734) · [슬라이드 PDF](./manipulation/slides/20250720_groot-n1.pdf) |
| `2025-07-20` | LAPA | Manipulation | 신혜주, 강민규, 정영석 | 정리 예정 |
| `2025-06-29` | TCP | Autonomous Driving | 정영석 | [DLPR Repo](https://github.com/DLPR-Fundamental/TCP) · 정리 예정 |
| `2025-06-08` | Eureka | Manipulation | 강민규 | 정리 예정 |
| `2025-05-18` | VoxelMorph | Vision | 김민정 | 정리 예정 |
| `2025-05-18` | SparseViT | Vision | 신혜주 | [DLPR Repo](https://github.com/DLPR-Fundamental/sparsevit) · 정리 예정 |
| `2025-04-20` | VIP | Manipulation | 정영석 | 정리 예정 |
| `2025-04-20` | R3M | Manipulation | 임정환 | [DLPR Repo](https://github.com/DLPR-Fundamental/r3m) · 정리 예정 |
| `2025-03-30` | AutoBalance | Vision | 박종일 | 정리 예정 |
| `2025-03-09` | SDC & Multi-Task | Autonomous Driving | 정영석 | [DLPR Repo](https://github.com/DLPR-Fundamental/end-to-end-driving) · 정리 예정 |
| `2025-01-19` | LMDrive | Autonomous Driving | 정영석 | 정리 예정 |
| `2024-10-20` | **[TransFuser](./autonomous-driving/transfuser.md)** | Autonomous Driving | 정영석 | [arXiv](https://arxiv.org/abs/2104.09224) · [슬라이드 PDF](./autonomous-driving/slides/20241020_transfuser.pdf) · [DLPR Repo](https://github.com/DLPR-Fundamental/e2etransfuser) |

---

## 작성 규칙

- 새 논문 분석은 도메인 폴더(`manipulation/`, `autonomous-driving/`, `foundation-models/`, `vision/`) 아래 `<paper-slug>.md`로 추가합니다.
- 팀 발표 슬라이드 PDF(`<= 10 MB`)는 해당 도메인 폴더의 `slides/` 아래에 영문 소문자 슬러그 파일명으로 저장하고 상대 링크로 연결합니다.
- 작성 양식은 저장소 루트의 [논문 분석 템플릿](https://github.com/DLPR-Fundamental/DLPR-Wiki/blob/main/templates/paper-review.md)을 참고하세요.
