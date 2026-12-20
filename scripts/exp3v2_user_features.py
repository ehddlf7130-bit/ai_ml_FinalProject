# 실험 3 (2026-12-20): 실험 2의 킥 특징값 10개에 사용자 정의(보고서 3쪽 라벨 정의)에서 나온 특징값 8개를 더해 18개를 넣는다.
#   롱킥: 상체가 옆이나 약간 뒤로 눕는다, 공 아래를 쓸듯 차서 띄운다 / 슛: 무게 중심이 앞, 달려온 힘을 싣는다, 발목을 펴서 공 가운데를 찬다
#   특징값 정의는 exp3_kick_features.FEATURES와 같고, 차는 다리를 exp2v2처럼 자동으로 고른다 (좌표는 뒤집지 않음).
# 바꾸는 것은 입력뿐: 나머지(실험 1 좌표, 테스트 9개, 분할, 조각 간격 15, 표준화, ActionMLP, 학습, 채널 교차검증)는 실험 2와 같다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp3v2_user_features.py
# 결과: report/v2_exp3_user_features/result.md
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1
import exp0v2b_test9 as x0
import exp1v2_preprocess as x1
import exp2_features as e2
import exp2v2_features as x2
import exp3_kick_features as e3
from exp2_features import NAMES, UP, angle, flat
from p1_4_extra_post_processing import extra_post_process

OUT = ROOT / "report" / "v2_exp3_user_features"
e2.STRIDE = 15
FEATS = [(n, d) for n, d in e2.FEATURES] + [(n, d) for n, d, _ in e3.FEATURES]
e2.FEATURES = FEATS                  # e2.train()이 입력 크기를 len(FEATURES)로 정한다 → 30 × 18


def user_features(m, k, leg):
    """(T,33,3) → (T,8). exp3_kick_features.features와 같은 8개인데, 차는 다리를 leg로 받는다.
    앞 = 차는 발목이 휘두르는 방향(바닥 평면), 옆 = 그와 수직이고 디딤발 쪽."""
    m = savgol_filter(m, 5, 2, axis=0)
    hk, kk, ak, _, tk = x2.LEGS[leg]
    hs, _, as_, hes, ts = x2.LEGS["L" if leg == "R" else "R"]
    d = flat(m[min(k + 1, len(m) - 1), ak] - m[max(k - 4, 0), ak])
    d /= np.linalg.norm(d)
    s = np.cross(UP, d)
    if ((m[:, hs] - m[:, hk]) @ s).mean() < 0:                       # 디딤발 쪽을 +로
        s = -s
    hip, sho = (m[:, 23] + m[:, 24]) / 2, (m[:, 11] + m[:, 12]) / 2
    com, trunk = (hip + sho) / 2, sho - hip
    tl = np.linalg.norm(trunk, axis=1)
    ground = m[:, [as_, hes, ts], 1].min(1)                          # 디딤발의 가장 낮은 점을 땅으로
    ahead = (com - m[:, as_]) @ d
    va = np.gradient(m[:, ak], 1 / e2.FPS, axis=0)
    f = np.stack([
        np.degrees(np.arcsin(np.clip(trunk @ d / tl, -1, 1))),      # 상체 앞뒤 기울기
        np.degrees(np.arcsin(np.clip(trunk @ s / tl, -1, 1))),      # 상체 옆 기울기
        ahead,                                                       # 몸 중심이 디딤발보다 앞선 거리
        np.gradient(ahead, 1 / e2.FPS),                              # 몸 중심이 앞으로 나가는 속도
        m[:, tk, 1] - ground,                                        # 차는 발끝 높이
        va[:, 1],                                                    # 차는 발목이 위로 올라가는 속도
        va @ d,                                                      # 차는 발목이 앞으로 나가는 속도
        angle(m[:, kk], m[:, ak], m[:, tk]),                         # 발목 각도
    ], 1)
    assert f.shape[1] == len(e3.FEATURES) and np.isfinite(f).all()
    return f


def self_check():
    m = np.random.default_rng(0).normal(size=(45, 33, 3))
    assert np.allclose(user_features(m, 22, "R"), e3.features(m, 22))            # 오른발이면 예전 함수와 같다
    assert np.allclose(user_features(m, 22, "L"), user_features(e1.mirror(m), 22, "R"))   # 왼발 = 거울상의 오른발


