# 실험 1 결과 (자동 생성)

| 전처리 | 테스트 | 검증 | 학습 | 채널 교차검증 (5시드 평균, 최소~최대) |
|---|---|---|---|---|
| base | 0/3 | 1/3 | 13/15 | 26% (22%~28%) |
| view | 0/3 | 2/3 | 15/15 | 19% (17%~22%) |
| mirror | 0/3 | 2/3 | 8/15 | 28% (22%~33%) |
| time | 0/3 | 2/3 | 9/14 | 22% (18%~24%) |
| view+mirror | 0/3 | 2/3 | 15/15 | 23% (17%~28%) |
| view+time | 0/3 | 2/3 | 11/14 | 9% (6%~12%) |
| mirror+time | 2/3 | 2/3 | 9/14 | 13% (6%~18%) |
| view+mirror+time | 1/3 | 2/3 | 13/14 | 34% (29%~35%) |

## base

빠진 클립 (실제 길이가 45프레임보다 짧음): 없음

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.39 / 0.02 / 0.59 |
| test | pespecialist_156.4_158.0 | pass | shoot X | 0.43 / 0.04 / 0.53 |
| test | faletto_305.0_309.5 | shoot | longkick X | 0.68 / 0.27 / 0.05 |
| val | everypass_111.5_115.3 | longkick | pass X | 0.40 / 0.48 / 0.11 |
| val | primecoaching_0042_0047 | pass | shoot X | 0.28 / 0.29 / 0.44 |
| val | snowasmr_0458_0503 | shoot | shoot O | 0.23 / 0.03 / 0.74 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 8 / 7 / 15
- pass: 1 / 10 / 14
- shoot: 23 / 7 / 5

## view

빠진 클립 (실제 길이가 45프레임보다 짧음): 없음

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.26 / 0.07 / 0.67 |
| test | pespecialist_156.4_158.0 | pass | longkick X | 0.76 / 0.00 / 0.24 |
| test | faletto_305.0_309.5 | shoot | longkick X | 0.78 / 0.14 / 0.09 |
| val | everypass_111.5_115.3 | longkick | longkick O | 0.52 / 0.23 / 0.26 |
| val | primecoaching_0042_0047 | pass | shoot X | 0.27 / 0.36 / 0.37 |
| val | snowasmr_0458_0503 | shoot | shoot O | 0.09 / 0.05 / 0.86 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 7 / 0 / 23
- pass: 7 / 5 / 13
- shoot: 12 / 18 / 5

## mirror

빠진 클립 (실제 길이가 45프레임보다 짧음): 없음

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.33 / 0.10 / 0.57 |
| test | pespecialist_156.4_158.0 | pass | shoot X | 0.31 / 0.19 / 0.49 |
| test | faletto_305.0_309.5 | shoot | longkick X | 0.38 / 0.27 / 0.35 |
| val | everypass_111.5_115.3 | longkick | longkick O | 0.36 / 0.31 / 0.33 |
| val | primecoaching_0042_0047 | pass | shoot X | 0.33 / 0.29 / 0.38 |
| val | snowasmr_0458_0503 | shoot | shoot O | 0.33 / 0.09 / 0.58 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 5 / 10 / 15
- pass: 9 / 10 / 6
- shoot: 20 / 5 / 10

## time

빠진 클립 (실제 길이가 45프레임보다 짧음): everypass_111.5_115.3

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.23 / 0.19 / 0.58 |
| test | pespecialist_156.4_158.0 | pass | shoot X | 0.18 / 0.41 / 0.41 |
| test | faletto_305.0_309.5 | shoot | longkick X | 0.48 / 0.29 / 0.23 |
| val | rcperformance_247.0_251.5 | longkick | shoot X | 0.12 / 0.41 / 0.46 |
| val | understandsoccer_248.4_253.0 | pass | pass O | 0.25 / 0.48 / 0.27 |
| val | ayso_007.0_011.7 | shoot | shoot O | 0.25 / 0.21 / 0.53 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 0 / 10 / 15
- pass: 13 / 5 / 7
- shoot: 15 / 6 / 14

## view+mirror

빠진 클립 (실제 길이가 45프레임보다 짧음): 없음

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.31 / 0.09 / 0.60 |
| test | pespecialist_156.4_158.0 | pass | shoot X | 0.00 / 0.00 / 1.00 |
| test | faletto_305.0_309.5 | shoot | longkick X | 0.69 / 0.30 / 0.00 |
| val | everypass_111.5_115.3 | longkick | longkick O | 0.55 / 0.25 / 0.20 |
| val | primecoaching_0042_0047 | pass | shoot X | 0.10 / 0.37 / 0.53 |
| val | snowasmr_0458_0503 | shoot | shoot O | 0.13 / 0.01 / 0.86 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 11 / 8 / 11
- pass: 11 / 5 / 9
- shoot: 21 / 9 / 5

## view+time

빠진 클립 (실제 길이가 45프레임보다 짧음): everypass_111.5_115.3

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.29 / 0.25 / 0.46 |
| test | pespecialist_156.4_158.0 | pass | shoot X | 0.12 / 0.43 / 0.46 |
| test | faletto_305.0_309.5 | shoot | longkick X | 0.50 / 0.28 / 0.22 |
| val | rcperformance_247.0_251.5 | longkick | pass X | 0.21 / 0.42 / 0.36 |
| val | understandsoccer_248.4_253.0 | pass | pass O | 0.19 / 0.43 / 0.38 |
| val | ayso_007.0_011.7 | shoot | shoot O | 0.31 / 0.30 / 0.39 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 0 / 0 / 25
- pass: 5 / 8 / 12
- shoot: 15 / 20 / 0

## mirror+time

빠진 클립 (실제 길이가 45프레임보다 짧음): everypass_111.5_115.3

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.17 / 0.19 / 0.64 |
| test | pespecialist_156.4_158.0 | pass | pass O | 0.24 / 0.40 / 0.37 |
| test | faletto_305.0_309.5 | shoot | shoot O | 0.27 / 0.36 / 0.37 |
| val | rcperformance_247.0_251.5 | longkick | shoot X | 0.18 / 0.26 / 0.56 |
| val | understandsoccer_248.4_253.0 | pass | pass O | 0.26 / 0.43 / 0.32 |
| val | ayso_007.0_011.7 | shoot | shoot O | 0.18 / 0.20 / 0.61 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 0 / 10 / 15
- pass: 10 / 7 / 8
- shoot: 26 / 5 / 4

## view+mirror+time

빠진 클립 (실제 길이가 45프레임보다 짧음): everypass_111.5_115.3

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot X | 0.27 / 0.24 / 0.49 |
| test | pespecialist_156.4_158.0 | pass | pass O | 0.33 / 0.37 / 0.30 |
| test | faletto_305.0_309.5 | shoot | pass X | 0.19 / 0.42 / 0.39 |
| val | rcperformance_247.0_251.5 | longkick | shoot X | 0.28 / 0.24 / 0.48 |
| val | understandsoccer_248.4_253.0 | pass | pass O | 0.26 / 0.41 / 0.34 |
| val | ayso_007.0_011.7 | shoot | shoot O | 0.29 / 0.29 / 0.41 |

채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)

- longkick: 0 / 10 / 15
- pass: 3 / 19 / 3
- shoot: 25 / 0 / 10
