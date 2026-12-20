# 실험 5 결과 (자동 생성): 새 슛 3개 추가 후 실험 4 재실행

## 요약

| 학습에서 뺀 클립 | 특징값 | 테스트 (시드 42) | 테스트 평균 (시드 0~9) | 채널 교차검증 | 교차검증 롱킥 / 패스 / 슛 |
|---|---|---|---|---|---|
| channelfcr, mattbrooks | 실험 2 특징값 (일반 10개) | 2/3 | 2.7/3 (2 3 3 2 2 3 3 3 3 3) | 51% | 11/25, 20/25, 15/40 |
| channelfcr, mattbrooks | 실험 3 특징값 (사용자 설명 8개) | 1/3 | 1.8/3 (1 2 3 1 1 3 2 1 1 3) | 42% | 3/25, 25/25, 10/40 |
| 없음 | 실험 2 특징값 (일반 10개) | 2/3 | 1.8/3 (2 2 1 2 1 2 2 2 2 2) | 39% | 6/25, 20/25, 13/50 |
| 없음 | 실험 3 특징값 (사용자 설명 8개) | 1/3 | 1.0/3 (1 1 1 1 1 1 1 1 1 1) | 35% | 0/25, 25/25, 10/50 |

# 학습에서 뺀 클립: channelfcr, mattbrooks

교차검증 대상: 남은 18개 클립. 가장 많은 클래스만 찍어도 8/18 = 44%

## 실험 2 특징값 (일반 10개) (뺀 클립: channelfcr, mattbrooks)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 2/3 | 3/4 | 13/14 | 51% (50%~56%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.45 / 0.06 / 0.49 |
| test | pespecialist_156.4_158.0 | pass | pass | 0.06 / 0.81 / 0.13 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.33 / 0.03 / 0.65 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.31 / 0.10 / 0.59 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.12 / 0.77 / 0.12 |
| val | goale_217.6_222.6 | shoot | shoot | 0.11 / 0.03 / 0.86 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.16 / 0.03 / 0.81 |
| excluded | channelfcr_0052_0057 | shoot | longkick | 0.42 / 0.20 / 0.38 |
| excluded | mattbrooks_000.6_004.3 | shoot | shoot | 0.21 / 0.04 / 0.75 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 11 / 4 / 10
- pass: 1 / 20 / 4
- shoot: 15 / 10 / 15

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)

- channelfcr_0052_0057: 5 / 0 / 0
- mattbrooks_000.6_004.3: 5 / 0 / 0

## 실험 3 특징값 (사용자 설명 8개) (뺀 클립: channelfcr, mattbrooks)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 1/3 | 3/4 | 11/14 | 42% (39%~44%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.34 / 0.20 / 0.46 |
| test | pespecialist_156.4_158.0 | pass | shoot | 0.32 / 0.31 / 0.37 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.25 / 0.27 / 0.48 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.28 / 0.24 / 0.48 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.32 / 0.36 / 0.32 |
| val | goale_217.6_222.6 | shoot | shoot | 0.35 / 0.23 / 0.42 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.28 / 0.21 / 0.51 |
| excluded | channelfcr_0052_0057 | shoot | shoot | 0.32 / 0.28 / 0.40 |
| excluded | mattbrooks_000.6_004.3 | shoot | shoot | 0.34 / 0.27 / 0.39 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 3 / 5 / 17
- pass: 0 / 25 / 0
- shoot: 25 / 5 / 10

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)

- channelfcr_0052_0057: 5 / 0 / 0
- mattbrooks_000.6_004.3: 5 / 0 / 0


### 슛 클립별 교차검증 예측: 실험 2 특징값 (일반 10개) (뺀 클립: channelfcr, mattbrooks)

| 클립 | 새 슛 | longkick / pass / shoot (5시드) |
|---|---|---|
| ayso_007.0_011.7 |  | 0 / 5 / 0 |
| forumsport_152.6_157.0 | ✅ | 0 / 0 / 5 |
| goale_217.6_222.6 | ✅ | 0 / 0 / 5 |
| progressive_547.0_550.5 | ✅ | 0 / 0 / 5 |
| skilla_024.9_029.3 |  | 0 / 5 / 0 |
| snowasmr_0441_0446 |  | 5 / 0 / 0 |
| snowasmr_0448_0453 |  | 5 / 0 / 0 |
| snowasmr_0458_0503 |  | 5 / 0 / 0 |

