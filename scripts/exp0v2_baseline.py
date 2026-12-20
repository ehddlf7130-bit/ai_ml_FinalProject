# 2차 실험 0 (2026-12-20): 새 클립 45개로 수업 코드를 그대로 돌린 기준 실험.
# run_classify.py(p1 추출 -> p2 -> p3 -> p4 예측)를 고치지 않고 돌리고, 1차 때 방법을 고르던 채널 교차검증을 더한다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp0v2_baseline.py
# 결과: report/v2_exp0_baseline/ (result.md, run_log.txt, 모델·데이터셋 사본), 클립별 영상 페이지는 data/output/classify_result.html
import contextlib, io, runpy, shutil, sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1

OUT = ROOT / "report" / "v2_exp0_baseline"
OUT.mkdir(parents=True, exist_ok=True)

# 1) 수업 코드 그대로
log = io.StringIO()
with contextlib.redirect_stdout(log):
    runpy.run_path(str(ROOT / "scripts" / "run_classify.py"), run_name="__main__")
(OUT / "run_log.txt").write_text(log.getvalue(), encoding="utf-8")
for f in ["X_train.npy", "y_train.npy", "X_val.npy", "y_val.npy", "labels.json"]:
    shutil.copy(ROOT / "data" / "dataset" / f, OUT / f)
shutil.copy(ROOT / "checkpoints" / "best_mlp.pth", OUT / "best_mlp.pth")
scores = [l for l in log.getvalue().splitlines() if l.startswith("-->")]

# 2) 채널 교차검증 (1차 실험 1의 "없음"과 같은 방법: 원본 좌표, 테스트 3개 제외, 시드 5개)
paths = sorted(e1.RAW.glob("*/*.npz"))
data = {p: e1.preprocess(p, ()) for p in paths}
acc, conf = e1.channel_cv(data)
count = Counter(p.parent.name for p in paths)
majority = max(count.values()) / len(paths)
channels = len({p.stem.split("_")[0] for p in paths})

md = ["# 2차 실험 0 결과 (자동 생성)", "",
      f"- 클립: 학습·검증 {len(paths)}개 ({', '.join(f'{c} {n}' for c, n in sorted(count.items()))}), 채널 {channels}개, 테스트 3개 따로",
      *[f"- {s.strip('-> ')}" for s in scores],
      f"- 채널 교차검증: {np.mean(acc):.0%} (시드별 {', '.join(f'{a:.0%}' for a in acc)})",
      f"- 찍기 기준 (가장 많은 클래스만 말하기): {majority:.0%}", "",
      "채널 교차검증 혼동표 (행 = 정답, 5시드 합계)", "", "| 정답 \\ 예측 | longkick | pass | shoot |", "|---|---|---|---|"]
md += [f"| {c} ({conf[i].sum()}) | " + " | ".join(map(str, conf[i])) + " |" for i, c in enumerate(["longkick", "pass", "shoot"])]
(OUT / "result.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
