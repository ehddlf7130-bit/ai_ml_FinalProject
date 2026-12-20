# 최종 분석 (2026-12-20): 보고서 '최종 모델 · 분석과 시각화'에 들어가는 숫자와 그림을 만든다. 새 실험이 아니다.
#   1) 베이스라인 MLP(수업 코드 그대로, 원본 좌표 99개)를 최종 모델과 같은 테스트 9개(실험 3-b)로 다시 평가
#   2) 최종 모델(실험 3-b: 특징값 18개 + MLP, 시드 42)의 테스트 예측과 테스트 혼동표
#   3) 채널 교차검증(5시드)을 클립 단위로 기록 → 차는 발·촬영 각도·fps별 정확도
#   4) 틀린 테스트 클립: 정의 특징값이 정답 클래스와 예측 클래스 중 어디에 더 가까운가
#   5) 테스트 9개의 차는 순간 화면에 예측·확신도를 표시한 그림 (보고서 시각화)
# 학습·특징값·분할은 exp3v2b_test_swap.py와 같고, 이전 파일은 고치지 않는다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\final_analysis.py
# 결과: report/final_analysis/result.md, numbers.json, report/final_report/assets/test_grid.png
import json
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp3v2b_test_swap  # noqa: F401  테스트 슛 2개 바꾸기 (실험 3-b와 같은 테스트 9개)
import exp0v2b_test9 as x0
import exp1_preprocess as e1
import exp1v2_preprocess as x1
import exp2_features as e2
import exp2v2_features as x2
import exp3v2_user_features as x3
from exp2_features import NAMES
from p1_4_extra_post_processing import extra_post_process

OUT = ROOT / "report" / "final_analysis"
GRID = ROOT / "report" / "final_report" / "assets" / "test_grid.png"
e1.OUT = ROOT / "data" / "final_baseline"          # 베이스라인 실행 파일이 실험 0 폴더(data/exp0v2b)를 덮어쓰지 않게
KO = {"longkick": "롱킥", "pass": "패스", "shoot": "슛"}
ch = lambda p: p.stem.split("_")[0]


def view_angle(post, stem, leg):
    """차는 순간 앞뒤 0.5초의 평균 엉덩이 선이 카메라 좌우(x)축과 이루는 각 (도). 0 = 정면·뒤에서 찍음, 90 = 옆에서 찍음."""
    npz = next(p for d in (e1.RAW, e1.TEST) for p in d.glob(f"*/{stem}.npz"))
    frames = np.load(npz, allow_pickle=True)["data"][::33, 0].astype(float)
    fps = x1.CLIP_FPS[stem]
    k = int(np.abs(frames / fps - x1.KICK[stem]).argmin())
    h = round(fps / 2)
    x, _, z = (post[max(0, k - h):k + h + 1, 23] - post[max(0, k - h):k + h + 1, 24]).mean(0)
    return float(np.degrees(np.arctan2(abs(z), abs(x)))), fps


