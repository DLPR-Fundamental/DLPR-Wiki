---
sidebar_position: 3
title: "GR00T N1: An Open Foundation Model for Generalist Humanoid Robots"
description: "Data Pyramid(592.9M 프레임)와 System 2(Eagle-2 VLM) + System 1(Flow-Matching DiT)의 텐서 차원 결합·정량 스케일링을 정리한 GR00T N1 상세 분석"
tags: [paper, manipulation, vla, humanoid, flow-matching, groot-n1, seminar-2025]
status: verified
last_verified: 2026-12-18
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

- 로보틱스에는 NLP의 Common Crawl에 해당하는 단일 통합 데이터셋이 없고, **① 규모 파편화(Scale Fragmentation)**, **② FPS·카메라 뷰 불일치(Technical Incompatibility)**, **③ 로봇 형태 차이(Embodiment Diversity)**로 인해 소규모 데이터가 고립된 **"Data Islands" 문제**가 존재합니다.
- **GR00T N1**은 인간 비디오·합성 궤적·실제 로봇 데이터를 계층화한 **Data Pyramid**와, 저주파 의미 추론(**System 2, 10 Hz**) + 고주파 연속 제어(**System 1, 120 Hz**)를 결합한 **Dual-System VLA**(`GR00T-N1-2B`)를 오픈 웨이트로 공개해 휴머노이드·양팔 조작의 표준 참조 아키텍처를 제시합니다.

---

## 2. Data Pyramid 통계 & 텐서 차원 흐름 (Tensor Shape & Alignment)

### 2.1 Pre-training Data Pyramid 전체 규모 (`592.9M` 프레임 · `8,375.7` 시간)

| 계층 | 세부 데이터셋 및 규모 | 총 프레임 / 시간 | 직면 문제 | 해결 기법 |
| :--- | :--- | :---: | :--- | :--- |
| **Bottom**<br/>Web & Human Videos | `Ego4D` (2,144.7h), `Ego-Exo4D` (123.0h), `HoloAssist` (169.6h), `EPIC-KITCHENS` (31.7h), `Assembly-101` (19.3h), `RH20T-Human` (16.3h), `HOI4D` (12.4h) | `181.3M` frames<br/>**`2,517.0 hr`** | 명시적 로봇 행동 레이블 부재 | **VQ-VAE 기반 LAPA**: 연속 프레임 $(x_t, x_{t+H})$ 간 변화를 이산 잠재 행동 토큰 $z_t$로 학습 |
| **Middle**<br/>Synthetic Data | `GR-1 Simulation` (`125.5M` / `1,742.6h`) + **`GR-1 Neural Videos`** (`WAN2.1-I2V-14B` 3K 샘플 파인튜닝, **88h → 827.3h**, 105K GPU-hr) | `149.3M` frames<br/>**`2,569.9 hr`** | Sim-to-Real 갭 및 반사실(Counterfactual) 데이터 비용 | 초기 프레임 + 새 프롬프트로 다중 시점(좌/우/손목) 비디오 생성 후 LAPA·IDM 의사 행동 추출 (`1:1` 공동 학습) |
| **Top**<br/>Real-World Robot | `AgiBot-Alpha` (1,979.4h, 100 robots), `DROID` (428.3h), `RT-1` (338.4h), `Language Table` (195.7h), `Bridge-v2` (111.1h), `GR-1 Teleop` (88.4h), `RoboSet` (78.9h), `RH20T` (62.5h), `MUTEX`, `Plex` | `262.3M` frames<br/>**`3,288.8 hr`** | 로봇 형태(DoF·센서)별 상태/행동 차원 불일치 | **Embodiment-Specific MLP Encoder/Decoder** (`CategorySpecificLinear`)로 공통 임베딩 공간 정렬 |

### 2.2 System 2 & System 1 모듈별 텐서 Shape 정렬 흐름

- **입력(Inputs)**: 다중 시점 RGB 이미지 $I_{\text{raw}}$, 언어 지시문 $T_{\text{tokens}}$, 로봇 고유감각 상태 $q_t = [\text{joint\_pos}, \text{joint\_vel}, \text{eef\_pose}, \text{base\_pos}] \in \mathbb{R}^{d_{\text{state}}^{\text{robot}}}$, 노이즈가 섞인 Action Chunk $A^{\text{noisy}} \in \mathbb{R}^{B \times H \times d_{\text{action}}}$, 확산 타임스텝 $\tau \in \mathbb{R}^B$.
- **출력(Outputs)**: $H = 16$ 스텝 미래 모터 행동 시퀀스 $\hat{A}_{t:t+H-1} \in \mathbb{R}^{B \times 16 \times d_{\text{action}}}$ ($K=4$ 디노이징 스텝, **120 Hz** 제어).

