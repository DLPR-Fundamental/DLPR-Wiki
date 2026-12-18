---
sidebar_position: 2
title: "RDT-1B: A Diffusion Foundation Model for Bimanual Manipulation"
description: "1.2B 규모 Diffusion Transformer, 128-D Unified Action Space, 이질적 모달리티 차원 정렬 및 ACI로 양팔 로봇 조작 일반화를 달성한 RDT-1B 상세 분석"
tags: [paper, manipulation, vla, diffusion, rdt-1b, seminar-2025]
status: verified
last_verified: 2026-12-18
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

- 양팔 조작(Bimanual Manipulation)은 단일 팔 대비 행동 공간 차원이 2배 이상 커서 **데이터 희소성**이 심각하고, 같은 작업을 완료하는 경로가 여러 갈래인 **Multi-modal action distribution**을 가집니다.
- 기존 결정론적 회귀(`L2` 평균 예측)는 여러 유효 모드(Mode 1, Mode 2, ...)의 평균을 내어 **실행 불가능한 행동(Invalid average action)**을 만들고, VLM 기반 이산 토큰화는 연속 제어에서 **양자화 오차**와 양팔 비협응을 유발합니다.
- **RDT-1B**는 **1.2B 규모 Diffusion Transformer**, **물리적으로 해석 가능한 128-D Unified Action Space**, **이질적 모달리티 토큰 차원 정렬(2048-D) 및 Alternating Condition Injection(ACI)**을 결합해 적은 타겟 데이터(`< 10K` trajectories)만으로도 양팔 정밀 제어와 Zero/Few-shot 일반화를 달성합니다.

---

## 2. 데이터 전략 & 128-D Unified Action Space · 텐서 차원 흐름

### 2.1 Pre-training & ALOHA Fine-tuning 규모

| 단계 | 규모 및 구성 | 핵심 비율 / 세부 구성 | 목적 |
| :--- | :--- | :--- | :--- |
| **Pre-training** | **46+ 공개 로봇 데이터셋** (`1M+` trajectories, **`21 TB`**) | `RH20T` (10.99%), `DROID` (10.06%), `RT-1` (9.00%), `BridgeData V2` (7.44%), `BC-Z` (6.91%), `ManiSkill` (5.78%), `Aloha` (4.98%) 등 | 다양한 로봇 형태·작업·모달리티에서 물리적 사전지식(Physical priors) 학습 |
| **Fine-tuning** | **ALOHA 양팔 로봇 `6K+` trajectories** (`300+` tasks, `100+` objects, `15+` scenes, `3M+` frames) | 6-DoF 관절 위치·속도 + 3개 카메라 뷰(외부, 좌손목, 우손목) + 지시문 확장/단순화 증강 | 목표 양팔 플랫폼에 특화된 정밀 조작 및 지시문 이해 정렬 |

### 2.2 128-D Unified Action Space & Zero-Padding 충돌 방지

서로 다른 자유도(Single-Arm EEF, Dual-Arm Joints, Mobile Base)의 로봇을 하나의 백본에 태우기 위해 모든 고유감각 상태 $z_t$와 행동 $a_t \subseteq z_{t+1}$를 **물리적 의미가 고정된 128차원 통합 공간**에 매핑합니다.

| 인덱스 범위 | 할당 물리량 | 차원 수 | 비고 |
| :--- | :--- | :---: | :--- |
| `[0, 10)` ~ `[45, 50)` | **Right Arm** (관절 위치 10, 그리퍼 5, 관절 속도 10, 그리퍼 속도 5, EEF 위치 3, 6D 자세 6, 선속도 3, 각속도 3, 예약 5) | `50` | 우측 팔 전체 운동학 표현 |
| `[50, 60)` ~ `[95, 100)` | **Left Arm** (Right Arm과 동일 구조) | `50` | 좌측 팔 전체 운동학 표현 |
| `[100, 103)` | **Mobile Base** (평면 선속도 $v \in \mathbb{R}^2$, 요 각속도 $\omega \in \mathbb{R}^1$) | `3` | 이동형 양팔 플랫폼 대응 |
| `[103, 128)` | **Reserved** | `25` | 추가 관절/확장용 예약 슬롯 |

![RDT-1B 128-D Unified Action Space 인덱스 매핑 구조](./img/rdt-1b_unified_action_space.png)

