# 실험 6 결과 (자동 생성)

## 요약

| 전처리 | 모델 | 테스트 (시드 42) | 테스트 평균 (시드 0~9) | 검증 | 학습 | 채널 교차검증 (최소~최대) | 교차검증 롱킥 / 패스 / 슛 |
|---|---|---|---|---|---|---|---|
| 전처리 없음 | CNN | 0/3 | 0.3/3 (0 0 1 0 0 0 0 1 1 0) | 3/4 | 12/16 | 44% (40%~50%) | 5/25, 11/25, 28/50 |
| 전처리 없음 | MLP (수업 코드) | 0/3 | 0.1/3 (0 0 0 0 0 1 0 0 0 0) | 3/4 | 11/16 | 35% (30%~40%) | 2/25, 9/25, 24/50 |
| 전처리 있음 (각도 + 좌우 + 시간) | CNN | 2/3 | 1.3/3 (0 2 1 2 1 2 1 2 2 0) | 4/4 | 16/16 | 41% (40%~45%) | 2/25, 16/25, 23/50 |
| 전처리 있음 (각도 + 좌우 + 시간) | MLP (수업 코드) | 1/3 | 0.5/3 (2 1 0 0 0 0 0 0 1 1) | 3/4 | 16/16 | 35% (35%~35%) | 0/25, 15/25, 20/50 |

빠진 클립 (두 조건 공통): everypass_111.5_115.3

교차검증 대상 20개. 가장 많은 클래스만 찍어도 10/20 = 50%


## 전처리 없음 / CNN

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.21 / 0.13 / 0.66 |
| test | pespecialist_156.4_158.0 | pass | shoot | 0.28 / 0.31 / 0.41 |
| test | faletto_305.0_309.5 | shoot | longkick | 0.45 / 0.34 / 0.21 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.25 / 0.28 / 0.47 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.37 / 0.39 / 0.24 |
| val | skilla_024.9_029.3 | shoot | shoot | 0.23 / 0.15 / 0.63 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.25 / 0.17 / 0.58 |

채널 교차검증: 클립별 예측 횟수 (5시드, longkick / pass / shoot)

| 클립 | 정답 | longkick / pass / shoot |
|---|---|---|
| becomeelite_0312_0317 | longkick | 0 / 0 / 5 |
| becomeelite_0401_0406 | longkick | 0 / 0 / 5 |
| cooket5_037.9_042.95 | longkick | 0 / 5 / 0 |
| op1gk_122.85_126.2 | longkick | 5 / 0 / 0 |
| rcperformance_247.0_251.5 | longkick | 0 / 0 / 5 |
| noemie_013.0_017.4 | pass | 0 / 0 / 5 |
| primecoaching_0034_0039 | pass | 0 / 1 / 4 |
| primecoaching_0042_0047 | pass | 0 / 0 / 5 |
| understandsoccer_248.4_253.0 | pass | 0 / 5 / 0 |
| yeongin_126.8_131.6 | pass | 0 / 5 / 0 |
| ayso_007.0_011.7 | shoot | 0 / 0 / 5 |
| channelfcr_0052_0057 | shoot | 2 / 3 / 0 |
| forumsport_152.6_157.0 | shoot | 0 / 0 / 5 |
| goale_217.6_222.6 | shoot | 0 / 0 / 5 |
| mattbrooks_000.6_004.3 | shoot | 1 / 4 / 0 |
| progressive_547.0_550.5 | shoot | 3 / 0 / 2 |
| skilla_024.9_029.3 | shoot | 5 / 0 / 0 |
| snowasmr_0441_0446 | shoot | 1 / 0 / 4 |
| snowasmr_0448_0453 | shoot | 0 / 0 / 5 |
| snowasmr_0458_0503 | shoot | 3 / 0 / 2 |

## 전처리 없음 / MLP (수업 코드)

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | shoot | 0.33 / 0.08 / 0.60 |
| test | pespecialist_156.4_158.0 | pass | shoot | 0.06 / 0.38 / 0.56 |
| test | faletto_305.0_309.5 | shoot | longkick | 0.49 / 0.35 / 0.16 |
| val | rcperformance_247.0_251.5 | longkick | shoot | 0.09 / 0.40 / 0.51 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.18 / 0.62 / 0.19 |
| val | skilla_024.9_029.3 | shoot | shoot | 0.35 / 0.07 / 0.58 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.30 / 0.13 / 0.56 |

채널 교차검증: 클립별 예측 횟수 (5시드, longkick / pass / shoot)

| 클립 | 정답 | longkick / pass / shoot |
|---|---|---|
| becomeelite_0312_0317 | longkick | 0 / 0 / 5 |
| becomeelite_0401_0406 | longkick | 0 / 0 / 5 |
| cooket5_037.9_042.95 | longkick | 0 / 5 / 0 |
| op1gk_122.85_126.2 | longkick | 2 / 3 / 0 |
| rcperformance_247.0_251.5 | longkick | 0 / 0 / 5 |
| noemie_013.0_017.4 | pass | 0 / 0 / 5 |
| primecoaching_0034_0039 | pass | 0 / 0 / 5 |
| primecoaching_0042_0047 | pass | 0 / 0 / 5 |
| understandsoccer_248.4_253.0 | pass | 0 / 5 / 0 |
| yeongin_126.8_131.6 | pass | 1 / 4 / 0 |
| ayso_007.0_011.7 | shoot | 0 / 0 / 5 |
| channelfcr_0052_0057 | shoot | 3 / 2 / 0 |
| forumsport_152.6_157.0 | shoot | 0 / 0 / 5 |
| goale_217.6_222.6 | shoot | 0 / 0 / 5 |
| mattbrooks_000.6_004.3 | shoot | 5 / 0 / 0 |
| progressive_547.0_550.5 | shoot | 1 / 0 / 4 |
| skilla_024.9_029.3 | shoot | 3 / 0 / 2 |
| snowasmr_0441_0446 | shoot | 5 / 0 / 0 |
| snowasmr_0448_0453 | shoot | 0 / 2 / 3 |
| snowasmr_0458_0503 | shoot | 5 / 0 / 0 |