def main():
    raw = x0.load_all()

    # 1) 베이스라인: 실험 0의 '원본' 조건과 같은 코드(수업 p2 → p3, 좌표 99개 × 30프레임)를 새 테스트 9개로
    base_rows, base_acc, base_conf = x0.run("raw", raw)

    # 2) 최종 모델 특징값 (x3.main 앞부분과 같음) + 클립 정보
    ks, crop = {}, e1.crop_kick
    e1.crop_kick = lambda m, k: (lambda r: ks.__setitem__("k", r[1]) or r)(crop(m, k))
    data, K, info = {}, {}, {}
    for p, m in raw.items():
        post = extra_post_process(m)[0]
        mm = x1.preprocess(p.stem, post)
        K[p] = ks["k"]
        leg = x2.kick_leg(mm, K[p])
        data[p] = np.concatenate([x2.features(mm, leg), x3.user_features(mm, K[p], leg)], 1)
        view, fps = view_angle(post, p.stem, leg)
        info[p] = {"leg": leg, "view": view, "fps": round(fps)}
    e1.crop_kick = crop

    test = [p for p in data if e1.TEST in p.parents]
    trval = [p for p in data if p not in test]
    rng, val = np.random.default_rng(e1.p2.SEED), set()
    for c in NAMES:
        val |= set(e1.p2.split_video_paths(sorted(p for p in trval if p.parent.name == c), rng)[1])
    tr = [p for p in trval if p not in val]
    W = {p: e2.windows(f) for p, f in data.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
    predict = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    prob = {p: predict(W[p]) for p in test}
    assert sum(NAMES[prob[p].argmax()] == p.parent.name for p in test) == 6, "실험 3-b(6/9)와 달라짐"
    tconf = np.zeros((3, 3), int)
    for p in test:
        tconf[NAMES.index(p.parent.name), prob[p].argmax()] += 1

    # 3) 채널 교차검증을 클립 단위로 (실험 3-b와 같은 방법·시드)
    hits, conf, acc = defaultdict(int), np.zeros((3, 3), int), []
    for seed in e1.CV_SEEDS:
        hit = 0
        for c in sorted({ch(p) for p in trval}):
            inn = [p for p in trval if ch(p) != c]
            pred = e2.train([W[p] for p in inn], [lab(p) for p in inn], seed=seed)
            for p in trval:
                if ch(p) == c:
                    y, q = NAMES.index(p.parent.name), pred(W[p]).argmax()
                    conf[y, q] += 1; hits[p] += y == q; hit += y == q
        acc.append(hit / len(trval))
    n = len(e1.CV_SEEDS)
    groups = {
        "차는 발: 오른발": [p for p in trval if info[p]["leg"] == "R"],
        "차는 발: 왼발": [p for p in trval if info[p]["leg"] == "L"],
        "촬영 각도: 옆 (엉덩이 선 45° 이상)": [p for p in trval if info[p]["view"] >= 45],
        "촬영 각도: 정면·뒤 (45° 미만)": [p for p in trval if info[p]["view"] < 45],
        "fps: 30": [p for p in trval if info[p]["fps"] == 30],
        "fps: 25·60": [p for p in trval if info[p]["fps"] != 30],
    }
    grp = {g: (sum(hits[p] for p in ps) / (n * len(ps)), len(ps), dict(sorted({c: sum(q.parent.name == c for q in ps) for c in NAMES}.items())))
           for g, ps in groups.items()}

    # 4) 틀린 테스트 클립: 차는 순간 특징값 18개가 정답·예측 클래스 평균 중 어디에 가까운가 (학습·검증 표준편차 단위, 0.5 이상 차이)
    at = {p: data[p][K[p]] for p in data}
    mean = {c: np.mean([at[p] for p in trval if p.parent.name == c], 0) for c in NAMES}
    sd = np.std([at[p] for p in trval], 0) + 1e-6
    wrong = {}
    for p in test:
        t, q = p.parent.name, NAMES[prob[p].argmax()]
        if t != q:
            wrong[p.stem] = [(x3.FEATS[i][0], float(at[p][i]), float(mean[t][i]), float(mean[q][i]))
                             for i in range(len(x3.FEATS)) if abs(at[p][i] - mean[q][i]) / sd[i] + 0.5 < abs(at[p][i] - mean[t][i]) / sd[i]]

    # 5) 시각화: 테스트 9개의 차는 순간 프레임 + 예측·확신도
    font = lambda s: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", s)
    cw, chh, bar = 520, 300, 64
    grid = Image.new("RGB", (cw * 3, (chh + bar) * 3), "white")
    order = [p for c in NAMES for s in x0.TEST9[c] for p in test if p.stem == s]
    for i, p in enumerate(order):
        cap = cv2.VideoCapture(str(e1.CLIPS / p.parent.name / f"{p.stem}.mp4"))
        cap.set(cv2.CAP_PROP_POS_MSEC, x1.KICK[p.stem] * 1000)
        ok, fr = cap.read()
        assert ok, p
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        im.thumbnail((cw, chh))
        cell = Image.new("RGB", (cw, chh + bar), "black")
        cell.paste(im, ((cw - im.width) // 2, (chh - im.height) // 2))
        t, q = p.parent.name, NAMES[prob[p].argmax()]
        good = t == q
        d = ImageDraw.Draw(cell)
        d.rectangle([0, chh, cw, chh + bar], fill=(31, 95, 69) if good else (160, 40, 40))
        d.text((12, chh + 6), f"{'O' if good else 'X'} 예측 {KO[q]} {prob[p].max():.0%}", font=font(26), fill="white")
        d.text((12, chh + 38), f"정답 {KO[t]} · {ch(p)} · 롱킥/패스/슛 {' / '.join(f'{x:.2f}' for x in prob[p])}", font=font(15), fill="white")
        d.rectangle([0, 0, cw - 1, chh + bar - 1], outline="white", width=3)
        grid.paste(cell, ((i % 3) * cw, (i // 3) * (chh + bar)))
    GRID.parent.mkdir(parents=True, exist_ok=True)
    grid.save(GRID)

    # 결과 기록
    score = lambda rows, s: f"{sum(r[2] == r[3] for r in rows if r[0] == s)}/{sum(r[0] == s for r in rows)}"
    base_test = {r[1]: r for r in base_rows if r[0] == "test"}
    num = {
        "baseline": {"test": score(base_rows, "test"), "cv": float(np.mean(base_acc)), "cv_seeds": [float(a) for a in base_acc],
                     "conf": base_conf.tolist(), "test_pred": {s: base_test[s][3] for s in base_test}},
        "final": {"test": f"{sum(NAMES[prob[p].argmax()] == p.parent.name for p in test)}/9", "cv": float(np.mean(acc)),
                  "cv_seeds": [float(a) for a in acc], "conf": conf.tolist(), "test_conf": tconf.tolist(),
                  "test_prob": {p.stem: prob[p].round(3).tolist() for p in test}},
        "groups": {g: {"acc": a, "n": k, "by_class": bc} for g, (a, k, bc) in grp.items()},
        "wrong": wrong,
        "clip_cv": {p.stem: {"hits": hits[p], **info[p], "class": p.parent.name} for p in trval},
        "test_info": {p.stem: info[p] for p in test},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "numbers.json").write_text(json.dumps(num, ensure_ascii=False, indent=1, default=lambda o: o.item()), encoding="utf-8")
    md = ["# 최종 분석 (자동 생성)", "",
          "| 모델 | 입력 | 테스트 (실험 3-b의 9개) | 채널 교차검증 (5시드) |", "|---|---|---|---|",
          f"| 베이스라인 MLP (수업 코드 그대로) | 원본 좌표 99개 × 30프레임 | {num['baseline']['test']} | {np.mean(base_acc):.0%} ({', '.join(f'{a:.0%}' for a in base_acc)}) |",
          f"| 최종 모델 (실험 3-b) | 특징값 18개 × 30프레임 | {num['final']['test']} | {np.mean(acc):.0%} ({', '.join(f'{a:.0%}' for a in acc)}) |",
          "", "## 혼동표 (행 = 정답, 열 = 롱킥 / 패스 / 슛)", "",
          f"- 베이스라인 교차검증: {base_conf.tolist()}", f"- 최종 교차검증: {conf.tolist()}", f"- 최종 테스트: {tconf.tolist()}",
          "", "## 베이스라인 테스트 예측", ""] + [f"- {s}: 정답 {r[2]}, 예측 {r[3]} ({' / '.join(f'{x:.2f}' for x in r[4])})" for s, r in base_test.items()] + [
          "", "## 조건별 교차검증 정확도 (최종 모델, 5시드)", "", "| 조건 | 정확도 | 클립 수 | 클래스별 클립 수 |", "|---|---|---|---|"]
    md += [f"| {g} | {a:.0%} | {k} | {bc} |" for g, (a, k, bc) in grp.items()]
    md += ["", "## 틀린 테스트 클립: 예측 클래스 쪽에 더 가까운 특징값 (18개 중) (값 / 정답 평균 / 예측 평균)", ""]
    for s, fs in wrong.items():
        md.append(f"- {s}: " + ("; ".join(f"{f} {v:.2f} / {a:.2f} / {b:.2f}" for f, v, a, b in fs) or "없음"))
    md += ["", "## 클립별 교차검증 (5시드 중 맞힌 수, 차는 발, 촬영 각도, fps)", ""]
    md += [f"- {p.parent.name} {p.stem}: {hits[p]}/5, {info[p]['leg']}, {info[p]['view']:.0f}°, {info[p]['fps']}fps" for p in sorted(trval, key=lambda p: (p.parent.name, hits[p]))]
    (OUT / "result.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
