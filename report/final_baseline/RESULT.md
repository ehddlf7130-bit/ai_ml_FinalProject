# 기준 실험 (baseline): 수업 코드 모델 그대로 학습 → 테스트 3개 분류

- 날짜: 2026-12-17
- 실행: `scripts/run_classify.py` (수업 코드 p1 → p2 → p3 를 고치지 않고 호출, 예측은 p4 함수 사용)
- 이 폴더: 그때 저장된 모델(`best_mlp.pth`), 데이터셋(`X_*.npy`, `y_*.npy`, `labels.json`), 결과 페이지(`classify_result.html`)

## 설정 (수업 코드 기본값)

| 항목 | 값 |
|---|---|
| 입력 | BlazePose `pose_world_landmarks` 33관절 × xyz = 99, 보정 없음 |
| 조각 | 30프레임, 15프레임 간격 (`SEQ_LENGTH=30`, `STRIDE=15`) |
| 모델 | MLP 2970 → 128 → 64 → 3 (ReLU) |
| 학습 | 30 에폭, batch 16, Adam lr 0.001, 시드 42 |
| 저장 | 검증 정확도가 최고 기록을 넘을 때만 저장 → **6번째 에폭 모델** (검증 0.583) |
| 클래스 | longkick 0, pass 1, shoot 2 |

## 데이터 나누기 (클립 단위)

| 구분 | longkick | pass | shoot | 조각 수 |
|---|---|---|---|---|
| 학습 | 5 | 4 | 6 | 138 |
| 검증 (p2가 시드 42로 고름) | everypass | primecoaching_0042 | snowasmr_0458 | 24 |
| 테스트 (사용자 지정) | passguide_620.6_623.3 | pespecialist_156.4_158.0 | faletto_305.0_309.5 | – |

## 결과

| 구분 | 맞힘 |
|---|---|
| 테스트 | **0/3** |
| 검증 | 1/3 |
| 학습 | 13/15 |

테스트 클립별 (확률 = 모든 조각의 softmax 평균, 순서 longkick / pass / shoot)

| 클립 | 정답 | 예측 | 확률 |
|---|---|---|---|
| passguide_620.6_623.3 (162프레임) | longkick | shoot | 0.39 / 0.02 / 0.59 |
| pespecialist_156.4_158.0 (48프레임) | pass | shoot | 0.43 / 0.04 / 0.53 |
| faletto_305.0_309.5 (135프레임) | shoot | longkick | 0.68 / 0.27 / 0.05 |

학습 곡선: 학습 정확도는 1 에폭 0.38 → 27 에폭 1.00, 검증 손실은 2 에폭 0.90 → 30 에폭 2.85 로 계속 커짐 (과적합).
에폭별 전체 로그는 `classify_result.html` 맨 아래에 있다.