## 전처리 있음 (각도 + 좌우 + 시간) / CNN

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | longkick | 0.67 / 0.02 / 0.31 |
| test | pespecialist_156.4_158.0 | pass | longkick | 0.63 / 0.23 / 0.14 |
| test | faletto_305.0_309.5 | shoot | shoot | 0.11 / 0.32 / 0.57 |
| val | rcperformance_247.0_251.5 | longkick | longkick | 0.56 / 0.02 / 0.43 |
| val | understandsoccer_248.4_253.0 | pass | pass | 0.10 / 0.84 / 0.06 |
| val | skilla_024.9_029.3 | shoot | shoot | 0.38 / 0.13 / 0.49 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.13 / 0.02 / 0.85 |

채널 교차검증: 클립별 예측 횟수 (5시드, longkick / pass / shoot)

| 클립 | 정답 | longkick / pass / shoot |
|---|---|---|
| becomeelite_0312_0317 | longkick | 0 / 0 / 5 |
| becomeelite_0401_0406 | longkick | 0 / 0 / 5 |
| cooket5_037.9_042.95 | longkick | 0 / 5 / 0 |
| op1gk_122.85_126.2 | longkick | 0 / 0 / 5 |
| rcperformance_247.0_251.5 | longkick | 2 / 0 / 3 |
| noemie_013.0_017.4 | pass | 3 / 0 / 2 |
| primecoaching_0034_0039 | pass | 0 / 5 / 0 |
| primecoaching_0042_0047 | pass | 0 / 1 / 4 |
| understandsoccer_248.4_253.0 | pass | 0 / 5 / 0 |
| yeongin_126.8_131.6 | pass | 0 / 5 / 0 |
| ayso_007.0_011.7 | shoot | 3 / 0 / 2 |
| channelfcr_0052_0057 | shoot | 0 / 4 / 1 |
| forumsport_152.6_157.0 | shoot | 0 / 0 / 5 |
| goale_217.6_222.6 | shoot | 0 / 0 / 5 |
| mattbrooks_000.6_004.3 | shoot | 5 / 0 / 0 |
| progressive_547.0_550.5 | shoot | 0 / 0 / 5 |
| skilla_024.9_029.3 | shoot | 0 / 0 / 5 |
| snowasmr_0441_0446 | shoot | 5 / 0 / 0 |
| snowasmr_0448_0453 | shoot | 5 / 0 / 0 |
| snowasmr_0458_0503 | shoot | 5 / 0 / 0 |

## 전처리 있음 (각도 + 좌우 + 시간) / MLP (수업 코드)

| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |
|---|---|---|---|---|
| test | passguide_620.6_623.3 | longkick | longkick | 0.71 / 0.01 / 0.28 |
| test | pespecialist_156.4_158.0 | pass | longkick | 0.76 / 0.10 / 0.14 |
| test | faletto_305.0_309.5 | shoot | pass | 0.02 / 0.59 / 0.38 |
| val | rcperformance_247.0_251.5 | longkick | longkick | 0.58 / 0.04 / 0.38 |
| val | understandsoccer_248.4_253.0 | pass | shoot | 0.17 / 0.31 / 0.51 |
| val | skilla_024.9_029.3 | shoot | shoot | 0.16 / 0.03 / 0.81 |
| val | snowasmr_0448_0453 | shoot | shoot | 0.15 / 0.01 / 0.84 |

채널 교차검증: 클립별 예측 횟수 (5시드, longkick / pass / shoot)

| 클립 | 정답 | longkick / pass / shoot |
|---|---|---|
| becomeelite_0312_0317 | longkick | 0 / 0 / 5 |
| becomeelite_0401_0406 | longkick | 0 / 0 / 5 |
| cooket5_037.9_042.95 | longkick | 0 / 5 / 0 |
| op1gk_122.85_126.2 | longkick | 0 / 0 / 5 |
| rcperformance_247.0_251.5 | longkick | 0 / 0 / 5 |
| noemie_013.0_017.4 | pass | 5 / 0 / 0 |
| primecoaching_0034_0039 | pass | 0 / 5 / 0 |
| primecoaching_0042_0047 | pass | 0 / 5 / 0 |
| understandsoccer_248.4_253.0 | pass | 0 / 0 / 5 |
| yeongin_126.8_131.6 | pass | 0 / 5 / 0 |
| ayso_007.0_011.7 | shoot | 5 / 0 / 0 |
| channelfcr_0052_0057 | shoot | 0 / 0 / 5 |
| forumsport_152.6_157.0 | shoot | 0 / 0 / 5 |
| goale_217.6_222.6 | shoot | 0 / 0 / 5 |
| mattbrooks_000.6_004.3 | shoot | 5 / 0 / 0 |
| progressive_547.0_550.5 | shoot | 5 / 0 / 0 |
| skilla_024.9_029.3 | shoot | 0 / 0 / 5 |
| snowasmr_0441_0446 | shoot | 4 / 1 / 0 |
| snowasmr_0448_0453 | shoot | 4 / 1 / 0 |
| snowasmr_0458_0503 | shoot | 5 / 0 / 0 |