| 단계 / 모듈 | 입력 Shape | 변환 · 정렬 연산 (Pixel Shuffle / Expand / Concat / Pruning) | 출력 Shape | 설계 의도 |
| :--- | :--- | :--- | :--- | :--- |
| **System 2: Vision (Eagle-2)** | `(N, W, H, C)` (`224×224` + Dynamic Tiling) | `ConvNeXt` + `SigLIP-2` → **Pixel Shuffle (`scale_factor=0.5`)**: 채널을 공간으로 재배열 `(N, H/2, W/2, 4C)` + MLP Connector | $I_{\text{tokens}} \in \mathbb{R}^{64 \times d_{\text{visual}}}$ *(프레임당 64 토큰)* | 고해상도 국소 패턴 유지하면서 토큰 수를 64개로 압축 |
| **System 2: LLM (SmolLM2)** | `Concat(I_tokens, T_tokens)` | `SmolLM2` 12층까지만 유지(`layers.pop(-1)`로 상위 레이어 절단) → `eagle_linear` 투영 | $\phi_t \in \mathbb{R}^{(64 + n_{\text{tokens}}) \times d_{\text{hidden}}}$ | **12번째 중간 레이어** 표현으로 속도·성공률 동시 개선 |
| **System 1: State Encoder** | `RobotState_t` $\in \mathbb{R}^{B \times d_{\text{state}}^{\text{robot}}}$ | Embodiment별 2-layer ReLU MLP ($W_2 \text{ReLU}(W_1 x + b_1) + b_2$) | $q_t \in \mathbb{R}^{B \times d_{\text{hidden}}}$ | 이질적 로봇 관절/포즈 차원을 단일 폭으로 정렬 |
| **System 1: Action + Timestep Encoder** | $A^{\text{noisy}} \in \mathbb{R}^{B \times H \times d_{\text{action}}}$, $\tau \in \mathbb{R}^B$ | 1) Category-Specific Linear → $a_{\text{emb}} \in \mathbb{R}^{B \times H \times w}$<br/>2) $\tau$를 **Horizon 축 복제** (`(B,) → (B, H)`) + Sinusoidal Encode → $\tau_{\text{emb}} \in \mathbb{R}^{B \times H \times w}$<br/>3) **채널 Concat** $h_1 = [a_{\text{emb}}, \tau_{\text{emb}}] \in \mathbb{R}^{B \times H \times 2w}$ → $W_2$(`2w→w`, `Swish`) → $W_3$(`w→w`) | $h_3 \in \mathbb{R}^{B \times H \times w}$ | 로봇 카테고리별 행동 차원 정렬 및 매 Horizon 스텝에 확산 시각 조건 결합 |
| **System 1: DiT Blocks (`× N`)** | `[q_t, h_3]` + VLM 조건 $\phi_t$ | 홀수 블록(`idx % 2 == 1`): `Self-Attention` (`encoder_hidden_states=None`)<br/>짝수 블록(`idx % 2 == 0`): `Cross-Attention` (`encoder_hidden_states=φ_t`) | `(B, H, w)` | 행동 시퀀스 내 시간 일관성과 VLM 지각 조건을 교차 통합 |
| **System 1: Action Decoder** | `(B, H, w)` | Embodiment-Specific MLP Decoder | $\hat{A}_{t:t+H-1} \in \mathbb{R}^{B \times 16 \times d_{\text{action}}}$ | 16-Step 연속 모터 제어 명령 출력 |

---

## 3. Dual-System 아키텍처, 수식 & 설계 의도

```mermaid
flowchart LR
  IN["RGB (Dynamic Tiling) + Language"] --> S2["System 2: Eagle-2 VLM (10 Hz)<br/>ConvNeXt + SigLIP-2 + Pixel Shuffle(64 tokens)<br/>SmolLM2 12th Middle-Layer φ_t"]
  STATE["Robot State q_t + Noisy Action A_t^τ + Timestep τ"] --> ENC["Embodiment-Specific MLP<br/>[a_emb, τ_emb] ∈ R^(B×H×2w) → Swish → w"]
  S2 -->|"짝수 블록 Cross-Attention"| S1["System 1: Interleaved DiT (120 Hz)<br/>(K=4 Forward Euler, H=16 Action Chunk)"]
  ENC -->|"홀수 블록 Self-Attention"| S1
  S1 --> DEC["Embodiment-Specific MLP Decoder"] --> OUT["16-Step Motor Action"]
```

![GR00T N1 Dual-System 전체 아키텍처 (System 2 VLM + System 1 DiT)](./img/groot-n1_dual_system.png)

![GR00T N1 Action 및 Timestep 인코더 차원 결합(B×H×2w → Swish)](./img/groot-n1_action_encoder.png)