### 슛 클립별 교차검증 예측: 실험 3 특징값 (사용자 설명 8개) (뺀 클립: channelfcr, mattbrooks)

| 클립 | 새 슛 | longkick / pass / shoot (5시드) |
|---|---|---|
| ayso_007.0_011.7 |  | 0 / 5 / 0 |
| forumsport_152.6_157.0 | ✅ | 0 / 0 / 5 |
| goale_217.6_222.6 | ✅ | 5 / 0 / 0 |
| progressive_547.0_550.5 | ✅ | 0 / 0 / 5 |
| skilla_024.9_029.3 |  | 5 / 0 / 0 |
| snowasmr_0441_0446 |  | 5 / 0 / 0 |
| snowasmr_0448_0453 |  | 5 / 0 / 0 |
| snowasmr_0458_0503 |  | 5 / 0 / 0 |

# 학습에서 뺀 클립: 없음

교차검증 대상: 남은 20개 클립. 가장 많은 클래스만 찍어도 10/20 = 50%

## 실험 2 특징값 (일반 10개) (뺀 클립: 없음)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 2/3 | 3/4 | 13/16 | 39% (35%~45%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.29 / 0.21 / 0.50 |
| test | pespecialist_156.4_158.0 | pass | pass | 0.22 / 0.41 / 0.37 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.29 / 0.21 / 0.50 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.27 / 0.24 / 0.49 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.29 / 0.41 / 0.30 |
| val | skilla_024.9_029.3 | shoot | shoot | 0.27 / 0.30 / 0.43 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.25 / 0.21 / 0.55 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 6 / 5 / 14
- pass: 5 / 20 / 0
- shoot: 26 / 11 / 13

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)


## 실험 3 특징값 (사용자 설명 8개) (뺀 클립: 없음)

| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |
|---|---|---|---|
| 1/3 | 3/4 | 12/16 | 35% (30%~40%) |

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.30 / 0.09 / 0.62 |
| test | pespecialist_156.4_158.0 | pass | shoot | 0.26 / 0.29 / 0.45 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.21 / 0.31 / 0.48 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.18 / 0.09 / 0.73 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.28 / 0.42 / 0.30 |
| val | skilla_024.9_029.3 | shoot | shoot | 0.34 / 0.23 / 0.43 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.18 / 0.08 / 0.74 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 0 / 5 / 20
- pass: 0 / 25 / 0
- shoot: 35 / 5 / 10

학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)



### 슛 클립별 교차검증 예측: 실험 2 특징값 (일반 10개) (뺀 클립: 없음)

| 클립 | 새 슛 | longkick / pass / shoot (5시드) |
|---|---|---|
| ayso_007.0_011.7 |  | 0 / 5 / 0 |
| channelfcr_0052_0057 |  | 5 / 0 / 0 |
| forumsport_152.6_157.0 | ✅ | 5 / 0 / 0 |
| goale_217.6_222.6 | ✅ | 0 / 0 / 5 |
| mattbrooks_000.6_004.3 |  | 0 / 0 / 5 |
| progressive_547.0_550.5 | ✅ | 1 / 1 / 3 |
| skilla_024.9_029.3 |  | 0 / 5 / 0 |
| snowasmr_0441_0446 |  | 5 / 0 / 0 |
| snowasmr_0448_0453 |  | 5 / 0 / 0 |
| snowasmr_0458_0503 |  | 5 / 0 / 0 |

### 슛 클립별 교차검증 예측: 실험 3 특징값 (사용자 설명 8개) (뺀 클립: 없음)

| 클립 | 새 슛 | longkick / pass / shoot (5시드) |
|---|---|---|
| ayso_007.0_011.7 |  | 0 / 5 / 0 |
| channelfcr_0052_0057 |  | 5 / 0 / 0 |
| forumsport_152.6_157.0 | ✅ | 0 / 0 / 5 |
| goale_217.6_222.6 | ✅ | 4 / 0 / 1 |
| mattbrooks_000.6_004.3 |  | 5 / 0 / 0 |
| progressive_547.0_550.5 | ✅ | 1 / 0 / 4 |
| skilla_024.9_029.3 |  | 5 / 0 / 0 |
| snowasmr_0441_0446 |  | 5 / 0 / 0 |
| snowasmr_0448_0453 |  | 5 / 0 / 0 |
| snowasmr_0458_0503 |  | 5 / 0 / 0 |

