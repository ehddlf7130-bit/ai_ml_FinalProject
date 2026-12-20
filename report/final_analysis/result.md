# 최종 분석 (자동 생성)

| 모델 | 입력 | 테스트 (실험 3-b의 9개) | 채널 교차검증 (5시드) |
|---|---|---|---|
| 베이스라인 MLP (수업 코드 그대로) | 원본 좌표 99개 × 30프레임 | 4/9 | 63% (58%, 61%, 61%, 67%, 69%) |
| 최종 모델 (실험 3-b) | 특징값 18개 × 30프레임 | 6/9 | 76% (75%, 75%, 75%, 81%, 75%) |

## 혼동표 (행 = 정답, 열 = 롱킥 / 패스 / 슛)

- 베이스라인 교차검증: [[46, 5, 19], [6, 49, 0], [36, 0, 19]]
- 최종 교차검증: [[53, 3, 14], [0, 54, 1], [25, 0, 30]]
- 최종 테스트: [[3, 0, 0], [1, 2, 0], [2, 0, 1]]

## 베이스라인 테스트 예측

- op1gk_122.85_126.2: 정답 longkick, 예측 longkick (0.75 / 0.23 / 0.02)
- vinnythegk_207.0_212.3: 정답 longkick, 예측 longkick (0.67 / 0.00 / 0.33)
- chukjeongwon_436.5_441.5: 정답 pass, 예측 longkick (0.78 / 0.00 / 0.22)
- noemie_013.0_017.4: 정답 pass, 예측 shoot (0.47 / 0.00 / 0.53)
- marinos_145.9_150.9: 정답 shoot, 예측 shoot (0.39 / 0.00 / 0.61)
- mattbrooks_000.6_004.3: 정답 shoot, 예측 longkick (0.66 / 0.15 / 0.19)
- soccerfactorytv_116.0_120.5: 정답 shoot, 예측 longkick (0.59 / 0.00 / 0.41)
- passguide_620.6_623.3: 정답 longkick, 예측 longkick (0.54 / 0.00 / 0.46)
- pespecialist_156.4_158.0: 정답 pass, 예측 longkick (0.82 / 0.01 / 0.18)

## 조건별 교차검증 정확도 (최종 모델, 5시드)

| 조건 | 정확도 | 클립 수 | 클래스별 클립 수 |
|---|---|---|---|
| 차는 발: 오른발 | 77% | 29 | {'longkick': 11, 'pass': 10, 'shoot': 8} |
| 차는 발: 왼발 | 71% | 7 | {'longkick': 3, 'pass': 1, 'shoot': 3} |
| 촬영 각도: 옆 (엉덩이 선 45° 이상) | 67% | 9 | {'longkick': 2, 'pass': 2, 'shoot': 5} |
| 촬영 각도: 정면·뒤 (45° 미만) | 79% | 27 | {'longkick': 12, 'pass': 9, 'shoot': 6} |
| fps: 30 | 76% | 30 | {'longkick': 9, 'pass': 11, 'shoot': 10} |
| fps: 25·60 | 77% | 6 | {'longkick': 5, 'pass': 0, 'shoot': 1} |

## 틀린 테스트 클립: 예측 클래스 쪽에 더 가까운 특징값 (18개 중) (값 / 정답 평균 / 예측 평균)

- noemie_013.0_017.4: knee_support 164.96 / 135.53 / 160.99; trunk_lean -6.13 / 5.23 / -4.69; ankle_point 114.54 / 92.13 / 119.06; arm_spread 3.21 / 1.96 / 3.05; pelvis_turn 127.74 / 34.33 / 82.59; trunk_fwd -5.79 / 3.56 / -3.78; com_ahead -0.32 / -0.01 / -0.33; ankle_point 114.54 / 92.13 / 119.06
- mattbrooks_000.6_004.3: 없음
- soccerfactorytv_116.0_120.5: 없음

## 클립별 교차검증 (5시드 중 맞힌 수, 차는 발, 촬영 각도, fps)

- longkick becomeelite_0312_0317: 0/5, R, 41°, 30fps
- longkick conorokeefe_501.3_506.8: 0/5, R, 34°, 30fps
- longkick lvgk_324.5_329.1: 1/5, R, 21°, 60fps
- longkick hlumelogk_156.9_201.0: 2/5, R, 12°, 60fps
- longkick acceleratefootball_242.5_246.8: 5/5, R, 33°, 30fps
- longkick acceleratefootball_252.0_257.0: 5/5, R, 34°, 30fps
- longkick alexramos_054.5_059.8: 5/5, R, 36°, 30fps
- longkick alexramos_131.0_136.5: 5/5, R, 47°, 30fps
- longkick becomeelite_0401_0406: 5/5, R, 37°, 30fps
- longkick conorokeefe_240.5_246.0: 5/5, R, 34°, 30fps
- longkick cooket5_037.9_042.95: 5/5, L, 28°, 30fps
- longkick kitlab_005.0_010.0: 5/5, R, 8°, 25fps
- longkick rcperformance_247.0_251.5: 5/5, L, 85°, 60fps
- longkick unisport_051.0_056.0: 5/5, L, 8°, 60fps
- pass lmfussball_032.4_033.9: 4/5, R, 20°, 30fps
- pass glosemeyer85_012.5_018.0: 5/5, R, 53°, 30fps
- pass jerseymikes_056.2_101.3: 5/5, R, 11°, 30fps
- pass lmfussball_005.0_006.6: 5/5, R, 14°, 30fps
- pass lmfussball_009.9_011.5: 5/5, R, 16°, 30fps
- pass primecoaching_0034_0039: 5/5, L, 21°, 30fps
- pass primecoaching_0042_0047: 5/5, R, 69°, 30fps
- pass saitv_322.3_323.9: 5/5, R, 8°, 30fps
- pass saitv_357.4_358.8: 5/5, R, 10°, 30fps
- pass soccertutorial_024.0_028.5: 5/5, R, 17°, 30fps
- pass yeongin_128.9_130.5: 5/5, R, 0°, 30fps
- shoot 7mlc_056.4_100.6: 0/5, L, 73°, 30fps
- shoot 7mlc_337.7_341.7: 0/5, R, 59°, 30fps
- shoot 7mlc_411.4_415.8: 0/5, L, 81°, 30fps
- shoot nextmotivation_609.5_614.3: 0/5, R, 19°, 30fps
- shoot soccerfactorytv_209.6_214.6: 0/5, R, 10°, 30fps
- shoot 9kang_314.0_318.4: 5/5, R, 20°, 30fps
- shoot ayso_007.0_011.7: 5/5, R, 37°, 29fps
- shoot forumsport_152.6_157.0: 5/5, R, 59°, 30fps
- shoot goale_217.6_222.6: 5/5, R, 9°, 30fps
- shoot progressive_547.0_550.5: 5/5, L, 17°, 30fps
- shoot faletto_305.0_309.5: 5/5, R, 72°, 30fps
