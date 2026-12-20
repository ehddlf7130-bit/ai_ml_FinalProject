# 정확도와 혼동 행렬을 그림으로 저장한다 (영상 · 재학습 필요 없음).
# 입력: report/final_analysis/numbers.json (scripts/final_analysis.py가 만든 값)
# 출력: results/confusion_matrix.png
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NAMES = ["longkick", "pass", "shoot"]


def main():
    num = json.loads((ROOT / "report/final_analysis/numbers.json").read_text(encoding="utf-8"))
    b, f = num["baseline"], num["final"]
    panels = [
        (b["conf"], f"Baseline MLP - channel CV\naccuracy {b['cv']:.0%} (5 seeds)"),
        (f["conf"], f"Final model - channel CV\naccuracy {f['cv']:.0%} (5 seeds)"),
        (f["test_conf"], f"Final model - test 9 clips\naccuracy {f['test']}"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    for ax, (m, title) in zip(axes, panels):
        m = np.array(m)
        assert m.shape == (3, 3)
        ax.imshow(m, cmap="Blues")
        for i in range(3):
            for j in range(3):
                ax.text(j, i, m[i, j], ha="center", va="center", fontsize=14,
                        color="white" if m[i, j] > m.max() / 2 else "black")
        ax.set_xticks(range(3), NAMES)
        ax.set_yticks(range(3), NAMES)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("True")
        ax.set_title(title)
    fig.tight_layout()
    out = ROOT / "results/confusion_matrix.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=120)
    print("saved", out)


if __name__ == "__main__":
    main()
