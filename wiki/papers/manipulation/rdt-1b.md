---
sidebar_position: 2
title: "RDT-1B: A Diffusion Foundation Model for Bimanual Manipulation"
description: "1.2B 규모 Diffusion Transformer와 Unified Action Space로 양팔 로봇 조작 일반화를 달성한 RDT-1B 세미나 분석"
tags: [paper, manipulation, vla, diffusion, rdt-1b, seminar-2025]
status: verified
last_verified: 2026-12-17
---

# RDT-1B: A Diffusion Foundation Model for Bimanual Manipulation

| 항목 | 내용 |
| :--- | :--- |
| **학회 / 연도** | ICML 2025 |
| **세미나 발표일** | `2025-09-07` |
| **발표 / 기여** | 발표: 강민규 · 기여: 정영석, 임정환 |
| **원문 / 발표자료** | [arXiv:2410.07864](https://arxiv.org/abs/2410.07864) · [발표 슬라이드 PDF](./slides/20250907_rdt-1b.pdf) |
| **DLPR 관련 저장소** | [RDT-1B-Ablation](https://github.com/DLPR-Fundamental/RDT-1B-Ablation) · [RoboticsDiffusionTransformer](https://github.com/DLPR-Fundamental/RoboticsDiffusionTransformer) |

---

## 1. 왜 이 논문을 보았는가? (DLPR 관점)

- 양팔 조작(Bimanual Manipulation)은 단일 팔보다 행동 공간 차원이 2배 이상 커서 데이터 희소성이 심하고, 같은 작업을 수행하는 방식도 여러 갈래(Multi-modal distribution)로 갈립니다.
- 기존 결정론적 회귀(Deterministic regression)나 이산 토큰화(VLM action quantization)는 여러 가능 행동의 "평균"을 출력해 **실행 불가능한 동작(Invalid average action)**이나 양자화 오차를 유발합니다.
- **RDT-1B**는 대규모 멀티 로봇 사전학습(1.2B 파라미터)과 연속 확산 모델링(Diffusion Transformer)을 결합해, 적은 타겟 로봇 데이터(< 10K trajectories)만으로도 양팔 제어·정밀 조작·Zero/Few-shot 일반화를 이끌어내는 실전 레퍼런스입니다.

---

## 2. 데이터 전략: 대규모 Pre-training + ALOHA Fine-tuning

| 단계 | 규모 및 구성 | 목적 |
| :--- | :--- | :--- |
| **Pre-training** | **46+ 공개 로봇 데이터셋** (1M+ trajectories, **21 TB**) | 다양한 로봇 형태·작업·모달리티에서 물리적 사전지식(Physical priors) 학습 |
| **Fine-tuning** | **ALOHA 양팔 로봇 6K+ trajectories** (300+ tasks, 100+ objects, 15+ scenes, 지시문 증강) | 목표 양팔 플랫폼(2 grippers + 3 cameras)에 특화된 정밀 조작 정렬 |

---

## 3. 핵심 아키텍처 & 수식

```mermaid
flowchart LR
  subgraph IN["Heterogeneous Multi-Modal Inputs"]
    IMG["Multi-view RGB (Image History)<br/>Frozen SigLIP (1152-D)"]
    TXT["Language Instruction<br/>Frozen T5-XXL (4096-D)"]
    LOW["Proprioception · Noisy Action Chunk · Control Freq<br/>MLP + Fourier Features"]
  end

  IMG -->|"GeLU Adaptor → 2048-D"| DIT["DiT Backbone (1.2B)<br/>RMSNorm · QKNorm<br/>Alternating Condition Injection (ACI)"]
  TXT -->|"GeLU Adaptor → 2048-D"| DIT
  LOW -->|"In-Context Conditioning (2048-D)"| DIT

  DIT -->|"MLP Decoder (Nonlinear)"| ACT["Predicted Action Chunk (H steps)"]
```

### 3.1 이질적 모달리티 인코딩 (Heterogeneity 대응)
- **Frozen Pretrained Encoders**: GPU 메모리 절약과 일반화 유지를 위해 이미지는 **SigLIP**(1152-D), 언어는 **T5-XXL**(4096-D)을 동결 상태로 사용하고, **GeLU Adaptor**를 통해 RDT 공통 토큰 차원 **2048-D**로 사영합니다.
- **저차원 물리 신호**: 고유감각(Proprioception), 노이즈가 섞인 Action Chunk, 제어 주기(Hz)는 고주파 성분 포착을 위해 **MLP + Fourier Features**로 임베딩해 시퀀스 축으로 이어 붙입니다(In-context conditioning).
- **모달리티 불균형 완화**:
  - *Cross-modal 불균형* (시각 토큰 수 $\gg$ 텍스트 토큰 수)으로 텍스트 지시가 무시되는 현상을 막기 위해, 매 레이어 이미지·텍스트를 한꺼번에 넣지 않고 짝수/홀수 레이어마다 교차 주입하는 **Alternating Condition Injection (ACI)**을 적용합니다.
  - *Intra-modal 불균형* (광각 외부 카메라 vs 협각 손목 카메라)과 과적합을 막기 위해 학습 시 각 모달리티를 독립적으로 확률 $p = 0.1$로 마스킹하는 **Modality Dropout**을 적용합니다.

### 3.2 확산 모델링 & 안정화 기법
- **Action Chunking**: 한 번에 $H$ 스텝의 행동 시퀀스를 예측해 의사결정 횟수를 줄이고 오차 누적 및 급격한 행동 튐을 방지합니다.
- **학습 목적 함수**:

$$
\mathcal{L}(\theta) = \mathbb{E}_{t, a_0, \epsilon}\left[\left\|a_0 - f_\theta\left(\sqrt{\bar{\alpha}_t}\,a_0 + \sqrt{1-\bar{\alpha}_t}\,\epsilon,\; t,\; o,\; l\right)\right\|^2\right]
$$

- **QKNorm & RMSNorm**: 로봇 상태/행동 값의 스케일 편차로 인한 Attention·Gradient 폭발을 억제합니다 (평균을 빼지 않는 RMSNorm으로 시계열 대칭성 유지).
- **MLP Decoder**: 선형 헤드 대신 비선형 MLP 디코더를 사용해 비선형 로봇 동역학(Nonlinear dynamics)을 정밀하게 복원합니다.

### 3.3 128-D Unified Action Space
- 서로 다른 자유도(DoF)를 가진 로봇 데이터를 함께 학습하기 위해 모든 로봇의 행동을 **128차원 통합 공간**에 매핑합니다.
- 단순 0-패딩 시 "실제 속도 0"과 "비활성 차원 패딩 0"이 충돌하므로, **유효 차원 여부를 나타내는 Availability Mask를 연결(Concatenate)**해 의미 충돌을 방지합니다.

---

## 4. 주요 실험 및 Ablation 결과 (세미나 핵심 정리)

### 4.1 아키텍처 요소별 Ablation
- **w/o QKNorm & RMSNorm**: 사전학습 없는 환경에서 학습 손실이 발산·진동하며 불안정해짐.
- **w/o MLP Decoder**: 선형 출력 헤드는 정밀·고난도 제어(예: 물 따르기 정량 제어 `Pour Water-L-1/3`)에서 과소적합으로 성공률 하락.
- **w/o ACI (Alternating Condition Injection)**: 이미지와 텍스트를 매 레이어 동시에 주입하면 이미지 토큰이 텍스트 조건을 압도해 지시 이행력 저하.

### 4.2 스케일링 · 사전학습 · 확산 모델링 비교 (Q5 Ablation)

| 모델 변형 | 설명 | 세미나 핵심 결론 |
| :--- | :--- | :--- |
| **RDT (ours)** | 1.2B, Diffusion + Pre-training | Unseen Object/Scene(`Wash Cup`, `Pour Water`), 숫자·손 지정 지시(`1/3`, `2/3`), 정교한 양팔 조작 모두 최고 성능 |
| **RDT (regress)** | Diffusion 제거 (결정론적 매핑) | Multi-modal 행동 분포를 평균화해 정밀 조작·일반화 성능 급락 |
| **RDT (small)** | 166M 파라미터로 축소 | 모델 용량 축소 시 복잡한 작업·지시 일반화 성능 큰 폭 하락 |
| **RDT (scratch)** | 사전학습 없이 처음부터 학습 | **Seen-Unseen 갭이 가장 크게 벌어지며** 미지의 객체/장면에서 일반화 실패 |

---

## 5. 한계 및 DLPR 후속 활용 포인트

- 검증 시뮬레이션 및 실제 로봇 배포 전 단계에서 **Validation MSE와 실제 배포 성능 사이에 양의 상관관계**가 관찰되어 조기 종료(Early stopping) 지표로 활용 가능함을 확인했습니다.
- `DLPR-Fundamental/RDT-1B-Ablation` 저장소의 실험 기록을 정리할 때, 본 문서의 아키텍처·Ablation 기준점을 그대로 baseline으로 연결해 비교할 수 있습니다.
