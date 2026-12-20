# 슛 · 패스 · 롱킥 킥 동작 분류 (AI & Machine Learning Final Project)

MediaPipe 3D 키포인트만 보고 축구 킥 동작을 **롱킥 · 패스 · 슛** 세 가지로 분류합니다.
유튜브에서 자른 클립 45개(학습·검증 36개, 테스트 9개)를 썼고, 클립 하나에는 한 사람이 공을 한 번 차는 장면만 들어 있습니다.

- 보고서: E-class에 PDF로 제출 (`report/final_report/build_pptx.py`로 만듦)
- 실험 기록 (가설 · 바꾼 것 · 결과 · 해석): [`report/EXPERIMENTS.md`](report/EXPERIMENTS.md)의 "# 2차" 부분
- 과제 2(3D 모션 후처리) README는 git 기록에 남아 있습니다 (커밋 `0225a43`).

## 결과 요약

최종 모델은 **실험 3**입니다. 좌표 대신 프레임마다 킥 특징값 18개를 계산해 수업 코드 MLP에 넣었습니다.
베이스라인은 수업 코드를 그대로 돌린 것입니다. 두 모델은 같은 테스트 9개와 같은 교차검증으로 평가했습니다.

| 모델 | 입력 (한 조각) | 테스트 9개 | 채널 교차검증 (5시드) |
|---|---|---|---|
| 베이스라인 MLP (수업 코드 그대로) | 원본 좌표 99개 × 30프레임 | 4/9 | 63% (58~69%) |
| **최종 모델** (실험 3) | 특징값 18개 × 30프레임 | **6/9** | **76%** (75~81%) |

- **채널 교차검증:** 채널(= 유튜브 영상) 하나를 통째로 빼고 학습한 뒤, 뺀 채널을 예측합니다. 처음 보는 사람·장소에서의 정확도를 봅니다. 찍기 기준(가장 많은 클래스만 말하기)은 39%입니다.
- **클래스별 교차검증 정확도:** 롱킥 66% → 76%, 패스 89% → 98%, 슛 35% → 55%.
- **가장 자주 틀리는 것:** 슛을 롱킥으로 봅니다 (55번 중 25번). 테스트에서 틀린 3개도 모두 롱킥으로 봤습니다.

![혼동 행렬: 베이스라인 교차검증 · 최종 교차검증 · 최종 테스트](results/confusion_matrix.png)

행은 정답, 열은 예측입니다. 대각선이 맞힌 수입니다. 교차검증은 클립 36개 × 시드 5개라서 합이 180입니다.

| 실험 | 바꾼 것 | 테스트 | 교차검증 |
|---|---|---|---|
| 0 | 과제 2 후처리 (원본과 비교) | 4/9 | 59% |
| 1 | 전처리: 30fps · 슬로모션 배속 · 차는 순간 앞뒤 1.5초 · 각도 맞추기 | 5/9 | 65% |
| 2 | 좌표 99개 → 킥 특징값 10개 | 8/9 | 64% |
| **3** | **+ 사용자 정의 특징값 8개 (18개)** | **6/9** | **76%** |
| 4 | 실험 3 그대로, 테스트 슛만 작성자가 고른 이상적인 슛 3개로 | 6/9 (슛 2/3) | 74% |

실험 0~2의 테스트 슛은 faletto · ayso이고, 실험 3은 mattbrooks · soccerfactorytv로 바꿨습니다.
실험 4는 실험 3에서 틀린 슛이 작성자가 보기에 자세가 무너진 슛이어서, 모델이 이상적인 슛(goale · faletto · progressive)은 옳게 판단하는지 확인한 실험입니다. goale · progressive는 슛, faletto는 롱킥으로 판단했습니다.

## 1. 설치

**Python 3.10**이 필요합니다. `mediapipe==0.10.21`의 `mp.solutions`는 Python 3.12까지만 동작합니다.

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

- 모든 명령은 저장소 최상위 폴더에서 실행합니다. 수업 코드가 `./data/...` 상대 경로를 씁니다.
- Windows 콘솔에서는 한글·이모지 출력 오류를 막기 위해 먼저 `set PYTHONIOENCODING=utf-8`을 실행합니다 (PowerShell: `$env:PYTHONIOENCODING="utf-8"`).
- 학습·평가에는 영상이 필요 없습니다. 키포인트(`.npz`)와 클립 fps(`data/source/clip_fps.json`)가 저장소에 들어 있습니다.