### 3.1 Flow Matching & LAPA (VQ-VAE) 수식

- **Flow Matching 목적 함수** (Beta 분포 기반 연속 시간 $\tau = \frac{s - \text{Beta}(1.5, 1.0)}{s},\; s=0.999$, 노이즈 $\epsilon \sim \mathcal{N}(0, I)$, 보간 행동 $A_t^\tau = \tau A_t + (1-\tau)\epsilon$):

$$
\mathcal{L}_{\text{fm}}(\theta) = \mathbb{E}_{\tau}\left[\left\| V_\theta\left(\phi_t, A_t^\tau, q_t\right) - (\epsilon - A_t) \right\|^2\right]
$$

- **추론(Forward Euler Integration, $K=4$ steps)**: 랜덤 노이즈 $A_t^0 \sim \mathcal{N}(0, I)$에서 시작해 4스텝 적분만으로 120 Hz 실시간 Action Chunk를 생성합니다.

$$
A_t^{\tau + 1/K} = A_t^\tau + \frac{1}{K} V_\theta\left(\phi_t, A_t^\tau, q_t\right)
$$

- **LAPA (VQ-VAE) 잠재 행동 학습 손실**: 연속 VAE에서 디코더가 너무 강할 때 잠재 변수 $z$를 무시하는 **Posterior Collapse**를 피하기 위해 KL 발산 항을 제거하고 이산 코드북 양자화를 적용합니다.

$$
\mathcal{L}_{\text{VQ}} = \| x_{t+H} - \hat{x}_{t+H} \|_2^2 + \| \text{sg}(z_t) - z_t^{(q)} \|_2^2 + \beta \| z_t - \text{sg}(z_t^{(q)}) \|_2^2
$$

### 3.2 왜 이렇게 설계했는가? (구현 디테일)

- **12번째 중간 레이어(`select_layer = 12`) 선택**: 최종 LLM 레이어 대신 중간 레이어까지만 남기고 뒤 레이어를 제거(`layers.pop(-1)`)해 추론 지연 시간을 줄이면서도 다운스트림 정책 성공률을 높였습니다.
- **Pixel Shuffle (`scale_factor=0.5`)**: CNN/ViT 출력 채널에 압축된 정보를 공간 차원으로 재배열(`view` + `permute`)해 계산 비용 없이 공간 국소성을 보존한 64개 1D 비전 토큰으로 변환합니다.
- **Timestep Horizon 확장(`(B,) → (B, H)`)**: 배치당 스칼라 $\tau$를 액션 호라이즌 길이 $H$로 복제한 뒤 Sinusoidal 인코딩을 씌워 $a_{\text{emb}}$와 `2w` 차원으로 결합하고 `Swish` MLP를 통과시킵니다.

---

## 4. 실험 설정 & 정량 결과 (Pre-training & Post-training)

- **학습 설정**: Global Batch Size `1024`, `60k` steps (단, `DexMimicGen`은 데이터 규모 제약으로 Batch Size `128`).
- **평가 프로토콜**: 시뮬레이션(`RoboCasa` 24 tasks, `DexMG` 9 tasks, `GR-1 Tabletop` 24 tasks)은 마지막 5개 체크포인트 최고점 기준 100회 트라이얼 평균 성공률; 실제 로봇은 4개 범주 13개 태스크(`Pick-and-Place`, `Articulated`, `Industrial`, `Coordination`)에서 10회 트라이얼(부분 점수 `0.5` 포함) 및 `10%` 소량 데이터 효율성 평가.

### 4.1 Pre-training 제로샷 평가 (실제 로봇 Tabletop)

- **양팔 협업(`Left-to-Right Handover`)**: **`76.6%`** (`11.5 / 15` trials)
- **미지 객체-컨테이너 조합(`Novel Object-Container`)**: **`73.3%`** (`11 / 15` trials)

### 4.2 Post-training 시뮬레이션 결과 (`100 demos/task` 기준 & 데이터 스케일링)

| 모델 | `RoboCasa` (24 tasks) | `DexMG` (9 tasks) | `GR-1` (24 tasks) | **시뮬레이션 평균** |
| :--- | :---: | :---: | :---: | :---: |
| `BC-Transformer` | `26.3%` | `53.9%` | `16.1%` | `26.4%` |
| `Diffusion Policy` | `25.6%` | `56.1%` | `32.7%` | `33.4%` |
| **`GR00T-N1-2B`** | **`32.1%`** | **`66.5%`** | **`50.0%`** | **`45.0%`** |

![GR00T N1 시뮬레이션 3종 데이터 스케일링(30/100/300 demos) 비교](./img/groot-n1_sim_scaling.png)

