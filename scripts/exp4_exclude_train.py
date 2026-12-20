# 실험 4: 사용자 정의와 다른 슛 클립을 "학습에서만" 뺀다. 클립은 지우지 않고, 뺀 클립도 예측해서 모델이 무엇으로 보는지 기록한다.
# 전처리·모델·학습·평가는 실험 2, 3과 같다. 특징값은 실험 2(일반 10개)와 실험 3(사용자 설명 8개)을 둘 다 돌려 비교한다.
#   .venv\Scripts\python.exe scripts\exp4_exclude_train.py
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1, exp2_features as e2, exp3_kick_features as e3
from exp2_features import NAMES, windows, train
from exp1_preprocess import p2

# 차는 순간 상체가 뒤로 누움 (화면 -13°, -10°): 사용자 정의의 슛(무게 중심 앞)과 반대. 근거는 EXPERIMENTS.md "데이터 문제 기록"
EXCLUDE = {"channelfcr_0052_0057", "mattbrooks_000.6_004.3"}
FEATURE_SETS = {
    "실험 2 특징값 (일반 10개)": (e2.FEATURES, lambda m, k: e2.features(m)),
    "실험 3 특징값 (사용자 설명 8개)": (e3.FEATURES, e3.features),
}
chan = lambda p: p.stem.split("_")[0]
TEST_SEEDS = range(10)


def run(feats, fn, data_m, K, test, keep, excl):
    e2.FEATURES = feats                                              # train()이 입력 크기를 여기서 읽는다
    W = {p: windows(fn(m, K[p])) for p, m in data_m.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))

    rng, val = np.random.default_rng(p2.SEED), set()                 # 검증 클립은 학습에 쓰는 클립 중에서만 고른다
    for c in NAMES:
        val |= set(p2.split_video_paths(sorted(p for p in keep if p.parent.name == c), rng)[1])
    tr = [p for p in keep if p not in val]
    # 테스트 3개가 시드 하나의 우연인지 보려고 시드 0~9로 다시 학습해 테스트 정답 수를 센다
    seeds = [sum(NAMES[train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val], seed=sd)(W[p]).argmax()]
                 == p.parent.name for p in test) for sd in TEST_SEEDS]
    pred = train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    rows = [("test" if p in test else "val" if p in val else "excluded" if p in excl else "train", p, pred(W[p]))
            for p in test + sorted(val) + sorted(excl) + tr]

    acc, conf, ex = [], np.zeros((3, 3), int), {p: np.zeros(3, int) for p in excl}
    for seed in e1.CV_SEEDS:                                         # 채널 하나 빼고 학습 (뺀 클립은 학습에 안 씀)
        hit = 0
        for ch in sorted({chan(p) for p in keep + excl}):
            inn = [p for p in keep if chan(p) != ch]
            f = train([W[p] for p in inn], [lab(p) for p in inn], seed=seed)
            for p in keep + excl:
                if chan(p) == ch:
                    q = f(W[p]).argmax()
                    if p in excl:
                        ex[p][q] += 1
                    else:
                        y = NAMES.index(p.parent.name); conf[y, q] += 1; hit += y == q
        acc.append(hit / len(keep))
    return rows, acc, conf, ex, seeds


def main():
    text = ["# 실험 4 결과 (자동 생성)\n"]
    summary = ["| 학습에서 뺀 클립 | 특징값 | 테스트 (시드 42) | 테스트 평균 (시드 0~9) | 채널 교차검증 | 교차검증 롱킥 / 패스 / 슛 |", "|---|---|---|---|---|---|"]
    for ex_set in (EXCLUDE, set()):                                  # 안 뺀 쪽은 실험 2, 3과 같은 조건 (비교용)
        text += one(ex_set, summary)
    out = ROOT / "report/exp4_exclude_train"
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.md").write_text("\n".join(text[:1] + ["## 요약\n"] + summary + [""] + text[1:]) + "\n", encoding="utf-8")
    print("\n".join(summary))


def one(ex_set, summary):
    test, keep, excl, data_m, K = [], [], [], {}, {}
    for p in sorted(e1.RAW.glob("*/*.npz")) + sorted(e1.TEST.glob("*/*.npz")):
        m = e1.preprocess(p, e2.STEPS)
        if m is None:                                                # everypass: 계산상 불가능 (실험 1~3과 같음)
            continue
        data_m[p], K[p] = m, e3.kick_frame(p)
        (test if e1.TEST in p.parents else excl if p.stem in ex_set else keep).append(p)
    assert len(excl) == len(ex_set)

    n = len(keep); major = max(sum(p.parent.name == c for p in keep) for c in NAMES)
    label = ", ".join(sorted(x.split("_")[0] for x in ex_set)) or "없음"
    text = [f"# 학습에서 뺀 클립: {label}\n",
            f"교차검증 대상: 남은 {n}개 클립. 가장 많은 클래스만 찍어도 {major}/{n} = {major / n:.0%}\n"]
    for name, (feats, fn) in FEATURE_SETS.items():
        rows, acc, conf, ex, seeds = run(feats, fn, data_m, K, test, keep, excl)
        summary.append(f"| {label} | {name} | {sum(p.parent.name == NAMES[pr.argmax()] for t, p, pr in rows if t == 'test')}/3 | "
                       f"{np.mean(seeds):.1f}/3 ({' '.join(map(str, seeds))}) | {np.mean(acc):.0%} | {conf[0,0]}/{conf[0].sum()}, {conf[1,1]}/{conf[1].sum()}, {conf[2,2]}/{conf[2].sum()} |")
        sc = {s: f"{sum(p.parent.name == NAMES[pr.argmax()] for t, p, pr in rows if t == s)}/{sum(t == s for t, *_ in rows)}"
              for s in ("test", "val", "train")}
        text += [f"## {name} (뺀 클립: {label})\n", "| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |", "|---|---|---|---|",
                 f"| {sc['test']} | {sc['val']} | {sc['train']} | {np.mean(acc):.0%} ({min(acc):.0%}~{max(acc):.0%}) |\n",
                 "| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |", "|---|---|---|---|---|"]
        text += [f"| {t} | {p.stem} | {p.parent.name} | {NAMES[pr.argmax()]} | {' / '.join(f'{v:.2f}' for v in pr)} |"
                 for t, p, pr in rows if t != "train"]
        text += ["\n채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)\n"]
        text += [f"- {c}: {' / '.join(map(str, conf[i]))}" for i, c in enumerate(NAMES)]
        text += ["\n학습에서 뺀 클립을 교차검증 모델들이 무엇으로 봤나 (5시드, longkick/pass/shoot 횟수)\n"]
        text += [f"- {p.stem}: {' / '.join(map(str, v))}" for p, v in ex.items()]
        text.append("")
    return text


if __name__ == "__main__":
    main()
