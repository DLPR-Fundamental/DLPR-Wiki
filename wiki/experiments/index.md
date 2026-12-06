---
sidebar_position: 4
title: 실험 & Ablation 아카이브 (Experiments)
description: 모델 재현, 하이퍼파라미터 튜닝, Ablation Study 및 실패 사례 기록
tags: [experiments, ablation, benchmark]
status: active
last_verified: 2026-12-06
---

# 실험 & Ablation 아카이브 (Experiments)

성공한 결과뿐만 아니라 **"무엇이 안 되었고 왜 안 되었는지"**를 남겨야 팀 전체가 같은 시행착오를 반복하지 않습니다.

## 기록 원칙

1. **재현 가능성**: 코드 커밋 해시, 데이터셋 버전, 핵심 하이퍼파라미터를 함께 명시
2. **비교 기준 (Baseline)**: 무엇과 비교했는지 동일한 평가 지표로 표 작성
3. **실패 사례 기록**: 발산, OOM, Sim-to-Real 갭 등 실패 원인 가설과 다음 액션 정리

## 작성 방법

프로젝트 폴더(예: `rdt-1b/`) 아래에 `<exp-name>.md`를 생성하고, [실험 & Ablation 템플릿](https://github.com/DLPR-Fundamental/DLPR-Wiki/blob/main/templates/experiment-log.md) 양식을 기준으로 기록합니다.
