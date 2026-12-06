---
sidebar_position: 4
title: ROS 2 Bridge 연동 가이드
description: Isaac Sim과 ROS 2 간 토픽·TF·센서 데이터 통신을 위한 DDS 및 컨테이너 구성
tags: [isaac-sim, ros2, dds]
status: draft
last_verified: 2026-12-06
---

# ROS 2 Bridge 연동 가이드

## 1. 권장 아키텍처 (환경 분리)

Isaac Sim 컨테이너(시뮬레이터 런타임)와 ROS 2 컨테이너/호스트(제어·인식·CLI)는 의존성 충돌을 피하기 위해 분리하고, **DDS 계약(`ROS_DOMAIN_ID`, `RMW_IMPLEMENTATION`, FastDDS 프로파일)**으로만 연결하는 방식을 권장합니다.

```mermaid
flowchart LR
  Sim["Isaac Sim Container<br/>(ROS 2 Bridge Extension)"] <-->|"DDS (Host Network / FastDDS)"| Ros["ROS 2 Peer / Host<br/>(Control, Perception, ros2 CLI)"]
```

## 2. 필수 환경 변수 (`TODO`: 검증 값 확정)

```bash
export ROS_DOMAIN_ID=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
# 멀티 NIC 서버인 경우 FastDDS 화이트리스트 XML 지정
# export FASTRTPS_DEFAULT_PROFILES_FILE=/path/to/fastdds.xml
```

## 3. 통신 확인 절차

```bash
# 1. 토픽 목록 확인
ros2 topic list

# 2. 시뮬레이션 클럭(/clock) 및 주요 토픽 주기 확인
ros2 topic hz /clock
```

## 4. 자주 다루는 연동 항목 (`TODO`)

- `/clock` 기반 `use_sim_time:=true` 동기화
- 로봇 URDF/USD 임포트 및 Joint State / Articulation Controller 연결
- RGB-D 카메라, LiDAR, IMU 센서 퍼블리시 성능 튜닝