> **Semantic Collision 방지 (Availability Mask 결합)**: 미사용 차원을 단순히 `0`으로 패딩하면 *"실제 관절 속도가 0인 상태"*와 *"해당 로봇에 없는 차원이라 패딩한 0"*을 구분할 수 없습니다. RDT는 유효 차원 마스크 $m^a, m^z \in \{0, 1\}^{128}$를 채널 축으로 이어 붙여 **`256-D` 입력**($\tilde{a}_t = [a_t^{\text{pad}}; m^a] \in \mathbb{R}^{256}$, $\tilde{z}_t = [z_t^{\text{pad}}; m^z] \in \mathbb{R}^{256}$)으로 만든 뒤 인코더에 넣습니다.

### 2.3 모달리티별 인코더·어댑터 및 토큰 차원 흐름 ($d = 2048$)

- **입력(Inputs)**: 언어 지시문 $\ell$, 이미지 히스토리 $X_{t-T_{\text{img}}+1:t}$ ($T_{\text{img}} = 2$, $N_{\text{cam}} = 3$), 고유감각 상태 $z_t \in \mathbb{R}^{128}$, 제어 주기 $c \in \mathbb{R}$, 노이즈가 섞인 Action Chunk $\tilde{A}_{t:t+T_a}$ ($T_a = 64$), 확산 타임스텝 $k$.
- **출력(Outputs)**: $T_a = 64$ 스텝 미래 행동 시퀀스 $\hat{A}_{t:t+T_a} \in \mathbb{R}^{64 \times d_a}$.

| 모달리티 / 단계 | 원천 인코더 (Trainable) | Adaptor / 정렬 연산 | RDT 내부 토큰 Shape | 설계 의도 |
| :--- | :--- | :--- | :--- | :--- |
| **Language** | Frozen `T5-XXL` (`N`) | 2-layer GeLU MLP ($\mathbb{R}^{4096} \to \mathbb{R}^{2048}$) + Attention PAD Mask + Dropout(`p=0.1`) | $\tilde{L} \in \mathbb{R}^{L_\ell \times 2048}$ | GPU 메모리 절약 및 일반화 유지, PAD 토큰 가림 |
| **Image (Multi-View)** | Frozen `SigLIP` (`N`) | 2-layer GeLU MLP ($\mathbb{R}^{1152} \to \mathbb{R}^{2048}$) + 다차원 Grid PosEnc $\Phi_{\text{grid}}(i,j,p)$ | $\tilde{V} \in \mathbb{R}^{(T_{\text{img}} N_{\text{cam}} N_{\text{patch}}) \times 2048}$ | 시간($i$)·카메라($j$)·패치($p$) 위치 구분 |
| **Low-Dim (State/Action/Freq/Step)** | Dedicated MLP + Fourier (`Y`) | 3-layer MLP(`256 → 2048`) 등 + 길이 축 Concat (`In-context conditioning`) + PosEnc | $U_t \in \mathbb{R}^{(1 + T_a + 1 + 1) \times 2048}$ (`67 × 2048`) | 저차원·고주파 물리 신호 보존 및 일괄 조건화 |
| **DiT Backbone (`1.2B`)** | $L$개 DiT Block (`Y`) | Self-Attn(`QKNorm`, `RMSNorm`) → **홀수 블록 $\tilde{V}$ / 짝수 블록 $\tilde{L}$ 교차 Cross-Attn(ACI)** → FFN | $H_L \in \mathbb{R}^{N_{\text{tok}} \times 2048}$ | 시각 토큰 수 압도 현상(Cross-modal skew) 방지 |
| **Output Head** | Nonlinear MLP (`Y`) | $\text{Slice}_{\text{low}}(H_L)$ 추출 → `RMSNorm` → 비선형 `MLP_dec` | $\hat{A}_{t:t+T_a} \in \mathbb{R}^{64 \times d_a}$ | 선형 헤드의 비선형 동역학 과소적합 해결 |

---

## 3. 핵심 아키텍처, 수식 & 설계 의도

```mermaid
flowchart LR
  subgraph IN["Heterogeneous Multi-Modal Inputs"]
    IMG["Multi-view RGB (T_img=2, N_cam=3)<br/>Frozen SigLIP (1152-D)"]
    TXT["Language Instruction<br/>Frozen T5-XXL (4096-D)"]
    LOW["z_t(256-D) · Noisy Chunk(64×256-D) · Freq c · Step k<br/>MLP + Fourier Features"]
  end

  IMG -->|"2-layer GeLU Adaptor + Grid PosEnc"| DIT["DiT Backbone (1.2B, d=2048)<br/>RMSNorm · QKNorm · Alternating Cross-Attn (ACI)"]
  TXT -->|"2-layer GeLU Adaptor + PAD Mask"| DIT
  LOW -->|"Length Concat U_t (67×2048)"| DIT

  DIT -->|"Slice_low → RMSNorm → Nonlinear MLP_dec"| ACT["Predicted Action Chunk (64 × d_a)"]
```

