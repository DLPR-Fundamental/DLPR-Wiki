---
sidebar_position: 2
title: "TransFuser: Multi-Modal Fusion Transformer for End-to-End Autonomous Driving"
description: "Camera와 LiDAR BEV의 다중 스케일 특징 차원을 정렬해 Self-Attention으로 융합하고 GRU 변위 예측으로 도심 주행 안전성을 높인 TransFuser 상세 분석"
tags: [paper, autonomous-driving, sensor-fusion, transformer, transfuser, seminar-2024]
status: verified
last_verified: 2026-12-18
---

# TransFuser: Multi-Modal Fusion Transformer for End-to-End Autonomous Driving

| 항목 | 내용 |
| :--- | :--- |
| **학회 / 저널** | CVPR 2021 · TPAMI 2023 확장판 |
| **세미나 발표일** | `2024-10-20` |
| **발표자** | 정영석 |
| **원문 / 코드 / 발표자료** | [arXiv:2104.09224](https://arxiv.org/abs/2104.09224) · [Official Repo](https://github.com/autonomousvision/transfuser) · [발표 슬라이드 PDF](./slides/20241020_transfuser.pdf) |
| **DLPR 관련 저장소** | [DLPR-Fundamental/e2etransfuser](https://github.com/DLPR-Fundamental/e2etransfuser) |

---

## 1. 왜 이 논문을 보았는가? (DLPR 관점)

- 복잡한 도심 교차로에서는 **신호등 상태(RGB 카메라에서 잘 보임)**와 **주변 차량·장애물 거리(LiDAR에서 정확함)** 간의 장거리 상호작용, 즉 **Global Context**를 동시에 파악해야 합니다.
- 기존 **Early/Late/Joint Fusion**은 각 모달리티의 특징 맵을 독립적으로 추출해 병합하므로 전역 문맥이 손실되고, **Geometric Fusion**은 LiDAR 포인트를 2D 이미지에 투영할 때 기하학적 근접 영역에만 국한됩니다. 또한 조향·가속·브레이크를 직접 회귀하는 모방학습(IL)은 급격한 환경 변화에서 불안정합니다.
- **TransFuser**는 **4개 해상도 단계마다 ResNet 특징의 차원을 정렬해 독립 Transformer로 융합**하고, **MLP + GRU로 미래 Waypoint 변위($\delta w_t$)를 예측**해 PID 제어기로 넘기는 깔끔한 End-to-End 센서 퓨전 베이스라인을 정립했습니다.

---

## 2. 입력·출력 규격 & 텐서 차원 흐름 (Tensor Shape & Fusion Mechanics)

- **입력(Inputs)**:
  - **전방 RGB 이미지**: 시야각(FOV) $100^\circ$, $256 \times 256 \times 3$
  - **LiDAR BEV 격자**: 자차 중심 $32\text{m} \times 32\text{m}$ 영역을 $256 \times 256$ 해상도, 지면 기준 높이 **2채널**(on/below ground, above ground)로 인코딩
  - **보조 상태 입력**: 자차 속도(Velocity scalar) 및 BEV 좌표계로 변환된 목표 지점(GPS Goal Location)
- **출력(Outputs)**:
  - BEV 원점 $(0, 0, 0)$ 기준 미래 **$T = 4$ 스텝 Waypoint** $\{w_t\}_{t=1}^4$ 예측 → 역동역학(PID Controller)으로 최종 주행 명령(`steer`, `throttle`, `brake`) 변환

### Stage별 텐서 차원 정렬 & Fusion 흐름

| 단계 / 모듈 | 입력 Shape (RGB / LiDAR) | 변환 · 정렬 연산 (Downsample / Concat / Residual) | 출력 Shape | 설계 의도 |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 1** | RGB: `64×64×64`<br/>LiDAR: `64×64×64` | AvgPool로 `8×8×64` 다운샘플링 → Flatten 후 시퀀스 축 결합 `(128×64)` + Pos/Vel Emb → Transformer₁(8L, 4H) → 모달리티 분할 및 Bilinear Upsample(`64×64×64`) + Residual(`⊕`) | RGB: `64×64×64`<br/>LiDAR: `64×64×64` | 초기 저수준 공간 특징에서 전역 문맥 교환, Attention 연산량을 `128` 토큰으로 고정 |
| **Stage 2** | RGB: `32×32×128`<br/>LiDAR: `32×32×128` | AvgPool(`8×8×128`) → Concat(`128×128`) + Emb → Transformer₂(8L, 4H) → Split & Upsample(`32×32×128`) + Residual(`⊕`) | RGB: `32×32×128`<br/>LiDAR: `32×32×128` | 중간 해상도에서 객체 경계·차선 문맥 결합 |
| **Stage 3** | RGB: `16×16×256`<br/>LiDAR: `16×16×256` | AvgPool(`8×8×256`) → Concat(`128×256`) + Emb → Transformer₃(8L, 4H) → Split & Upsample(`16×16×256`) + Residual(`⊕`) | RGB: `16×16×256`<br/>LiDAR: `16×16×256` | 고수준 의미 특징(차량·교차로 관계) 상호 보완 |
| **Stage 4** | RGB: `8×8×512`<br/>LiDAR: `8×8×512` | 이미 `8×8`이므로 AvgPool 없이 Flatten & Concat(`128×512`) + Emb → Transformer₄(8L, 4H) → Split(`8×8×512`) + Residual(`⊕`) | RGB: `8×8×512`<br/>LiDAR: `8×8×512` | 최상위 추상 특징의 전역 융합 |
| **최종 특징 결합** | RGB `8×8×512`<br/>LiDAR `8×8×512` | 양쪽 모두 Global AvgPool + Flatten(`512-D`) 후 Element-wise Sum(`⊕`) | `512-D` 벡터 | 두 백본의 전역 표현을 단일 상태 벡터로 통합 |
| **Waypoint Head** | `512-D` + GPS Goal | MLP(`512 → 64`)로 은닉 상태 초기화 → GRU 4-step 순환 예측($\delta w_t$) 및 누적($w_t = w_{t-1} + \delta w_t$) | `4 × 2` (`w₁..w₄`) | 차원 축소 후 목표 위치와 결합해 부드러운 궤적 생성 |

> **Fusion 시 차원 정렬 핵심**:
> 1. **채널($C$) 일치**: RGB 백본(ResNet-34)과 LiDAR 백본(ResNet-18)의 각 대응 스테이지는 출력 채널 수($C \in \{64, 128, 256, 512\}$)를 동일하게 맞춰 별도 채널 투영 없이 바로 결합됩니다.
> 2. **시퀀스 길이($H \times W$) 고정**: 고해상도 스테이지(`64×64`, `32×32`, `16×16`)는 Transformer 진입 전 **Average Pooling으로 $8 \times 8$ 격자**까지 줄여 시퀀스 길이를 항상 $(2 \cdot 8 \cdot 8) = 128$ 토큰으로 고정합니다. 덕분에 Self-Attention 연산량 $\mathcal{O}(N^2)$가 일정하게 유지됩니다.
> 3. **Embedding 결합 & 복원**: RGB 토큰($\text{SeqLength}\cdot H_1 W_1 \times C$)과 LiDAR 토큰($\text{SeqLength}\cdot H_2 W_2 \times C$, 여기서 $\text{SeqLength}=1$)을 시퀀스 축으로 이어 $(2HW) \times C$를 만들고, **Velocity Embedding**($\text{SeqLength} \times C$)과 학습 가능한 **Position Embedding**을 더한 뒤 Transformer를 통과시킵니다. 출력은 다시 RGB/LiDAR 토큰으로 분할해 원래 해상도로 **Bilinear Upsampling**한 후 원래 CNN 특징에 **Element-wise Residual(`⊕`)**로 더합니다.

---

## 3. 핵심 아키텍처, 수식 & 설계 의도

```mermaid
flowchart LR
  RGB["전방 RGB 이미지<br/>(FOV 100°, 256×256×3)"] --> R34["ResNet-34 Encoder<br/>(64²×64 → 32²×128 → 16²×256 → 8²×512)"]
  LID["LiDAR BEV<br/>(32m×32m, 256×256×2)"] --> R18["ResNet-18 Encoder<br/>(64²×64 → 32²×128 → 16²×256 → 8²×512)"]

  R34 <-->|"Scale 1~4별 독립 Transformer<br/>(AvgPool 8×8 → 8 Layers · 4 Heads + Pos/Vel Emb → Upsample ⊕)"| R18

  R34 -->|"AvgPool 512-D"| SUM["Element-wise Sum (512-D)"]
  R18 -->|"AvgPool 512-D"| SUM
  SUM --> MLP["MLP (512 → 64)"]
  GPS["GPS Goal (BEV 좌표계)"] --> GRU["GRU Waypoint Predictor<br/>(δw₁..δw₄ 누적 → T=4)"]
  MLP --> GRU --> PID["Inverse Dynamics<br/>(PID Controller: steer, throttle, brake)"]
```

![TransFuser Multi-Scale ResNet 및 Transformer Fusion 전체 아키텍처](./img/transfuser_architecture.png)

![TransFuser Transformer 내부 텐서 차원 정렬 및 QKV Self-Attention 연산](./img/transfuser_fusion_detail.png)

### 3.1 Transformer Self-Attention & GRU Waypoint 예측 수식

Transformer 블록 입력 $F^{\text{in}} \in \mathbb{R}^{(2HW) \times C}$에 선형 사영 $M^q, M^k, M^v$를 적용해 Multi-Head Self-Attention과 FFN을 수행합니다.

$$
Q = F^{\text{in}} M^q,\quad K = F^{\text{in}} M^k,\quad V = F^{\text{in}} M^v
$$

$$
A = \text{softmax}\!\left(\frac{Q K^\top}{\sqrt{D_k}}\right) V, \qquad F^{\text{out}} = \text{MLP}(A) + F^{\text{in}}
$$

이후 512-D 융합 특징을 MLP로 64차원으로 압축해 GRU의 초기 은닉 상태 $h_0$로 넣고, 매 스텝 $t \in \{1, 2, 3, 4\}$마다 목표 좌표(GPS Goal)와 이전 Waypoint를 입력해 **변위 $\delta w_t$**를 예측한 뒤 누적 좌표 $\hat{w}_t = \hat{w}_{t-1} + \delta w_t$ ($\hat{w}_0 = (0,0)$)에 **L1 Loss**를 적용합니다.

$$
r_t = \sigma(W_{xr} x_t + W_{hr} h_{t-1} + b_r), \quad
z_t = \sigma(W_{xz} x_t + W_{hz} h_{t-1} + b_z)
$$

$$
\tilde{h}_t = \tanh(W_{xh} x_t + W_{hh}(r_t \odot h_{t-1}) + b_h), \quad
h_t = z_t \odot h_{t-1} + (1 - z_t) \odot \tilde{h}_t
$$

$$
\mathcal{L}_{\text{wp}} = \sum_{t=1}^{T=4} \left\| \hat{w}_t - w_t^{\text{gt}} \right\|_1
$$

### 3.2 왜 이렇게 설계했는가? (구현 디테일)

- **왜 GPS Goal을 Encoder가 아니라 GRU 입력에 넣는가?**: GPS 목표 좌표는 LiDAR·예측 경로와 동일한 **BEV 공간 좌표계**에 정의되어 있어, 초기 시각 인코더보다 BEV 궤적을 직접 생성하는 GRU 단계에 입력할 때 공간 상관관계가 가장 직접적으로 반영됩니다.
- **왜 절대 좌표 대신 변위($\delta w_t$)를 예측하는가?**: 자차 기준 원점 $(0, 0)$에서 각 스텝 증분 $\delta w_t$를 예측해 누적하면 출력 스케일이 작고 일정해져 학습 안정성과 경로 연속성이 높아집니다.
- **왜 4개 스케일에 서로 다른 Transformer를 두는가?**: ResNet의 각 스테이지는 저수준 에지·텍스처(`64×64`)부터 고수준 객체·도로 배치(`8×8`)까지 서로 다른 성격의 특징을 학습하므로, 하나의 Transformer를 공유하면 해상도별 최적 융합 패턴을 동시에 학습하기 어렵습니다.

---

## 4. CARLA 0.9.10 실험 설정 & 정량 결과

- **평가 환경**: CARLA 8개 공개 도시 중 7개에서 학습하고 **Town05**에서 평가 (동적 에이전트·적대적 시나리오 포함, 맑은 날씨 조건, 각 기법당 **9회 반복 평가 평균 ± 표준편차**).
  - **Town05 Short**: 100~500m 경로 10개 (경로당 교차로 3개)
  - **Town05 Long**: 1000~2000m 경로 10개 (경로당 교차로 10개)
- **평가 지표**: **DS** (Driving Score, 경로 완료율 × 위반 패널티 가중 점수), **RC** (Route Completion, %), **Infraction Count** (충돌·차선/신호 위반 총 횟수).

| Method | Town05 Short DS ↑ | Town05 Short RC ↑ | Town05 Long DS ↑ | Town05 Long RC ↑ | 핵심 특징 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `CILRS` | `7.47 ± 2.51` | `13.40 ± 1.09` | `3.68 ± 2.16` | `7.19 ± 2.95` | 단일 RGB + 제어 직접 회귀 |
| `LBC` | `30.97 ± 4.17` | `55.01 ± 5.14` | `7.05 ± 2.13` | `32.09 ± 7.40` | BEV Teacher-Student 모방학습 |
| `AIM` | `49.00 ± 6.83` | `81.07 ± 15.59` | `26.50 ± 4.82` | `60.66 ± 7.66` | 단일 RGB + Auto-regressive Waypoint |
| `Late Fusion` | `51.56 ± 5.24` | `83.66 ± 11.04` | `31.30 ± 5.53` | `68.05 ± 5.39` | Transformer 없이 인코더 말단 Element-wise 합 |
| `Geometric Fusion` | `54.32 ± 4.85` | **`86.91 ± 10.85`** | `25.30 ± 4.08` | **`69.17 ± 11.07`** | LiDAR 3D 볼륨 중 무작위 5점 2D 투영 합 (RC 최고) |
| **`TransFuser (Ours)`** | **`54.52 ± 4.29`** | `78.41 ± 3.75` | **`33.15 ± 4.04`** | `56.36 ± 7.14` | **Short/Long 모두 최고 DS & 최저 위반 횟수 달성** |
| *Expert* | *`84.67 ± 6.21`* | *`98.59 ± 2.17`* | *`38.60 ± 4.00`* | *`77.47 ± 1.86`* | 전문가 주행 상한 |

- **주목할 해석**: `Late Fusion`과 `Geometric Fusion`은 주행 거리(RC)는 길게 완주하지만 충돌 및 위반 패널티가 많아 최종 **Driving Score(DS)**에서 하락합니다. 반면 `TransFuser`는 보수적이고 안전한 주행을 통해 **차량 충돌 및 신호·지형 위반을 최소화**하며 최종 DS 1위를 기록했습니다.

---

## 5. Ablation Study & Attention 시각화

### 5.1 아키텍처 요소별 Ablation (Town05 Short)

기본 설정(Default Config)은 **4개 해상도 스케일, 각 스케일당 독립 Transformer(8 Attention Layers, 4 Attention Heads)**입니다.

| Ablation 항목 | 설정 값 | DS ↑ | RC ↑ | 설계 교훈 |
| :--- | :---: | :---: | :---: | :--- |
| **Scale 축소** | `1` (`[8×8]`) | `41.94` | `56.09` | 단일 최상위 스케일만 융합 시 성능 급락 |
| **Scale 축소** | `2` (`[16×16, 8×8]`) | `52.82` | `74.70` | 다중 스케일 결합 시 급격히 개선 |
| **Scale 축소** | `3` | `52.41` | `71.40` | 4개 전 스케일 활용이 최적 |
| **Shared Transformer** | 공유 1개 | `55.36` | `77.54` | 스케일별 특징 성격이 달라 독립 Transformer가 유리 |
| **Attention Layers** | `1` | `50.46` | **`96.53`** | 얕은 층은 공격적 주행(RC↑)으로 위반이 늘어 DS 하락 |
| **Attention Layers** | `4` | `51.38` | `79.35` | Layer 증가에 따라 위반 감소·DS 점진 상승 |
| **Positional Embedding** | `No Pos. Embd` | `52.45` | `93.64` | 공간 위치 정보 부재 시 센서 간 정확한 정합 실패로 DS 하락 |
| **Default Config (Full)** | `4 scales, 8 layers` | **`59.99`** | `74.86` | **안전성(DS) 기준 최고 조합** |

### 5.2 Cross-Modal Attention Map 정량·정성 검증

![TransFuser Camera-LiDAR Attention Map 시각화](./img/transfuser_attention_map.png)

- **Image → LiDAR 상호작용**: 이미지 토큰의 **62.75%**가 LiDAR 토큰에 어텐션을 기울이고, **88.87%**가 최소 1개 이상의 LiDAR 토큰을 참조합니다.
- **LiDAR → Image 상호작용**: LiDAR 토큰의 **78.45%**가 이미지 토큰에 어텐션을 기울이고, **98.95%**가 최소 1개 이상의 이미지 토큰에 주목합니다 → 두 모달리티가 실제로 강하게 상호 연결되어 Global Context를 교환함을 확인했습니다.

---

## 6. 한계점, 재현성 & DLPR 후속 활용 포인트

- **신호등(Red-light) 위반 한계**: Town05처럼 넓은 교차로 반대편에 신호등이 배치된 경우, $256 \times 256$ 전방 RGB 입력에서는 신호등 픽셀이 매우 작아 모든 융합 기법(`LF`, `GF`, `TransFuser`)이 빨간불 위반에서 가장 많은 감점을 받았습니다.
- **후속 연구 연결**:
  - 이 한계는 후속 연구에서 고해상도/망원(Telephoto) 시야 크롭, 보조 BEV Semantic/Depth 예측 손실, 또는 VLM 기반 주행 모델(예: `LMDrive`, `TCP`)로 발전하는 직접적인 동기가 되었습니다.
  - DLPR 팀 내 CARLA 재현 및 End-to-End 센서 퓨전 실험은 [DLPR-Fundamental/e2etransfuser](https://github.com/DLPR-Fundamental/e2etransfuser) 저장소와 연계해 관리합니다.
