---
sidebar_position: 3
title: 논문 분석 아카이브 (Papers)
description: DLPR-Fundamental 팀의 Robotics, Autonomous Driving, Vision 논문 분석 및 재현 관점 정리
tags: [papers, research]
status: active
last_verified: 2026-12-06
---

# 논문 분석 아카이브 (Papers)

단순 논문 번역이나 초록 요약이 아니라, **우리 연구에 왜 중요한지 · 핵심 수식/구조 · 재현 난이도와 한계점**을 중심으로 정리합니다.

## 주요 도메인 & 연계 저장소

| 도메인 | 관련 DLPR-Fundamental 저장소 | 분석 예정/후보 논문 |
| :--- | :--- | :--- |
| **Robotic Manipulation / VLA** | `RoboticsDiffusionTransformer`, `RDT-1B-Ablation`, `lerobot`, `r3m` | RDT-1B, R3M, ACT / Diffusion Policy |
| **End-to-End Autonomous Driving** | `TCP`, `e2etransfuser`, `end-to-end-driving` | TCP (NeurIPS '22), TransFuser |
| **Efficient Vision** | `sparsevit` | SparseViT (CVPR '23) |

## 작성 규칙

- 새 논문 분석은 도메인 폴더(`manipulation/`, `autonomous-driving/`, `vision/`) 아래 `<paper-slug>.md`로 추가합니다.
- 수식은 `$...$`, `$$...$$` (KaTeX) 문법을 사용합니다.
- 작성 양식은 저장소 루트의 [논문 분석 템플릿](https://github.com/DLPR-Fundamental/DLPR-Wiki/blob/main/templates/paper-review.md)을 복사해 시작하세요.
