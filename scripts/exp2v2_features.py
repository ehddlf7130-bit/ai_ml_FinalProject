# 실험 2 (2026-12-20): 실험 1 좌표(후처리 + 전처리)에서 좌표 99개 대신 킥 특징값 10개를 넣는다.
# 근거 (사용자): 실험 0·1 모델이 대부분을 롱킥으로 본다 → 좌표가 아닌 다른 값을 넣어야 한다.
# 차는 발 뒤집기는 하지 않는다 (사용자 지시). 대신 차는 순간 발목이 더 빠른 다리를 '차는 다리'로 골라 특징값을 계산한다.
# 바꾸는 것은 입력뿐: 테스트 9개, p2와 같은 분할(시드 42), 조각 30프레임·간격 15, ActionMLP(입력 크기만 300), 학습, 채널 교차검증은 실험 1과 같다.
# 특징값은 단위(도, m/s, m)가 달라서 학습 조각의 평균·표준편차로 표준화한다 (exp2_features.train).
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp2v2_features.py
# 결과: report/v2_exp2_features/result.md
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
from exp2_features import FEATURES, NAMES, UP, angle, flat
from p1_4_extra_post_processing import extra_post_process

OUT = ROOT / "report" / "v2_exp2_features"
e2.STRIDE = 15                       # 실험 1과 같은 조각 간격 (45프레임 → 조각 2개)
LEGS = {"R": (24, 26, 28, 30, 32), "L": (23, 25, 27, 29, 31)}   # 엉덩이, 무릎, 발목, 뒤꿈치, 발끝


def kick_leg(m, k):
    """차는 순간 ±5프레임에서 발목이 더 빠른 쪽."""
    w = m[max(0, k - 5):k + 6]
    speed = {s: np.linalg.norm(np.diff(w[:, LEGS[s][2]], axis=0), axis=1).max() for s in LEGS}
    return max(speed, key=speed.get)


def features(m, leg):
    """(T,33,3) → (T,10). exp2_features.features와 같은 10개인데, 차는 다리를 leg로 받는다 (좌표는 뒤집지 않음)."""
    m = savgol_filter(m, 5, 2, axis=0)
    hk, kk, ak, he, tk = LEGS[leg]
    hs, ks, as_, _, _ = LEGS["L" if leg == "R" else "R"]
    sk, ss = (12, 11) if leg == "R" else (11, 12)                   # 차는 쪽 어깨, 디딤발 쪽 어깨
    hip, sho = (m[:, 23] + m[:, 24]) / 2, (m[:, 11] + m[:, 12]) / 2
    hip_line = flat(m[:, 23] - m[:, 24])                            # 오른쪽 → 왼쪽 엉덩이 (차는 발과 무관)
    fwd = np.cross(UP, hip_line)
    fwd /= np.linalg.norm(fwd, axis=1, keepdims=True)               # 몸 앞 방향
    trunk = sho - hip
    lean = np.degrees(np.arcsin(np.clip((trunk * fwd).sum(1) / np.linalg.norm(trunk, axis=1), -1, 1)))
    foot = flat(m[:, tk] - m[:, he])
    turn = np.degrees(np.arccos(np.clip((foot * fwd).sum(1) / np.linalg.norm(foot, axis=1), -1, 1)))
    yaw = np.unwrap(np.arctan2(hip_line[:, 2], hip_line[:, 0]))
    f = np.stack([
        angle(m[:, hk], m[:, kk], m[:, ak]),                        # 차는 다리 무릎
        angle(m[:, hs], m[:, ks], m[:, as_]),                       # 디딤발 무릎
        angle(m[:, sk], m[:, hk], m[:, kk]),                        # 차는 다리 엉덩이 각
        lean,
        np.linalg.norm(np.gradient(m[:, ak], 1 / e2.FPS, axis=0), axis=1),
        m[:, ak, 1] - m[:, as_, 1],
        turn,
        angle(m[:, kk], m[:, ak], m[:, tk]),
        np.linalg.norm(m[:, 15] - m[:, 16], axis=1) / np.linalg.norm(m[:, 11] - m[:, 12], axis=1),
        np.abs(np.degrees(np.gradient(yaw, 1 / e2.FPS))),
    ], 1)
    assert f.shape[1] == len(FEATURES) and np.isfinite(f).all()
    return f


def self_check():
    # 오른 다리 결과는 예전 함수(오른발 전제)와 같아야 한다
    m = np.random.default_rng(0).normal(size=(45, 33, 3))
    assert np.allclose(features(m, "R"), e2.features(m))
    # 왼발로 차는 동작을 거울에 비추면 오른발 킥이 된다: 거울상의 오른 다리 값 = 원래의 왼 다리 값 (발 방향·상체 기울기는 대칭이라 같다)
    assert np.allclose(features(m, "L"), features(e1.mirror(m), "R"))


