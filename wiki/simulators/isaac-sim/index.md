---
sidebar_position: 1
title: Isaac Sim 개요 및 1차 구축 목차
description: DLPR-Wiki 1차 타겟인 Isaac Sim 가이드의 전체 구조, 권장 버전 매트릭스 및 완료 체크리스트
tags: [isaac-sim, simulator, roadmap]
status: draft
last_verified: 2026-12-06
---

# Isaac Sim 가이드 (1차 구축 대상)

:::caution 작업 진행 중 (1차 초안 틀)
이 섹션은 Isaac Sim 1차 콘텐츠 구성을 위해 마련된 목차 및 초안 뼈대입니다.  
실제 팀 서버·워크스테이션에서 검증한 버전·명령어·스크린샷을 채운 뒤 각 문서의 `status`를 `verified`로 변경해 주세요.
:::

## 전체 구성 (1차 목표 범위)

```mermaid
flowchart TD
  O["1. 개요 & 버전 매트릭스<br/>(index.md)"] --> I["2. 설치 & Docker 세팅<br/>(installation.md)"]
  I --> H["3. Headless & WebRTC 스트리밍<br/>(headless-streaming.md)"]
  I --> R["4. ROS 2 Bridge 연동<br/>(ros2-integration.md)"]
  H --> T["5. 실전 트러블슈팅<br/>(troubleshooting.md)"]
  R --> T
```

| 순서 | 문서 | 핵심 내용 | 상태 |
| :---: | :--- | :--- | :---: |
| 1 | **개요 & 버전 매트릭스** (현재 문서) | 팀 표준 Isaac Sim / CUDA / OS / ROS 2 조합 정리 | `draft` |
| 2 | [설치 및 Docker 환경](./installation.md) | 워크스테이션/서버 설치, Docker 이미지, 캐시 마운트 | `draft` |
| 3 | [Headless & WebRTC 스트리밍](./headless-streaming.md) | 원격 GPU 서버 무화면 실행 및 WebRTC 뷰어 접속 | `draft` |
| 4 | [ROS 2 Bridge 연동](./ros2-integration.md) | DDS 설정, 토픽/TF/센서 퍼블리시 및 제어 연동 | `draft` |
| 5 | [트러블슈팅 로그](./troubleshooting.md) | 실제 겪은 GPU/Vulkan/DDS/USD 이슈 해결 모음 | `draft` |

## 팀 표준 검증 환경 매트릭스 (`TODO`: 실제 검증 값 기입)

| 항목 | 권장 버전 (검증 후 확정) | 비고 |
| :--- | :--- | :--- |
| Host OS | `TODO` (예: Ubuntu 22.04 / 24.04 LTS) | - |
| NVIDIA Driver | `TODO` | `nvidia-smi` 기준 |
| Isaac Sim | `TODO` (예: 4.5 / 5.0) | 컨테이너 태그 기준 |
| ROS 2 Distro | `TODO` (예: Humble / Jazzy) | 브리지 호환성 확인 |
| Isaac Lab (선택) | `TODO` | RL/Manipulation 실험 시 |

## 1차 오픈 완료 체크리스트

- [ ] 팀에서 공통으로 쓰는 Isaac Sim 버전 및 실행 방식(Docker vs 로컬) 확정
- [ ] 신규 팀원이 처음부터 따라 해서 기본 씬(Scene)을 띄울 수 있는 설치 문서 완성
- [ ] 원격 GPU 서버에서 Headless 또는 WebRTC로 확인하는 절차 검증
- [ ] ROS 2 토픽 송수신 최소 예제(예: `/clock`, `/cmd_vel`, 카메라/LiDAR) 검증
- [ ] 최소 3건 이상의 실제 트러블슈팅 사례 기록
- [ ] 블로그 1호 기술 포스트(*"Isaac Sim 실전 세팅기"*)와 상호 링크 연결
