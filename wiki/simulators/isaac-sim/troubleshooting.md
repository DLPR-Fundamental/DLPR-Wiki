---
sidebar_position: 5
title: Isaac Sim 트러블슈팅 로그
description: Isaac Sim 설치·실행·스트리밍·ROS 2 연동 과정에서 실제 발생한 오류와 해결 기록
tags: [isaac-sim, troubleshooting]
status: draft
last_verified: 2026-12-06
---

# Isaac Sim 트러블슈팅 로그

:::tip 기록 규칙
새 오류를 해결했다면 **증상(정확한 에러 메시지) → 환경 → 원인 → 해결 방법** 순으로 바로 아래에 추가해 주세요.  
AI 에이전트와 팀원이 동일한 에러 메시지로 검색했을 때 즉시 답을 찾을 수 있어야 합니다.
:::

## 사례 템플릿 (복사해서 추가)

### [예시] Docker 실행 시 Vulkan / GPU 초기화 실패

- **발생 환경**: Ubuntu 22.04, NVIDIA Driver `<DRIVER_VER>`, Isaac Sim `<ISAAC_VER>`
- **증상 / 에러 로그**:
  ```text
  # 실제 콘솔 에러 메시지 일부를 그대로 붙여넣기
  ```
- **원인**: `TODO`
- **해결 방법**:
  ```bash
  # 검증된 해결 명령어 또는 설정 변경
  ```
- **참고 링크**: (관련 GitHub Issue / NVIDIA Forum 링크)

---

## 우선 채울 후보 영역 (1차 작성 시 체크)

- [ ] 첫 실행 시 무한 로딩처럼 보이는 셰이더 컴파일 대기 & 캐시 경로 이슈
- [ ] 멀티-NIC 호스트에서 ROS 2 토픽이 보이지 않는 FastDDS 바인딩 이슈
- [ ] 원격 서버 WebRTC 접속 불가 (방화벽/UDP 포트/호스트 IP 설정)
- [ ] USD 에셋 로딩 실패 또는 물리 타임스텝 불안정 이슈