![RDT-1B 이질적 모달리티 토큰 결합 및 DiT 교차 주입 아키텍처](./img/rdt-1b_architecture_tokens.png)

### 3.1 핵심 수식 & 안정화 메커니즘

- **Action Chunking Diffusion 손실** ($T_a = 64$ 스텝을 한 번에 예측해 의사결정 횟수·누적 오차·행동 튐 감소):

$$
\mathcal{L}(\theta) = \mathbb{E}\left[\frac{1}{T_a}\sum_{\tau=0}^{T_a - 1}\left\| a_{t+\tau} - \hat{a}_{t+\tau} \right\|_2^2\right], \qquad
\hat{A}_{t:t+T_a-1} = f_\theta\left(\ell, o_t, \tilde{A}_{t:t+T_a-1}, k\right)
$$

- **QKNorm & RMSNorm**: 로봇 상태/행동 값의 스케일 편차로 인한 Attention·Gradient 폭발을 막기 위해 내적 전 $Q, K$를 정규화하고, 평균을 빼지 않는(No centering) **RMSNorm**으로 시계열의 0 기준 대칭성(예: 양/음 관절 속도)을 유지합니다.

$$
\hat{Q} = \frac{Q}{\text{RMS}(Q)},\quad \hat{K} = \frac{K}{\text{RMS}(K)},\quad
\text{RMSNorm}(x) = \gamma \cdot \frac{x}{\sqrt{\frac{1}{d}\sum_{i=1}^d x_i^2 + \epsilon}}
$$

- **Alternating Condition Injection (ACI)**: 각 블록 $i = 1, \dots, L$마다 이미지($c_{\text{img}}$)와 텍스트($c_{\text{text}}$) 조건을 교대로 주입해 시각 토큰이 텍스트 지시를 압도하지 않도록 합니다.

$$
c^{(i)} = \begin{cases} c_{\text{text}}, & i = \text{even} \\ c_{\text{img}}, & i = \text{odd} \end{cases}, \qquad
\text{Block}_i : \text{SelfAttn} \to \text{CrossAttn}(c^{(i)}) \to \text{FFN}
$$

- **학습 모니터링 (Validation MSE & Early Stopping)**: 검증 세트 $\mathcal{V}$에서 Diffusion Sampling을 수행해 산출한 $\text{MSE}(\theta)$가 실제 로봇 배포 성공률과 양의 상관관계를 보여 조기 종료 지표로 활용합니다.

### 3.2 왜 이렇게 설계했는가? (모달리티 불균형 대응)

- **Cross-modal 불균형**: 이미지 패치 토큰 수($T_{\text{img}} N_{\text{cam}} N_{\text{patch}}$)가 텍스트 토큰($L_\ell$)보다 훨씬 많아 매 층 동시 Cross-Attention 시 모델이 텍스트 지시를 무시합니다 → **ACI(짝/홀수 교차 주입)**로 해결.
- **Intra-modal 불균형**: 광각 외부 카메라만으로 지름길(Shortcut) 학습을 하며 손목 카메라의 정밀 정보를 무시하는 과적합을 막기 위해, 학습 시 $U_t, \tilde{V}, \tilde{L}$ 각 모달리티를 독립적으로 확률 **$p = 0.1$로 마스킹(Modality Dropout)**합니다.

---

## 4. 주요 실험 결과 (Q1~Q4 실물 ALOHA 벤치마크 원 수치)

| 태스크 (평가 축) | 세부 조건 / 지표 | `ACT` | `OpenVLA` | `Octo` | `RDT (scratch)` | **`RDT (ours)`** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Wash Cup** *(Q1: Unseen Object)* | `seen` / `unseen 1` / `unseen 2` (Total %) | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | **`50 / 75 / 50`** |
| **Pour Water** *(Q1: Unseen Scene)* | `room 1` / `room 2` / `room 3` (Total %) | `0 / 37.5 / 12.5` | `0 / 0 / 0` | `12.5 / 0 / 0` | `25 / 75 / 25` | **`62.5 / 100 / 62.5`** |
| **Pour Water-L-1/3 \| R-2/3** *(Q2: Instruction)* | Total % (`L-1/3` \| `R-2/3`) | — | `0` \| `0` | `0` \| `0` | `62.5` \| `25` | **`100`** \| **`87.5`** |
| **Pour Water-L-1/3 \| R-2/3** *(Q2 세부)* | Correct Hand / Correct Amount (%) | — | `50\|0` / `0\|0` | `0\|0` / `0\|0` | `100\|75` / `62.5\|12.5` | **`100\|87.5`** / **`100\|75`** |
| **Handover** *(Q3: 5-Shot Learning)* | Total % (`Pick`→`Switch`→`Drop`→`Box`) | `0` (`44/0/0/0`) | `0` | `0` (`12/0/0/0`) | `16` (`88/32/24/16`) | **`40`** (`100/56/56/40`) |
| **Fold Shorts** *(Q3: 1-Shot Learning)* | Total % | `0` | `0` | `4` | `40` | **`68`** |
| **Robot Dog** *(Q4: Dexterity)* | Total % / `Walk Straight` % | `32` / `32` | `0` / `0` | `4` / `0` | `64` / `32` | **`76`** / **`48`** |