| 벤치마크 / 데모 수 | `Diffusion Policy` (30 / 100 / 300) | **`GR00T-N1-2B` (30 / 100 / 300)** | 비고 |
| :--- | :---: | :---: | :--- |
| **RoboCasa** | `14.7%` / `25.6%` / `43.2%` | **`17.4%` / `32.1%` / `49.6%`** | 데모 수 증가에 따라 가파른 상승 |
| **DexMG** | `23.7%` / `46.9%` / `68.4%` | **`29.6%` / `58.5%` / `74.2%`** | 양팔 정밀 조작 최고 성능 (`74.2%`) |
| **GR-1 Tabletop** | `21.3%` / `32.7%` / `40.4%` | **`43.2%` / `50.0%` / `49.3%`** | 저데이터(30 demos)에서 `+21.9%p` 격차 |

### 4.3 Post-training 실제 로봇 평가 (10% 소량 vs 100% 전체 데이터)

| 모델 (데이터 비율) | `Pick-and-Place` | `Articulated` | `Industrial` | `Coordination` | **실제 로봇 평균** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Diffusion Policy (10%)` | `3.0%` | `14.3%` | `6.7%` | `27.5%` | `10.2%` |
| `Diffusion Policy (Full)` | `36.0%` | `38.6%` | `61.0%` | `62.5%` | `46.4%` |
| `GR00T-N1-2B (10%)` | `35.0%` | `62.0%` | `31.0%` | `50.0%` | `42.6%` |
| **`GR00T-N1-2B (Full)`** | **`82.0%`** | **`70.9%`** | **`70.0%`** | **`82.5%`** | **`76.8%`** |

> **데이터 효율성 핵심**: `GR00T-N1-2B`는 **단 10% 데이터(`42.6%`)만으로** 전체 데이터를 학습한 `Diffusion Policy (Full)`(`46.4%`)에 근접하며, 100% 데이터에서는 `+30.4%p` 압도적 우위를 보입니다.

---

## 5. Neural Trajectories Ablation (LAPA vs IDM 의사 행동)

실제 궤적과 생성 비디오(`WAN2.1-I2V-14B`, 시뮬레이션 태스크당 3k / 실제 로봇 태스크당 100개)를 **1:1 비율로 공동 학습**했을 때의 정량 비교입니다.

| 환경 & 모델 변형 | 세부 조건 A | 세부 조건 B | 세부 조건 C / 전체 평균 | 핵심 결론 |
| :--- | :---: | :---: | :---: | :--- |
| **RoboCasa** *(30 / 100 / 300 demos)* — `Diffusion Policy` | `14.7%` | `25.6%` | `43.2%` | 베이스라인 |
| **RoboCasa** — `GR00T-N1-2B` (Real Only) | `17.4%` | `32.1%` | `49.6%` | 기본 모델 |
| **RoboCasa** — `GR00T-N1-2B + LAPA` | **`21.6%`** | `39.5%` | `52.9%` | 저데이터(`30`)에서 강점 |
| **RoboCasa** — `GR00T-N1-2B + IDM` | `21.2%` | **`40.9%`** | **`56.4%`** | 중·고데이터(`100`, `300`)에서 IDM 라벨 최고 |
| **Real GR-1 (10% data)** — `Diffusion Policy` | Pick&Place `2.0%` | Industrial `6.67%` | Overall `4.07%` | 소량 데이터 학습 실패 |
| **Real GR-1 (10% data)** — `GR00T-N1-2B` | `36.0%` | `31.0%` | `33.78%` | 사전학습 효과 입증 |
| **Real GR-1 (10% data)** — `GR00T-N1-2B + IDM` | **`42.0%`** | **`36.67%`** | **`39.63%`** | 합성 궤적 공동 학습으로 `+5.85%p` 추가 상승 |

---

## 6. 한계점, 재현성 & DLPR 후속 활용 포인트

- **작업 지평(Horizon) & 이동성 제약**: 현재 평가는 주로 **단기(Short-horizon) Tabletop 조작**에 집중되어 있으며, 전신 이동(Full-body mobility)이나 장기 다단계 플래닝과의 결합은 향후 과제입니다.
- **합성 데이터 비용 & 물리 정합성**: `WAN2.1-I2V-14B`로 `827시간` Neural Trajectories를 생성하는 데 **`105K GPU hours`**가 투입되었으며, 생성 영상의 물리 법칙 준수성과 반사실 다양성 확보가 핵심 병목으로 남아 있습니다.
- **DLPR 후속 연결**: `Isaac Sim` 기반 합성 데이터 생성 및 자체 휴머노이드/양팔 파인튜닝 실험 시, 본 문서의 **Category-Specific Linear 정렬**, **12번째 VLM 레이어 추출**, **1:1 합성 데이터 공동 학습 비율**을 참조 기준선으로 활용합니다.
