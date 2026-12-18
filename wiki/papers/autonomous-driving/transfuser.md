---
sidebar_position: 2
title: "TransFuser: Multi-Modal Fusion Transformer for End-to-End Autonomous Driving"
description: "Camera와 LiDAR BEV의 다중 스케일 특징을 Transformer Self-Attention으로 융합해 도심 주행 안전성을 높인 TransFuser 분석"
tags: [paper, autonomous-driving, sensor-fusion, transformer, transfuser, seminar-2024]
status: verified
last_verified: 2026-12-17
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

- 복잡한 도심 교차로에서는 **신호등 상태(RGB 카메라에서 잘 보임)**와 **주변 차량·장애물 거리(LiDAR에서 정확함)**의 상호작용, 즉 **Global Context**를 동시에 파악해야 합니다.
- 기존의 Early/Late Fusion이나 기하학적 투영(Geometric Fusion)은 모달리티 간 장거리 문맥 결합이 약하고, 즉각적인 제어 명령(조향/가속/브레이크)을 직접 회귀하는 모방학습(IL)은 급격한 환경 변화에 취약합니다.
- **TransFuser**는 **다중 해상도 CNN 특징을 Transformer로 상호 융합**하고 **GRU로 미래 Waypoint를 예측**한 뒤 PID 제어기로 넘기는 깔끔한 End-to-End 베이스라인 구조를 정립했습니다.

---

## 2. 아키텍처 & 수식

```mermaid
flowchart LR
  RGB["전방 RGB 이미지<br/>(FOV 100°, 256×256)"] --> R34["ResNet-34 Encoder<br/>(4개 해상도 특징)"]
  LID["LiDAR BEV<br/>(32m×32m, 256×256, 2ch)"] --> R18["ResNet-18 Encoder<br/>(4개 해상도 특징)"]

  R34 <-->|"Scale 1~4별 독립 Transformer<br/>(8 Layers · 4 Heads + Pos/Vel Emb)"| R18

  R34 -->|"융합 특징 (512-D)"| MLP["MLP (512 → 64)"]
  R18 -->|"융합 특징 (512-D)"| MLP
  GPS["GPS Goal (BEV 좌표계)"] --> GRU["GRU Waypoint Predictor<br/>(T = 4 future waypoints)"]
  MLP --> GRU --> PID["Inverse Dynamics<br/>(PID Controller: steer, throttle, brake)"]
```

### 2.1 입력·출력 규격
- **RGB 입력**: 전방 카메라(시야각 $100^\circ$, $256 \times 256$).
- **LiDAR BEV 입력**: 차량 중심 $32\text{m} \times 32\text{m}$ 격자($256 \times 256$), 지면 기준 높이 2채널(on/below ground, above ground).
- **출력**: BEV 원점 $(0, 0, 0)$에서 시작하는 미래 **$T=4$개 Waypoint** 예측 → 역동역학(PID) 제어기로 최종 조향·가속·브레이크 변환.

### 2.2 Multi-Scale Transformer Fusion & 손실 함수
- 4개 해상도 단계마다 **각각 별도의 Transformer**(8 Attention Layers, 4 Attention Heads)를 두어, 이미지·LiDAR 특징 벡터에 **Positional Embedding + 속도(Velocity) Embedding**을 더해 Self-Attention으로 상호 보완 정보를 교환합니다.

$$
\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V, \qquad
\mathcal{L}_{\text{wp}} = \sum_{t=1}^{T=4} \left\| \hat{w}_t - w_t^{\text{gt}} \right\|_1
$$

- **GRU Waypoint 예측**: 융합된 512차원 벡터를 MLP로 64차원으로 줄여 GRU 초기 은닉 상태로 넣고, BEV 좌표계로 변환된 목표 지점(GPS)을 매 스텝 입력해 **L1 Loss**로 4스텝 궤적을 예측합니다.

---

## 3. CARLA 0.9.10 실험 설정 & 핵심 결과

- **평가 환경**: CARLA 8개 공개 도시 중 7개에서 학습, **Town05**에서 평가 (맑은 날씨, 동적 에이전트·적대적 시나리오 포함).
  - **Town05 Short**: 100~500m 경로 10개 (각 3개 교차로)
  - **Town05 Long**: 1000~2000m 경로 10개 (각 10개 교차로)
- **비교 대상**: 단일 카메라 기반 `CILRS`, `LBC`, `AIM` vs 멀티모달 융합 `Late Fusion(LF)`, `Geometric Fusion(GF)`, `TransFuser(TF)`.
- **성능 요약**:
  - 모든 Fusion 계열이 단일 카메라 모델보다 크게 높은 성능을 보임.
  - `LF`/`GF`도 **Route Completion(RC)**은 높지만, 충돌·위반 패널티가 반영된 최종 **Driving Score(DS)**에서는 **TransFuser가 최고 성능** 및 **최저 Infraction Count(위반 횟수)** 기록.
- **Attention Map 정량 해석 (실제 모달리티 상호작용 검증)**:
  - 이미지 토큰의 **62.75%**가 LiDAR 토큰에 어텐션을 기울이고 **88.87%**가 최소 1개 이상의 LiDAR 토큰을 참조.
  - 반대로 LiDAR 토큰의 **78.45%**가 이미지 토큰에 어텐션을 기울이고 **98.95%**가 최소 1개 이상의 이미지 토큰을 참조 → 두 센서가 실제로 강하게 상호 연결됨을 확인.

---

## 4. Ablation Study 요약 (Town05 Short 기준)

| Ablation 항목 | 관찰된 결과 | 설계 교훈 |
| :--- | :--- | :--- |
| **Fusion Scale 축소** (`4 → 1`) | 전반적 주행 성능 하락 | ResNet의 각 해상도 레이어가 서로 다른 추상화 정보를 학습하므로 다중 스케일 융합 필수 |
| **Shared Transformer** | 4개 스케일이 하나의 Transformer 공유 시 **DS 감소** | 해상도마다 융합해야 할 특징 성격이 달라 스케일별 독립 Transformer가 유리 |
| **Attention Layers 수** | Layer 증가 시 RC는 소폭 낮아지나 **8 Layers에서 DS 상승** | 다층 Attention이 보수적이고 안전한 주행(위반 감소)을 유도 |
| **Positional Embedding 제거** | 제거 시 **DS 큰 폭 하락** | CNN 특징 격자의 공간 위치 정보 보존이 센서 매칭에 핵심 |

---

## 5. 한계점 (세미나 토론 포인트)

- **신호등(Red-light) 위반 한계**: Town05처럼 교차로 반대편에 신호등이 위치하면 전방 입력 이미지에서 신호등 픽셀이 작아져 모든 Fusion 모델이 빨간불 위반에 취약한 경향을 보였습니다. (이후 고해상도/크롭 시야 또는 VLM 기반 주행 모델 연구로 이어지는 동기.)
