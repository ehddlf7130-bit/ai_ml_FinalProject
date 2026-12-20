# 실험 4 결과 (자동 생성)

## 요약

| 학습에서 뺀 클립 | 특징값 | 테스트 (시드 42) | 테스트 평균 (시드 0~9) | 채널 교차검증 | 교차검증 롱킥 / 패스 / 슛 |
|---|---|---|---|---|---|
| channelfcr, mattbrooks | 실험 2 특징값 (일반 10개) | 2/3 | 1.7/3 (1 2 1 3 1 1 2 2 2 2) | 37% | 9/25, 19/25, 0/25 |
| channelfcr, mattbrooks | 실험 3 특징값 (사용자 설명 8개) | 3/3 | 2.6/3 (3 2 2 3 3 2 2 3 3 3) | 33% | 5/25, 20/25, 0/25 |
| 없음 | 실험 2 특징값 (일반 10개) | 2/3 | 1.2/3 (2 1 1 2 0 0 1 2 1 2) | 34% | 6/25, 18/25, 5/35 |
| 없음 | 실험 3 특징값 (사용자 설명 8개) | 1/3 | 1.3/3 (1 1 1 1 1 1 2 1 2 2) | 22% | 2/25, 17/25, 0/35 |

# 학습에서 뺀 클립: channelfcr, mattbrooks

교차검증 대상: 남은 15개 클립. 가장 많은 클래스만 찍어도 5/15 = 33%

## 실험 2 특징값 (일반 10개) (뺀 클립: channelfcr, mattbrooks)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 2/3 | 2/3 | 10/12 | 37% (33%~40%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.36 / 0.23 / 0.41 |
| test | pespecialist_156.4_158.0 | pass | pass | 0.27 / 0.41 / 0.32 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.38 / 0.21 / 0.41 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.33 / 0.26 / 0.41 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.32 / 0.40 / 0.28 |
| val | snowasmr_0441_0446 | shoot | shoot | 0.31 / 0.24 / 0.45 |
| excluded | channelfcr_0052_0057 | shoot | shoot | 0.34 / 0.27 / 0.39 |
| excluded | mattbrooks_000.6_004.3 | shoot | shoot | 0.30 / 0.22 / 0.48 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 9 / 4 / 12
- pass: 6 / 19 / 0
- shoot: 15 / 10 / 0

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)

- channelfcr_0052_0057: 5 / 0 / 0
- mattbrooks_000.6_004.3: 5 / 0 / 0

## 실험 3 특징값 (사용자 설명 8개) (뺀 클립: channelfcr, mattbrooks)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 3/3 | 3/3 | 12/12 | 33% (33%~33%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | longkick | 0.72 / 0.00 / 0.28 |
| test | pespecialist_156.4_158.0 | pass | pass | 0.41 / 0.58 / 0.00 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.00 / 0.00 / 1.00 |
| val | rcperformance_247.0_251.5 | longkick | longkick | 0.86 / 0.01 / 0.13 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.01 / 0.99 / 0.00 |
| val | snowasmr_0441_0446 | shoot | shoot | 0.10 / 0.00 / 0.90 |
| excluded | channelfcr_0052_0057 | shoot | longkick | 0.72 / 0.21 / 0.07 |
| excluded | mattbrooks_000.6_004.3 | shoot | longkick | 0.75 / 0.07 / 0.18 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 5 / 5 / 15
- pass: 5 / 20 / 0
- shoot: 20 / 5 / 0

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)

- channelfcr_0052_0057: 5 / 0 / 0
- mattbrooks_000.6_004.3: 5 / 0 / 0

# 학습에서 뺀 클립: 없음

교차검증 대상: 남은 17개 클립. 가장 많은 클래스만 찍어도 7/17 = 41%

## 실험 2 특징값 (일반 10개) (뺀 클립: 없음)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 2/3 | 1/3 | 12/14 | 34% (29%~41%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.28 / 0.20 / 0.52 |
| test | pespecialist_156.4_158.0 | pass | pass | 0.24 / 0.39 / 0.37 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.34 / 0.22 / 0.44 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.27 / 0.24 / 0.48 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.32 / 0.40 / 0.28 |
| val | ayso_007.0_011.7 | shoot | pass | 0.28 / 0.37 / 0.35 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 6 / 4 / 15
- pass: 5 / 18 / 2
- shoot: 20 / 10 / 5

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)


## 실험 3 특징값 (사용자 설명 8개) (뺀 클립: 없음)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 1/3 | 2/3 | 10/14 | 22% (18%~29%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.33 / 0.19 / 0.48 |
| test | pespecialist_156.4_158.0 | pass | shoot | 0.32 / 0.31 / 0.36 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.23 / 0.26 / 0.51 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.26 / 0.23 / 0.51 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.32 / 0.35 / 0.33 |
| val | ayso_007.0_011.7 | shoot | shoot | 0.26 / 0.35 / 0.39 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 2 / 4 / 19
- pass: 4 / 17 / 4
- shoot: 30 / 5 / 0

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)


