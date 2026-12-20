# 실험 5: 정의에 맞는 슛 3개(progressive, forumsport, goale)를 추가하고 실험 4를 그대로 다시 돌린다.
# 코드·조건은 실험 4와 같다. 바뀐 것은 데이터뿐이라 실험 4 함수를 그대로 쓰고, 결과만 따로 저장해 실험 4 기록을 남긴다.
#   .venv\Scripts\python.exe scripts\exp5_new_shoots.py
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1
import exp4_exclude_train as e4
import exp2_features as e2, exp3_kick_features as e3
import numpy as np
from exp2_features import NAMES, windows, train

NEW = {"progressive_547.0_550.5", "forumsport_152.6_157.0", "goale_217.6_222.6"}


def per_clip(ex_set):
    """채널 교차검증에서 슛 클립 하나하나가 5시드 중 몇 번 슛으로 맞았나 (새 슛이 실제로 맞는지 보려고)."""
    keep, data_m, K = [], {}, {}
    for p in sorted(e1.RAW.glob("*/*.npz")):
        m = e1.preprocess(p, e2.STEPS)
        if m is None or p.stem in ex_set:
            continue
        keep.append(p); data_m[p], K[p] = m, e3.kick_frame(p)
    lines = []
    for name, (feats, fn) in e4.FEATURE_SETS.items():
        e2.FEATURES = feats
        W = {p: windows(fn(m, K[p])) for p, m in data_m.items()}
        lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
        hit = {p: [0, 0, 0] for p in keep if p.parent.name == "shoot"}
        for seed in e1.CV_SEEDS:
            for ch in sorted({e4.chan(p) for p in keep}):
                inn = [p for p in keep if e4.chan(p) != ch]
                f = train([W[p] for p in inn], [lab(p) for p in inn], seed=seed)
                for p in hit:
                    if e4.chan(p) == ch:
                        hit[p][f(W[p]).argmax()] += 1
        lines += [f"\n### 슛 클립별 교차검증 예측: {name} (뺀 클립: {', '.join(sorted(x.split('_')[0] for x in ex_set)) or '없음'})\n",
                  "| 클립 | 새 슛 | longkick / pass / shoot (5시드) |", "|---|---|---|"]
        lines += [f"| {p.stem} | {'✅' if p.stem in NEW else ''} | {' / '.join(map(str, v))} |" for p, v in hit.items()]
    return lines


def main():
    have = {p.stem for p in e1.RAW.glob("shoot/*.npz")}
    assert NEW <= have, f"새 슛 키포인트 없음: {NEW - have}"
    text = ["# 실험 5 결과 (자동 생성): 새 슛 3개 추가 후 실험 4 재실행\n"]
    summary = ["| 학습에서 뺀 클립 | 특징값 | 테스트 (시드 42) | 테스트 평균 (시드 0~9) | 채널 교차검증 | 교차검증 롱킥 / 패스 / 슛 |", "|---|---|---|---|---|---|"]
    for ex_set in (e4.EXCLUDE, set()):
        text += e4.one(ex_set, summary) + per_clip(ex_set) + [""]
    out = ROOT / "report/exp5_new_shoots"
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.md").write_text("\n".join(text[:1] + ["## 요약\n"] + summary + [""] + text[1:]) + "\n", encoding="utf-8")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