def main():
    self_check()
    raw = x0.load_all()
    ks = {}
    crop = e1.crop_kick
    e1.crop_kick = lambda m, k: (lambda r: ks.__setitem__("k", r[1]) or r)(crop(m, k))   # 자른 뒤 차는 순간 위치를 기록
    data, legs = {}, {}
    for p, m in raw.items():
        mm = x1.preprocess(p.stem, extra_post_process(m)[0])        # 실험 1과 같은 좌표
        legs[p.stem] = kick_leg(mm, ks["k"])
        data[p] = features(mm, legs[p.stem])
    e1.crop_kick = crop
    known = {s: e1.KICK[s][1] for s in legs if s in e1.KICK}      # 영상을 보고 적어 둔 차는 발과 비교
    wrong = [s for s in known if known[s] != legs[s]]

    test = [p for p in data if e1.TEST in p.parents]
    trval = [p for p in data if p not in test]
    rng, val = np.random.default_rng(e1.p2.SEED), set()
    for c in NAMES:                                                 # p2와 같은 시드·순서로 검증 클립을 고른다 (실험 1과 같은 분할)
        val |= set(e1.p2.split_video_paths(sorted(p for p in trval if p.parent.name == c), rng)[1])
    tr = [p for p in trval if p not in val]
    W = {p: e2.windows(f) for p, f in data.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
    predict = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    rows = [("test" if p in test else "val" if p in val else "train", p.stem, p.parent.name, NAMES[pr.argmax()], pr)
            for p in test + sorted(val) + tr for pr in [predict(W[p])]]
    # 테스트 확률이 세 클래스 모두 0.3 안팎이라, 시드만 바꿔(0~9) 같은 학습을 반복해 테스트 정답 수가 얼마나 흔들리는지 본다
    seed_hits = []
    for seed in range(10):
        pr = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val], seed=seed)
        seed_hits.append(sum(NAMES[pr(W[p]).argmax()] == p.parent.name for p in test))

    acc, conf = [], np.zeros((3, 3), int)
    for seed in e1.CV_SEEDS:                                        # 채널 교차검증: 실험 0·1과 같은 방법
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
    md = ["# 실험 2 결과 (자동 생성)", "",
          f"- 학습·검증 {len(trval)}개 ({', '.join(f'{c} {count[c]}' for c in NAMES)}), 테스트 9개. 찍기 기준 {max(count.values()) / len(trval):.0%}",
          f"- 입력: 조각 하나 = 30프레임 × 특징값 {len(FEATURES)}개 = {30 * len(FEATURES)}개 (실험 1은 2,970개)",
          f"- 차는 다리 자동 선택: 왼발 {sum(v == 'L' for v in legs.values())}개 / 오른발 {sum(v == 'R' for v in legs.values())}개. "
          f"영상을 보고 적어 둔 {len(known)}개 중 {len(known) - len(wrong)}개 일치" + (f" (다름: {', '.join(wrong)})" if wrong else ""), "",
          "| 조건 | 테스트 | 검증 | 학습 | 채널 교차검증 (5시드) |", "|---|---|---|---|---|",
          f"| 킥 특징값 | {score['test']} | {score['val']} | {score['train']} | {np.mean(acc):.0%} ({', '.join(f'{a:.0%}' for a in acc)}) |",
          f"- 테스트 정답 수, 시드 0~9로 다시 학습: {', '.join(map(str, seed_hits))} (평균 {np.mean(seed_hits):.1f}/9)",
          "", "## 테스트 클립 (확률 순서 롱킥 / 패스 / 슛)", "", "| 클립 | 정답 | 예측 |", "|---|---|---|"]
    by = {r[1]: r for r in rows if r[0] == "test"}
    for c in NAMES:
        for s in x0.TEST9[c]:
            r = by[s]
            md.append(f"| {s} | {c} | {r[3]} {'✅' if r[3] == c else '❌'} ({' / '.join(f'{x:.2f}' for x in r[4])}) |")
    md += ["", "## 채널 교차검증 혼동표 (행 = 정답, 5시드 합계)", "", "| 정답 \\ 예측 | longkick | pass | shoot |", "|---|---|---|---|"]
    md += [f"| {c} ({conf[i].sum()}) | " + " | ".join(map(str, conf[i])) + " |" for i, c in enumerate(NAMES)]
    md += ["", "## 차는 순간의 특징값 (클래스 평균 ± 표준편차, 테스트 제외)", "", "| 특징값 | 뜻 | 롱킥 | 패스 | 슛 |", "|---|---|---|---|---|"]
    for i, (n, d) in enumerate(FEATURES):
        cell = []
        for c in NAMES:
            v = np.array([data[p][min(e1.KICK_AT, len(data[p]) - 1), i] for p in trval if p.parent.name == c])
            cell.append(f"{v.mean():.2f} ± {v.std():.2f}" if abs(v.mean()) < 10 else f"{v.mean():.0f} ± {v.std():.0f}")
        md.append(f"| {n} | {d} | " + " | ".join(cell) + " |")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "result.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
