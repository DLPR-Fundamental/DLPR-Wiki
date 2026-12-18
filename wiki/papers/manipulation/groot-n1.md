---
sidebar_position: 3
title: "GR00T N1: An Open Foundation Model for Generalist Humanoid Robots"
description: "System 2(Eagle-2 VLM) + System 1(Flow-Matching DiT) 이중 구조와 Data Pyramid 전략을 결합한 NVIDIA 휴머노이드 VLA 분석"
tags: [paper, manipulation, vla, humanoid, flow-matching, groot-n1, seminar-2025]
status: verified
last_verified: 2026-12-17
---

# GR00T N1: An Open Foundation Model for Generalist Humanoid Robots

| 항목 | 내용 |
| :--- | :--- |
| **발표 / 공개** | NVIDIA GTC 2025 |
| **세미나 발표일** | `2025-07-20` |
| **발표 / 기여** | 발표: 강민규 · 참여: 강민규, 신혜주, 정영석 |
| **원문 / 발표자료** | [arXiv:2503.14734](https://arxiv.org/abs/2503.14734) · [발표 슬라이드 PDF](./slides/20250720_groot-n1.pdf) |

---

## 1. 왜 이 논문을 보았는가? (DLPR 관점)

- 로보틱스에는 NLP의 Common Crawl 같은 단일 통합 데이터셋이 없고, 하드웨어·FPS·카메라 구도가 제각각인 소규모 데이터들이 고립되어 있는 **"Data Islands" 문제**가 존재합니다.
- **GR00T N1**은 인간 비디오·합성 비디오(시뮬레이션 + 비디오 생성 모델)·실제 로봇 데이터를 계층화한 **Data Pyramid**와, 저주파 추론(10 Hz) + 고주파 제어(120 Hz)를 결합한 **Dual-System VLA**를 오픈 웨이트(`GR00T-N1-2B`)로 제시해 휴머노이드·양팔 조작의 실질적 표준 아키텍처를 보여줍니다.

---

## 2. Data Pyramid 전략 (이질적 데이터 통합)

| 계층 | 데이터 구성 & 규모 | 직면 문제 | 해결 기법 |
| :--- | :--- | :--- | :--- |
| **Bottom**<br/>Web & Human Videos | **2,517시간** 인간 1인칭/협업 영상 (Ego4D, Ego-Exo4D, Assembly-101, EPIC-KITCHENS, HOI4D, HoloAssist, RH20T-Human) | 명시적 행동 레이블(Action token) 부재 | **VQ-VAE 기반 LAPA (Latent Action Learning)**: 연속 프레임 간 변화를 이산 잠재 행동 토큰으로 학습 |
| **Middle**<br/>Synthetic Data | 물리 시뮬레이션 궤적 + **Neural Trajectories** (`WAN2.1-I2V-14B` 파인튜닝으로 **88h → 827h** 약 10배 증강) | Sim-to-Real 갭 및 반사실(Counterfactual) 데이터 수집 비용 | 초기 프레임 + 새 텍스트 프롬프트로 다중 시점(좌/우/손목) 비디오 생성 후 LAPA·IDM 의사 행동 추출 (1:1 공동 학습) |
| **Top**<br/>Real-World Robot | **GR-1 88.4h** (6.4M frames) + **AgiBot-Alpha** (140K trajectories, 100 robots, 1,979.4h) + **Open X-Embodiment** | 로봇 형태(Embodiment)별 상태/행동 차원 불일치 | **Embodiment-Specific MLP Encoder/Decoder**로 공통 임베딩 공간 정렬 |

---

## 3. Dual-System 아키텍처 & 수식

```mermaid
flowchart LR
  IN["RGB Observations + Language Instruction"] --> S2["System 2: Reasoning (10 Hz)<br/>Eagle-2 VLM (ConvNeXt + SigLIP + SmolLM2)<br/>12th Middle-Layer Embeddings"]
  STATE["Robot Proprioceptive State +<br/>Noised Action + Timestep"] --> ENC["Embodiment-Specific<br/>MLP Encoder"]
  S2 -->|"Cross-Attention (VLM Tokens)"| S1["System 1: Action (120 Hz)<br/>Flow-Matching DiT Blocks (K=4, H=16)"]
  ENC -->|"Self-Attention"| S1
  S1 --> DEC["Embodiment-Specific<br/>MLP Decoder"] --> OUT["16-Step Action Chunk"]
```

### 3.1 System 2 — Vision-Language 추론 모듈 (10 Hz)
- **Eagle-2 VLM 기반**:
  - 단순 장면용 **ConvNeXt**(Dynamic tiling 고해상도 처리)와 복잡 장면용 **SigLIP**(224×224 빠른 V-L 정렬) 듀얼 비전 인코더를 결합합니다.
  - **Pixel Shuffle**로 채널 정보를 공간 차원으로 재배열해 이미지당 **64개 비전 토큰**으로 압축하고, **SmolLM2 LLM**으로 언어와 통합합니다.
- **중간 레이어(12th layer) 임베딩 사용**: 최종 레이어 대신 `GR00T-N1-2B`의 12번째 중간 레이어 표현을 사용했을 때 **추론 속도와 다운스트림 정책 성공률이 모두 향상**되었습니다.

### 3.2 System 1 — Flow-Matching Diffusion Transformer (120 Hz)
- **동작 주기**: 1번 추론에 **$K=4$ 디노이징 스텝**(Forward Euler integration)만으로 **$H=16$ 스텝 Action Chunk**를 실시간(120 Hz) 생성합니다.
- **Flow Matching 목적 함수** (연속 시간 $t \in [0, 1]$, 노이즈 $\epsilon \sim \mathcal{N}(0, I)$, 보간 행동 $a_t = (1-t)\epsilon + t a_0$):

$$
\mathcal{L}_{\text{FM}}(\theta) = \mathbb{E}_{t, a_0, \epsilon}\left[\left\| v_\theta(a_t, t, s, z_{\text{VLM}}) - (a_0 - \epsilon) \right\|^2\right]
$$

- **LAPA (VQ-VAE) 잠재 행동 학습 손실**: 연속 VAE의 Posterior Collapse를 피하기 위해 KL 항을 제거하고 이산 코드북 양자화를 사용합니다.

$$
\mathcal{L}_{\text{VQ}} = \| \hat{x}_{t+\Delta} - x_{t+\Delta} \|^2 + \| \text{sg}[z_e] - e_k \|_2^2 + \beta \| z_e - \text{sg}[e_k] \|_2^2
$$

---

## 4. 주요 실험 결과 (세미나 슬라이드 기준)

### 4.1 Pre-training 제로샷 평가 (실제 로봇 Tabletop)
- **양팔 협업(Left-to-Right Handover)**: **76.6%** (11.5 / 15 trials, 부분 점수 포함)
- **미지 객체-컨테이너 조합(Novel Object-Container)**: **73.3%** (11 / 15 trials)

### 4.2 Post-training 시뮬레이션 & 실제 로봇 비교 (`GR00T-N1-2B`)

| 평가 환경 | GR00T-N1-2B | Diffusion Policy | BC-Transformer | 핵심 인사이트 |
| :--- | :---: | :---: | :---: | :--- |
| **시뮬레이션 3종 평균** *(100 demos/task)* | **45.0%** | 33.4% | 26.4% | 전 벤치마크(RoboCasa · DexMG · GR-1)에서 우위 |
| **GR-1 Tabletop** *(시뮬레이션)* | **50.0%** | 32.7% | - | 베이스라인 대비 **+17.3%p** 향상 |
| **DexMimicGen (DexMG)** | **74.2%** | 68.4% | - | 양팔 정밀 조작에서 가장 큰 격차 확인 |
| **실제 로봇 — 10% 소량 데이터** | **42.6%** | 10.2% | - | **10% 데이터만으로 Diffusion Policy 전체 데이터(46.4%)에 근접** |
| **실제 로봇 — 100% 전체 데이터** | **76.8%** | 46.4% | - | 대규모 사전학습의 압도적 데이터 효율성 입증 |

- **Neural Trajectories 공동 학습 효과**: 실제 궤적과 생성 비디오(1:1 비율)를 함께 post-training하면 데이터 규모 전반에서 **+4.2% ~ +8.8%** 성능이 추가 상승했으며, 고데이터 구간에서는 IDM 의사 행동 라벨이 LAPA 잠재 행동보다 우수했습니다.

---

## 5. 한계 및 DLPR 후속 확인 포인트

- **작업 지평(Horizon) & 환경 제약**: 현재 평가는 주로 **단기(Short-horizon) Tabletop 조작** 중심이며 전신 이동(Full-body mobility) 결합은 아직 범위 밖입니다.
- **합성 데이터 물리 정합성**: 비디오 생성 모델(`WAN2.1-I2V-14B`) 기반 Neural Trajectories는 데이터 증강에 매우 효과적이나(105K GPU hours 투입), 물리 법칙 준수성과 다양성 확보가 향후 과제로 남아 있습니다.
