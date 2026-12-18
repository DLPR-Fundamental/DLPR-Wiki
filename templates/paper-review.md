---
sidebar_position: 10
title: "<논문 약칭>: <한 줄 핵심>"
description: "<논문 제목> 분석 — 텐서 차원 흐름, Fusion 메커니즘, 핵심 수식, 정량 실험/Ablation 및 재현성 평가"
tags: [paper, research]
status: draft
last_verified: 2026-12-18
---

# `<논문 제목>`

| 항목 | 내용 |
| :--- | :--- |
| **학회 / 연도** | `TODO` (예: ICML 2025) |
| **세미나 발표일** | `YYYY-MM-DD` *(해당 시)* |
| **발표 / 기여** | 발표: `이름` · 기여: `이름` |
| **원문 / 코드 / 발표자료** | [Paper](https://arxiv.org/) · [Code](https://github.com/) · [발표 슬라이드 PDF](./slides/YYYYMMDD_slug.pdf) |
| **DLPR 관련 저장소** | [DLPR-Fundamental/...](https://github.com/DLPR-Fundamental/) *(해당 시)* |

---

## 1. 왜 이 논문을 보았는가? (DLPR 관점)

- 이 논문이 해결하려는 기존 방법론의 병목(예: 데이터 희소성, 모달리티 간 Global Context 손실, 행동 분포 평균화 문제)과 우리 연구와의 연결점을 3~4줄로 정리합니다.

---

## 2. 입력·출력 규격 & 텐서 차원 흐름 (Tensor Shape & Fusion Mechanics)

- **입력(Inputs)**: 센서 모달리티, 해상도/FOV, 채널 수, 상태/지시문 차원 명시
- **출력(Outputs)**: 예측 대상(예: Action Chunk $H$, Waypoint $T$, 제어 주기 Hz), 후속 제어기 연결 방식 명시

| 단계 / 모듈 | 입력 Shape | 변환 · 정렬 연산 (Projection / Pooling / Concat / Mask) | 출력 Shape | 설계 의도 |
| :--- | :--- | :--- | :--- | :--- |
| 예: Vision Encoder | `(B, 3, 256, 256)` | ResNet + Spatial AvgPool `(8×8)` + Flatten | `(B, 64, C)` | 시퀀스 길이 고정으로 Attention 비용 제한 |
| 예: Modality Fusion | `(B, L_v, C)`, `(B, L_t, C)` | Linear Adaptor(`d_v → d`) + Pos/Vel Emb + Cross-Attn | `(B, L_v + L_t, d)` | 모달리티 간 차원 통일 및 상호 보완 정렬 |
| 예: Action / Prediction Head | `(B, H, d)` | RMSNorm + Nonlinear MLP Decoder | `(B, H, d_a)` | 비선형 동역학/변위 궤적 복원 |

> **Fusion · 차원 정렬 핵심 요약**: 서로 다른 센서·모달리티의 채널 수($C$), 공간 격자($H \times W$), 시퀀스 길이($L$), 자유도(DoF)를 **구체적으로 어떤 연산(Projection MLP, AvgPool/Upsample, Padding + Availability Mask 등)으로 맞추고 되돌리는지** 빠짐없이 적습니다.

---

## 3. 핵심 아키텍처, 수식 & 설계 의도

```mermaid
flowchart LR
  IN["Inputs (Sensors / State / Language)"] --> ENC["Encoders & Shape Alignment"]
  ENC --> FUSE["Core Fusion / Backbone"]
  FUSE --> HEAD["Prediction Head / Controller"]
```

![<논문 약칭> 핵심 아키텍처 및 텐서 흐름 도식](./img/slug_architecture.png)

### 3.1 핵심 수식 & 변수 정의

- 수식 작성 시 각 기호의 **텐서 차원과 물리적 의미**를 함께 명시합니다.
  - 인라인 수식 예시: $a_t \in \mathbb{R}^{d_a}$, $\mathcal{L}_{\text{diff}} = \mathbb{E}_{t,\epsilon}[\|\epsilon - \epsilon_\theta(x_t, t)\|^2]$

$$
\pi_\theta(a_{t:t+H} \mid o_t, l)
$$

### 3.2 왜 이렇게 설계했는가? (구현 디테일 체크포인트)

- **조건 주입 위치 / 방식**: 예) 왜 Goal이나 Language를 Encoder가 아닌 Decoder/특정 레이어에 넣었는가?
- **상대 변위 vs 절대 좌표 / 정규화 트릭**: 예) QKNorm·RMSNorm·Modality Dropout·중간 레이어(Middle-layer) 선택 근거
- **다운샘플링·업샘플링 / 마스크 처리**: 예) Zero-padding 충돌 방지용 Availability Mask, PAD 토큰 마스킹

---

## 4. 실험 설정 & 정량 결과 (원 수치 표 필수)

- **평가 환경 / 벤치마크**: 시뮬레이터·실제 로봇 플랫폼, 태스크 수, 평가 프로토콜(트라이얼 수, 부분 점수 기준 등)
- **비교 베이스라인 & 지표**: 주요 비교군과 평가 지표(`DS`, `RC`, `Success Rate(%)` 등) 정의

| 모델 / 방법 | 조건 / 벤치마크 A | 조건 / 벤치마크 B | 평균 / 종합 지표 | 핵심 해석 |
| :--- | :---: | :---: | :---: | :--- |
| Baseline 1 | `0.0` | `0.0` | `0.0` | — |
| **제안 모델 (Ours)** | **`0.0`** | **`0.0`** | **`0.0`** | 원 논문/슬라이드 수치 그대로 기재 |

> 정성적 표현("성능이 크게 올랐다")만으로 끝내지 말고, **원 논문이나 발표 슬라이드 표의 실제 숫자**를 옮겨 적습니다. (표 셀 안 KaTeX에 `|` 대신 `\mid` 사용)

---

## 5. Ablation Study & 정성 분석

| Ablation 항목 / 변형 | 변경 내용 | 지표 A | 지표 B | 설계 교훈 |
| :--- | :--- | :---: | :---: | :--- |
| `w/o Component X` | 특정 모듈/임베딩 제거 | `0.0` | `0.0` | 해당 모듈이 성능/안정성에 미치는 구체적 영향 |
| **Full Model** | 기본 설정 | **`0.0`** | **`0.0`** | — |

![<논문 약칭> 주요 실험 및 Ablation 결과 시각화](./img/slug_result.png)

- **정성 분석 / 시각화 인사이트**: Attention map 통계, 실패 케이스, 데이터 스케일링 경향 등 요약

---

## 6. 한계점, 재현성 & DLPR 후속 활용 포인트

- **실제 재현 난이도**: 학습/추론 GPU 요구량, 데이터 규모, 공식 코드 완성도 및 전처리 주의점
- **놓치기 쉬운 한계점**: 평가 시나리오 제약(단기 horizon, 맑은 날씨 등), 물리 정합성, 세미나 토론 포인트
- **DLPR 후속 연결**: 관련 DLPR 실험 저장소 또는 다음 비교 논문/실험 로그와 연결