## 2. 학습

```bash
python scripts/train_final.py
```

- 키포인트 → 과제 2 후처리 → 전처리 → 특징값 18개 → MLP 학습(시드 42) 순서로 진행합니다.
- 학습된 모델을 `checkpoints/final_exp3b.pth`에 저장하고, 테스트 9개의 예측을 출력합니다 (6/9).
- 저장소에는 이미 학습된 `checkpoints/final_exp3b.pth`가 들어 있습니다.

## 3. 데모

**3D 데모 (영상 필요 없음)**

```bash
python scripts/p5_demo_viser.py
```

브라우저에 Viser 뷰어가 열립니다. 오른쪽 패널에서 테스트 클립을 고르면 뼈대가 재생되고, 정답 · 예측 동작 · 확신도 · 세 클래스 확률이 나옵니다. `Ctrl+C`로 끕니다. 이 스크립트는 시작할 때 모델을 같은 시드로 다시 학습해 저장합니다.

**데모 영상 (클립 영상 필요)**

```bash
python scripts/make_demo_video.py        # → data/demo/demo_video.mp4 (약 73초)
```

- 저장한 모델로 테스트 9개를 예측합니다.
- 클립을 0.5배속으로 이어 붙이고, 영상 위에 예측 · 확신도 · 정답 · 맞음/틀림 · 세 클래스 확률을 표시합니다.
- 클립 영상은 저장소에 없으므로 먼저 [5. 데이터](#5-데이터)의 방법으로 받습니다.

## 4. 결과 재현 순서

수업 코드 순서(p1 → p1_2 → p2 → p3 → p4)에 맞춰 정리했습니다. 수업 코드 파일은 고치지 않고, 함수를 가져다 씁니다.

| 단계 | 수업 코드 | 이 프로젝트에서 |
|---|---|---|
| p1 키포인트 추출 | `p1_create_raw_keypoints.py` | `scripts/run_classify.py` 1단계: `data/source/clips/*.mp4` → `data/raw_keypoints/<클래스>/*.npz` (이미 있으면 건너뜀) |
| p1_2 후처리 | `p1_2_post_processing.py` | `p1_4_extra_post_processing.extra_post_process`: 과제 2 후처리. 마지막에 p1_2 높이 보정을 함께 적용 |
| p2 데이터셋 | `p2_create_dataset.py` | 실험마다 `p2.split_video_paths`(시드 42)로 학습·검증을 나눔. 테스트 9개는 `exp0v2b_test9.py` + `exp3v2b_test_swap.py`에서 정함 |
| p3 학습 | `p3_train_mlp.py` | 수업 코드 `ActionMLP`, Adam · lr 0.001 · batch 16 · 30 에폭, 검증 최고 에폭 (`exp2_features.train`) |
| p4 예측 | `p4_predict.py` | 클립마다 조각 2개의 확률 평균 → 클립 하나에 라벨 하나 |

실험별 명령입니다. 각 스크립트는 결과 표를 `report/v2_exp*/result.md`에 저장합니다.

```bash
python scripts/run_classify.py           # 베이스라인: 수업 코드 p1 → p2 → p3 → p4 그대로
python scripts/exp0v2b_test9.py          # 실험 0: 테스트 9개, 원본 vs 과제 2 후처리
python scripts/exp1v2_preprocess.py      # 실험 1: 후처리 + 전처리
python scripts/exp2v2_features.py        # 실험 2: 킥 특징값 10개
python scripts/exp3v2b_test_swap.py      # 실험 3: + 정의 특징값 8개 (테스트 슛 2개 바꿈) = 최종 모델
python scripts/exp3v2c_ideal_test.py     # 실험 4: 테스트 슛을 작성자가 고른 이상적인 슛 3개로 (3개 중 2개를 슛으로 판단)
python scripts/final_analysis.py         # 베이스라인 비교, 혼동 행렬, 조건별 정확도 → report/final_analysis/
python scripts/train_final.py            # 최종 모델 학습·저장
python scripts/plot_results.py           # 정확도 · 혼동 행렬 그림 → results/confusion_matrix.png
```

- `final_analysis.py`의 마지막 그림(`test_grid.png`)과 `make_demo_video.py`만 클립 영상이 필요합니다.
- `run_classify.py`는 클립 영상에서 키포인트를 뽑는 단계부터 시작하므로, 영상이 있어야 처음부터 돌릴 수 있습니다.

## 5. 데이터

- **출처:** `data/source/cut_sheet_clips.py`의 `LIST`에 있습니다. 한 줄이 `클래스 | 채널 | 사용 구간 | YouTube ID`이고, 영상 주소는 `https://youtu.be/<YouTube ID>`입니다.
- **영상 받기:** 저작권과 최종 안내에 따라 영상은 저장소에 올리지 않았습니다. 아래 명령으로 `data/source/clips/<클래스>/`에 다시 받습니다 (yt-dlp와 Node.js 필요).

  ```bash
  python data/source/cut_sheet_clips.py
  ```

- **키포인트와 라벨:** `data/raw_keypoints/<클래스>/<채널>_<시작>_<끝>.npz`에 있습니다. 폴더 이름이 라벨입니다 (`longkick`, `pass`, `shoot`). `data/test_keypoints/`에는 처음 정한 테스트 3개가 있습니다. 나머지 테스트 6개는 파일을 옮기지 않고 스크립트에서 이름으로 가려냅니다.
- **차는 순간 시각:** 영상을 프레임 단위로 보고 적었습니다. `scripts/exp1_preprocess.py`의 `KICK`과 `scripts/exp1v2_preprocess.py`의 `KICK_NEW`에 있습니다.
- **클립 수집 규칙:** 한 사람만, 킥 한 번, 5초 이내, 전신이 보임, 장면 전환 없음, 채널당 최대 3개.

**저장소에 올리지 않은 것** (`.gitignore`에 적혀 있습니다)

- 모든 영상: 원본 · 클립 · 데모 영상. 저작권이 있고 사람 얼굴이 나옵니다.
- 영상 프레임이 들어간 그림: `report/` 아래의 `.jpg`, `report/final_report/assets/*.png`. 그래서 `EXPERIMENTS.md`에서 이 그림을 가리키는 링크는 저장소에서 열리지 않습니다.
- 스크립트로 다시 만드는 중간 파일: `data/dataset/`, 실험별 `X_*.npy` · `y_*.npy` · `best_mlp.pth` 사본.
- 보고서 PPT · PDF와 수업 템플릿 (E-class로 제출).

## 폴더 구성

```
scripts/
  p1_*.py, p2_*.py, p3_*.py, p4_*.py   수업 코드 (고치지 않음). p1_4는 과제 2 추가 후처리
  run_classify.py                       베이스라인: 수업 코드 그대로 실행
  exp0v2b_test9.py ~ exp3v2c_ideal_test.py  실험 0~4 (실험마다 새 파일)
  exp1_preprocess.py, exp2_features.py, exp3_kick_features.py
                                        실험이 가져다 쓰는 함수 (전처리, 특징값 정의)
  train_final.py                        최종 모델 학습·저장
  final_analysis.py                     최종 분석 (베이스라인 비교, 혼동 행렬, 그림)
  plot_results.py                       결과 그림 (results/confusion_matrix.png)
  p5_demo_viser.py, make_demo_video.py  3D 데모, 데모 영상
results/confusion_matrix.png            정확도와 혼동 행렬 그림
checkpoints/final_exp3b.pth             학습된 최종 모델 (가중치 + 표준화 값)
data/raw_keypoints/, data/test_keypoints/  키포인트와 라벨
data/source/cut_sheet_clips.py          클립 출처와 다운로드
data/source/clip_fps.json               클립 fps (영상 없이 재현하기 위해)
report/EXPERIMENTS.md                   실험 기록
report/v2_exp*/, report/final_analysis/ 실험별 결과 표
report/final_report/build_pptx.py       보고서 PPT 만들기 (수업 템플릿 필요)
```

이름에 v2가 없는 `exp*.py`의 `main()`은 클립 21~24개로 했던 1차 실험이고, 최종 결과에는 쓰지 않았습니다. 그중 `exp1_preprocess`, `exp2_features`, `exp3_kick_features`의 함수는 2차 실험이 가져다 씁니다.