def main():
    self_check()
    raw = x0.load_all()
    ks = {}
    crop = e1.crop_kick
    e1.crop_kick = lambda m, k: (lambda r: ks.__setitem__("k", r[1]) or r)(crop(m, k))   # 자른 뒤 차는 순간 위치를 기록
    data, K = {}, {}
    for p, m in raw.items():
        mm = x1.preprocess(p.stem, extra_post_process(m)[0])        # 실험 1·2와 같은 좌표
        K[p] = ks["k"]
        leg = x2.kick_leg(mm, K[p])
        data[p] = np.concatenate([x2.features(mm, leg), user_features(mm, K[p], leg)], 1)
    e1.crop_kick = crop

    test = [p for p in data if e1.TEST in p.parents]
    trval = [p for p in data if p not in test]
    rng, val = np.random.default_rng(e1.p2.SEED), set()
    for c in NAMES:                                                 # 실험 1·2와 같은 분할
        val |= set(e1.p2.split_video_paths(sorted(p for p in trval if p.parent.name == c), rng)[1])
    tr = [p for p in trval if p not in val]
    W = {p: e2.windows(f) for p, f in data.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
    predict = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    rows = [("test" if p in test else "val" if p in val else "train", p.stem, p.parent.name, NAMES[pr.argmax()], pr)
            for p in test + sorted(val) + tr for pr in [predict(W[p])]]
    seed_hits = []                                                  # 실험 2와 같은 시드 확인 (0~9)
    for seed in range(10):
        pr = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val], seed=seed)
        seed_hits.append(sum(NAMES[pr(W[p]).argmax()] == p.parent.name for p in test))

    acc, conf = [], np.zeros((3, 3), int)
    for seed in e1.CV_SEEDS:                                        # 채널 교차검증: 실험 0~2와 같은 방법
        hit = 0
        for ch in sorted({p.stem.split("_")[0] for p in trval}):
            inn = [p for p in trval if p.stem.split("_")[0] != ch]
            pred = e2.train([W[p] for p in inn], [lab(p) for p in inn], seed=seed)
            for p in trval:
                if p.stem.split("_")[0] == ch:
                    y, q = NAMES.index(p.parent.name), pred(W[p]).argmax()
                    conf[y, q] += 1; hit += y == q
        acc.append(hit / len(trval))

    count = Counter(p.parent.name for p in trval)
    score = {s: f"{sum(r[2] == r[3] for r in rows if r[0] == s)}/{sum(r[0] == s for r in rows)}" for s in ("test", "val", "train")}
    md = ["# 실험 3 결과 (자동 생성)", "",
          f"- 학습·검증 {len(trval)}개 ({', '.join(f'{c} {count[c]}' for c in NAMES)}), 테스트 9개. 찍기 기준 {max(count.values()) / len(trval):.0%}",
          f"- 입력: 조각 하나 = 30프레임 × 특징값 {len(FEATS)}개 = {30 * len(FEATS)}개 (실험 2는 300개)", "",
          "| 조건 | 테스트 | 검증 | 학습 | 채널 교차검증 (5시드) |", "|---|---|---|---|---|",
          f"| 킥 특징값 10 + 사용자 정의 8 | {score['test']} | {score['val']} | {score['train']} | {np.mean(acc):.0%} ({', '.join(f'{a:.0%}' for a in acc)}) |",
          "", f"- 테스트 정답 수, 시드 0~9로 다시 학습: {', '.join(map(str, seed_hits))} (평균 {np.mean(seed_hits):.1f}/9)",
          "", "## 테스트 클립 (확률 순서 롱킥 / 패스 / 슛)", "", "| 클립 | 정답 | 예측 |", "|---|---|---|"]
    by = {r[1]: r for r in rows if r[0] == "test"}
    for c in NAMES:
        for s in x0.TEST9[c]:
            r = by[s]
            md.append(f"| {s} | {c} | {r[3]} {'✅' if r[3] == c else '❌'} ({' / '.join(f'{x:.2f}' for x in r[4])}) |")
    md += ["", "## 채널 교차검증 혼동표 (행 = 정답, 5시드 합계)", "", "| 정답 \\ 예측 | longkick | pass | shoot |", "|---|---|---|---|"]
    md += [f"| {c} ({conf[i].sum()}) | " + " | ".join(map(str, conf[i])) + " |" for i, c in enumerate(NAMES)]
    md += ["", "## 차는 순간의 사용자 정의 특징값 (클래스 평균 ± 표준편차, 테스트 제외)", "",
           "| 특징값 | 뜻 | 사용자 설명 | 롱킥 | 패스 | 슛 |", "|---|---|---|---|---|---|"]
    for i, (n, d, why) in enumerate(e3.FEATURES):
        cell = []
        for c in NAMES:
            v = np.array([data[p][K[p], 10 + i] for p in trval if p.parent.name == c])
            cell.append(f"{v.mean():.2f} ± {v.std():.2f}" if abs(v.mean()) < 10 else f"{v.mean():.0f} ± {v.std():.0f}")
        md.append(f"| {n} | {d} | {why} | " + " | ".join(cell) + " |")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "result.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
