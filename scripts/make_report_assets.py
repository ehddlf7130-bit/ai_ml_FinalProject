# 보고서(PPT)에 넣을 숫자와 그림을 만든다. 새 실험이 아니라, 최종 조합(실험 5)과 기준 MLP를 같은 조건에서 다시 재는 분석이다.
#   .venv\Scripts\python.exe scripts\make_report_assets.py   → report/final_report/assets/
import json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1, exp2_features as e2, exp3_kick_features as e3, exp4_exclude_train as e4, exp6_cnn as e6
from exp2_features import NAMES, windows, train

OUT = ROOT / "report/final_report/assets"
FONT = "C:/Windows/Fonts/malgunbd.ttf"
COLORS = {"longkick": (230, 126, 34), "pass": (73, 160, 154), "shoot": (0, 108, 184)}
KO = {"longkick": "롱킥", "pass": "패스", "shoot": "슛"}


def frame_at(p, t):
    cap = cv2.VideoCapture(str(e1.CLIPS / p.parent.name / f"{p.stem}.mp4"))
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = cap.read()
    assert ok, p
    return Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))


def fit(img, w, h):
    img = img.copy(); img.thumbnail((w, h))
    bg = Image.new("RGB", (w, h), (20, 20, 20)); bg.paste(img, ((w - img.width) // 2, (h - img.height) // 2))
    return bg


def panel(p, top, prob=None, W=640, H=400):
    """차는 순간 프레임 + 위 라벨. prob가 있으면 아래에 클래스별 확신도 막대."""
    img = fit(frame_at(p, e1.KICK[p.stem][0]), W, H)
    extra = 0 if prob is None else 150
    c = Image.new("RGB", (W, H + 60 + extra), "white"); c.paste(img, (0, 60))
    d, f, s = ImageDraw.Draw(c), ImageFont.truetype(FONT, 28), ImageFont.truetype(FONT, 22)
    d.text((10, 12), top, font=f, fill=(40, 40, 40))
    if prob is not None:
        y0 = H + 75
        for i, n in enumerate(NAMES):
            y = y0 + i * 42
            d.text((10, y), KO[n], font=s, fill=(60, 60, 60))
            d.rectangle([90, y + 4, 90 + int(440 * prob[i]), y + 30], fill=COLORS[n])
            d.text((540, y), f"{prob[i]:.2f}", font=s, fill=(60, 60, 60))
    return c


def row(panels, gap=20):
    W = sum(p.width for p in panels) + gap * (len(panels) - 1)
    c = Image.new("RGB", (W, max(p.height for p in panels)), "white")
    x = 0
    for p in panels:
        c.paste(p, (x, 0)); x += p.width + gap
    return c


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = sorted(e1.RAW.glob("*/*.npz")) + sorted(e1.TEST.glob("*/*.npz"))
    byname = {p.stem: p for p in paths}

    # 1) 클래스 예시: 차는 순간 (학습 클립)
    ex = [("op1gk_122.85_126.2", "longkick"), ("understandsoccer_248.4_253.0", "pass"), ("goale_217.6_222.6", "shoot")]
    row([panel(byname[s], f"{KO[c]} ({c}) · {s.split('_')[0]}") for s, c in ex]).save(OUT / "class_examples.png")

    # 2) 최종 조합(실험 5: 실험 2 특징값 + MLP, channelfcr·mattbrooks 학습 제외): 클립별 교차검증 + 테스트 확신도
    test, keep, excl, data_m, K = [], [], [], {}, {}
    for p in paths:
        m = e1.preprocess(p, e2.STEPS)
        if m is None:
            continue
        data_m[p], K[p] = m, e3.kick_frame(p)
        (test if e1.TEST in p.parents else excl if p.stem in e4.EXCLUDE else keep).append(p)
    feats, fn = e4.FEATURE_SETS["실험 2 특징값 (일반 10개)"]
    rows, acc, conf, exd, seeds = e4.run(feats, fn, data_m, K, test, keep, excl)
    W = {p: windows(fn(m, K[p])) for p, m in data_m.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
    per = {p: [0, 0, 0] for p in keep}
    for seed in e1.CV_SEEDS:
        for ch in sorted({e4.chan(p) for p in keep}):
            inn = [p for p in keep if e4.chan(p) != ch]
            f = train([W[p] for p in inn], [lab(p) for p in inn], seed=seed)
            for p in keep:
                if e4.chan(p) == ch:
                    per[p][f(W[p]).argmax()] += 1
    test_prob = {p.stem: pr for t, p, pr in rows if t == "test"}
    right = lambda p: NAMES[test_prob[p.stem].argmax()] == p.parent.name
    row([panel(p, f"정답 {KO[p.parent.name]} → 예측 {KO[NAMES[test_prob[p.stem].argmax()]]} {'O' if right(p) else 'X'}", test_prob[p.stem])
         for p in sorted(test, key=lambda p: NAMES.index(p.parent.name))]).save(OUT / "test_predictions.png")

    # 3) 기준 MLP(수업 코드, 좌표 99개, 전처리 없음)를 최종 조합과 같은 클립·같은 평가로
    raw = {p: e6.seqs(e1.preprocess(p, ()), e1.p2.STRIDE) for p in keep + test}
    _, b_seeds, b_acc, b_conf, _ = e6.run(e6.MODELS["MLP (수업 코드)"], raw, test, keep)

    out = {
        "final": {"cv": float(np.mean(acc)), "cv_min": float(min(acc)), "cv_max": float(max(acc)), "conf": conf.tolist(),
                  "test_seeds": [int(s) for s in seeds], "test_prob": {k: v.round(2).tolist() for k, v in test_prob.items()},
                  "per_clip": {p.stem: [p.parent.name] + v for p, v in per.items()},
                  "excluded": {p.stem: v.tolist() for p, v in exd.items()}},
        "baseline_same_clips": {"cv": float(np.mean(b_acc)), "conf": b_conf.tolist(), "test_seeds": [int(s) for s in b_seeds]},
        "cv_clips": len(keep), "majority": max(sum(p.parent.name == c for p in keep) for c in NAMES),
    }
    assert sum(map(sum, out["final"]["conf"])) == len(keep) * len(e1.CV_SEEDS)
    (OUT / "numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "final"} | {"final_cv": out["final"]["cv"], "final_conf": out["final"]["conf"],
                      "final_test_seeds": out["final"]["test_seeds"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
