---
sidebar_position: 3
title: Headless 실행 및 원격 WebRTC 스트리밍
description: 모니터가 없는 원격 GPU 서버에서 Isaac Sim을 Headless로 실행하고 WebRTC로 시각화하는 방법
tags: [isaac-sim, headless, webrtc, remote]
status: draft
last_verified: 2026-12-06
---

# Headless 실행 및 원격 WebRTC 스트리밍

원격 GPU 서버에서 대규모 데이터 수집·강화학습을 돌릴 때는 **Headless 모드**를 사용하고, 씬 디버깅이 필요할 때는 **WebRTC 스트리밍**으로 로컬 브라우저/클라이언트에서 화면을 확인합니다.

## 1. Headless 실행 (학습 / 배치 시뮬레이션)

```bash
# TODO: 검증된 Headless 실행 명령어 및 필수 플래그 정리
# 예: ./runheadless.sh 또는 ./python.sh <scenario.py> --headless
```

### 주의사항 (`TODO`)
- 렌더링 파이프라인 비활성화/최소화 옵션
- 오프스크린 카메라(RGB/Depth) 캡처 시 필요한 설정

## 2. WebRTC 원격 스트리밍 (씬 디버깅)

### 2.1 필요한 포트 (검증 후 확정)

| 용도 | 프로토콜 | 기본 포트 (예시) | 비고 |
| :--- | :---: | :---: | :--- |
| Signaling | TCP | `49100` | 버전별 변경 여부 확인 (`TODO`) |
| Media Stream | UDP/TCP | `47998`~`48020` | 방화벽/포트포워딩 확인 |

### 2.2 서버 실행 및 클라이언트 접속

```bash
# TODO: WebRTC 스트리밍 실행 명령어 및 SSH 터널링/접속 절차 기입
```

## 3. 자주 겪는 문제

- 검은 화면(Black screen)만 뜨는 경우 → [트러블슈팅 로그](./troubleshooting.md)에 사례 연결
- 멀티 유저 동시 실행 시 포트 충돌 → 포트 범위 분리 규칙 정리
