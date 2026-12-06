---
sidebar_position: 2
title: 설치 및 Docker 환경 세팅
description: Isaac Sim 로컬 워크스테이션 및 Docker 컨테이너 기반 재현 가능한 설치 절차
tags: [isaac-sim, docker, installation]
status: draft
last_verified: 2026-12-06
---

# 설치 및 Docker 환경 세팅

:::note 작성 가이드
실제 팀 서버/워크스테이션에서 검증한 명령어와 태그로 `TODO` 항목을 채워주세요.  
Public 저장소이므로 내부 전용 레지스트리나 사설 IP는 `<REGISTRY>`, `<HOST_IP>` 같은 일반화된 자리표시자로 작성합니다.
:::

## 1. 사전 요구사항 (Prerequisites)

- **GPU**: NVIDIA RTX 시리즈 (VRAM 권장 스펙 기입: `TODO`)
- **Driver / CUDA**: `nvidia-smi` 확인 기준 버전 기입 (`TODO`)
- **Docker + NVIDIA Container Toolkit**: 설치 및 GPU 패스스루 확인

```bash
# GPU 인식 여부 확인
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

## 2. 실행 방식 선택

| 방식 | 장점 | 적합한 상황 |
| :--- | :--- | :--- |
| **Docker 컨테이너 (권장)** | 팀원 간 환경 통일, 호스트 오염 없음, 서버 이식 쉬움 | 공동 연구, CI/자동화, 원격 GPU 서버 |
| **로컬 직접 설치** | 디버깅·IDE 연결이 직관적 | 개인 워크스테이션 프로토타이핑 |

## 3. Docker 기반 설치 및 실행 (`TODO`: 팀 표준 명령어 확정)

### 3.1 이미지 준비

```bash
# TODO: 실제 사용하는 Isaac Sim 이미지 태그로 교체
docker pull nvcr.io/nvidia/isaac-sim:<TAG>
```

### 3.2 영속 캐시 디렉토리 구성

셰이더 캐시와 Omniverse/Nucleus 캐시를 호스트 볼륨으로 마운트하면 재실행 속도가 크게 빨라집니다.

```bash
# TODO: 팀 표준 볼륨 마운트 경로(<CACHE_DIR>) 및 실행 명령 예시 기입
# 예: -v <CACHE_DIR>/cache/kit:/isaac-sim/kit/cache:rw
```

## 4. 설치 검증 체크리스트

- [ ] 컨테이너 기동 후 `python.sh` 기반 Python 환경 정상 실행 확인
- [ ] 샘플 씬 로드 시 GPU 활용률(`nvidia-smi`) 정상 확인
- [ ] 재실행 시 셰이더 캐시 재사용 여부 확인