- **핵심 관찰**: 대규모 사전학습 없이 처음부터 학습한 `RDT (scratch)`는 기본 조작은 수행하지만 미지 컵(`Wash Cup` `0%`)·미지 방 일반화에서 크게 무너집니다. 반면 `RDT (ours)`는 **사전학습 + 연속 확산 + ACI** 조합으로 숫자·좌우 손 지정(`1/3`, `2/3`) 및 1-Shot/5-Shot 정교한 양팔 조작에서 압도적인 격차를 보였습니다.

---

## 5. Ablation Study & 학습 안정성

![RDT-1B QKNorm·RMSNorm 학습 안정성 및 MLP·ACI Ablation 결과](./img/rdt-1b_ablation_curves.png)

### 5.1 아키텍처 요소별 Ablation (사전학습 없는 자원 제약 조건)

| 실험 비교 | 대상 태스크 (평가 축) | RDT (Full) | 제거 변형 결과 | 설계 교훈 |
| :--- | :--- | :---: | :---: | :--- |
| **QKNorm & RMSNorm 유무** | 학습 손실(Loss) 곡선 | 안정적 수렴 | `w/o *N`: 20K·40K 부근 **Loss Spike 발산** | 이질적 로봇 상태/행동 스케일 폭주 제어에 필수 |
| **MLP Decoder 유무** | `Robot Dog` / `Pour Water-L-1/3` (Dexterity) | **`32%`** | `w/o MLP`: `12%` | 선형 헤드는 비선형 로봇 동역학을 과소적합 |
| **ACI 유무** | `Pour Water-L-1/3` (Instr. Following) | **`62.5%`** | `w/o ACI`: `12.5%` | 매 층 이미지 동시 주입 시 텍스트 지시 무시 |

### 5.2 스케일·사전학습·확산 모델링 비교 (Q5 Ablation)

| 모델 변형 | Large Model (`1.2B`) | Large Multi-Robot Data | Modeling | Unseen Object (`Wash Cup`) | Unseen Scene (`Pour Water`) | Instruction Following (`Pour-L-1/3`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `RDT (regress)` | ✓ (`1.2B`) | ✓ | Regression | `12.5` | `50` | `12.5` |
| `RDT (small)` | ✗ (`166M`) | ✓ | Diffusion | `37.5` | **`62.5`** | `25` |
| `RDT (scratch)` | ✓ (`1.2B`) | ✗ | Diffusion | `0` | `25` | `62.5` |
| **`RDT (ours)`** | ✓ (`1.2B`) | ✓ | **Diffusion** | **`50`** | **`62.5`** | **`100`** |

---

## 6. 한계점, 재현성 & DLPR 후속 활용 포인트

- **인프라 및 데이터 요구량**: `T5-XXL`(4096-D)과 `SigLIP`(1152-D)를 동결해 학습 메모리를 절감하지만, `1.2B` DiT + `21 TB` 사전학습 데이터 규모 때문에 팀 단위 연구에서는 공식 사전학습 가중치 기반 **Fine-tuning 및 Ablation** 접근이 현실적입니다.
- **Validation MSE 활용**: 검증 샘플링 MSE가 실배포 성공률과 정비례하므로, 실제 로봇 테스트 전 체크포인트 선별 및 Early Stopping 기준으로 적극 활용할 수 있습니다.
- **DLPR 후속 연결**: [RDT-1B-Ablation](https://github.com/DLPR-Fundamental/RDT-1B-Ablation) 및 [RoboticsDiffusionTransformer](https://github.com/DLPR-Fundamental/RoboticsDiffusionTransformer)에서 수행하는 자체 데이터셋 파인튜닝·어블레이션 결과는 본 문서의 수치와 128-D 매핑 규격을 기준점으로 연결해 기록합니다.
