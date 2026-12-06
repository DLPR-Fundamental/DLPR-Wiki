---
sidebar_position: 5
title: 공통 기반 지식 (Foundations)
description: 프로젝트 전반에서 반복 사용하는 GPU/Docker 환경, 데이터셋 포맷, 학습·평가 파이프라인 공통 가이드
tags: [foundations, infrastructure]
status: active
last_verified: 2026-12-06
---

# 공통 기반 지식 (Foundations)

특정 논문이나 시뮬레이터에 종속되지 않고 여러 프로젝트에서 반복적으로 쓰이는 공통 엔지니어링 지식을 모읍니다.

## 후보 주제

- **컴퓨팅 / 컨테이너 환경**: Docker GPU 환경 표준화, `uv` / `conda` Python 의존성 관리, Multi-GPU 학습 기본 설정
- **데이터셋 & 포맷**: LeRobot 포맷, RLDS / HDF5, ROS bag 변환 파이프라인
- **실험 관리**: 로깅 컨벤션, 체크포인트 및 평가 재현성 관리
- **AI Agent 연구 워크플로우**: `DLPR-Wiki` `raw/ → wiki/ → blog/` 컴파일 루프, `llms.txt` 연동
