# 실험 6: 모델을 MLP에서 1D CNN으로 바꾼다. 입력은 수업 코드와 같은 좌표 99개 x 30프레임.
# 전처리 없음(수업 코드 그대로) / 전처리 있음(실험 1의 각도 + 좌우 + 시간) 두 조건에서 CNN을 돌리고,
# 같은 데이터·같은 학습 설정의 MLP도 함께 돌려 "모델만 바꾼 효과"를 본다.
#   .venv\Scripts\python.exe scripts\exp6_cnn.py
import sys
from pathlib import Path
import numpy as np, torch
from torch import nn

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1
from exp1_preprocess import p2, p3

REPORT = ROOT / "report/exp6_cnn"
NAMES = ["longkick", "pass", "shoot"]
SEQ = 30
# 전처리 이름, 적용 단계, 조각 간격 (시간 맞추기 후에는 45프레임뿐이라 실험 1처럼 간격 2)
CONDITIONS = [("전처리 없음", (), p2.STRIDE), ("전처리 있음 (각도 + 좌우 + 시간)", e1.STEPS, 2)]
TEST_SEEDS = range(10)
chan = lambda p: p.stem.split("_")[0]


class ActionCNN(nn.Module):
    """시간 축으로 미는 1D 합성곱. 5프레임(약 0.17초)짜리 움직임 패턴을 찾고,
    조각 안 어디에 있든 가장 강한 반응만 남긴다(max pool). MLP는 차는 순간이 조각의 몇 번째 프레임인지에 묶인다."""
    def __init__(self, in_ch=99, num_classes=3):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv1d(in_ch, 64, 5, padding=2), nn.ReLU(),
            nn.Conv1d(64, 64, 5, padding=2), nn.ReLU(),
            nn.AdaptiveMaxPool1d(1), nn.Flatten(), nn.Linear(64, num_classes))

    def forward(self, x):                      # x: (N, 30, 99) → 채널 = 좌표 99개, 길이 = 30프레임
        return self.net(x.transpose(1, 2))


MODELS = {"CNN": ActionCNN, "MLP (수업 코드)": lambda: p3.ActionMLP(num_classes=3)}


def seqs(m, stride):
    return np.stack([m[s:s + SEQ].reshape(SEQ, 99) for s in range(0, len(m) - SEQ + 1, stride)]).astype(np.float32)


def train(make, Xs, ys, Xv=None, yv=None, seed=42):
    """수업 코드 p3와 같은 학습(Adam, lr 0.001, batch 16, 30 에폭, 입력 정규화 없음). 검증이 있으면 검증 최고 에폭을 쓴다."""
    X, y = torch.from_numpy(np.concatenate(Xs)), torch.from_numpy(np.concatenate(ys)).long()
    torch.manual_seed(seed)
    model = make()
    opt, loss = torch.optim.Adam(model.parameters(), lr=p3.LEARNING_RATE), nn.CrossEntropyLoss()
    best, best_state = -1, None
    for _ in range(p3.EPOCHS):
        model.train()
        for b in torch.randperm(len(X)).split(p3.BATCH_SIZE):
            opt.zero_grad(); loss(model(X[b]), y[b]).backward(); opt.step()
        if Xv is not None:
            model.eval()
            with torch.no_grad():
                acc = (model(torch.from_numpy(np.concatenate(Xv))).argmax(1).numpy() == np.concatenate(yv)).mean()
            if acc > best:
                best, best_state = acc, {k: v.clone() for k, v in model.state_dict().items()}
    if best_state:
        model.load_state_dict(best_state)
    model.eval()
    return lambda w: torch.softmax(model(torch.from_numpy(w)), 1).mean(0).detach().numpy()


def self_check():
    assert ActionCNN()(torch.zeros(4, SEQ, 99)).shape == (4, 3)
    m = np.arange(45 * 99, dtype=float).reshape(45, 33, 3)
    s = seqs(m, 2)
    assert s.shape == (8, SEQ, 99) and np.array_equal(s[1, 0], m[2].ravel())


def run(make, W, test, train_val):
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
    rng, val = np.random.default_rng(p2.SEED), set()                  # 수업 코드 p2와 같은 방법·시드로 검증 클립을 고른다
    for c in NAMES:
        val |= set(p2.split_video_paths(sorted(p for p in train_val if p.parent.name == c), rng)[1])
    tr = [p for p in train_val if p not in val]
    fit = lambda sd: train(make, [W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val], seed=sd)
    # 테스트가 3개뿐이라 시드 0~9로 다시 학습해 테스트 정답 수의 평균을 본다
    seeds = [sum(NAMES[fit(sd)(W[p]).argmax()] == p.parent.name for p in test) for sd in TEST_SEEDS]
    pred = fit(42)
    rows = [("test" if p in test else "val" if p in val else "train", p, pred(W[p])) for p in test + sorted(val) + tr]

    acc, conf, per = [], np.zeros((3, 3), int), {p: np.zeros(3, int) for p in train_val}
    for seed in e1.CV_SEEDS:                                          # 채널 하나 빼고 30 에폭 학습 → 뺀 채널 예측
        hit = 0
        for ch in sorted({chan(p) for p in train_val}):
            inn = [p for p in train_val if chan(p) != ch]
            f = train(make, [W[p] for p in inn], [lab(p) for p in inn], seed=seed)
            for p in train_val:
                if chan(p) == ch:
                    q, y = f(W[p]).argmax(), NAMES.index(p.parent.name)
                    conf[y, q] += 1; per[p][q] += 1; hit += y == q
        acc.append(hit / len(train_val))
    return rows, seeds, acc, conf, per


def main():
    self_check()
    REPORT.mkdir(parents=True, exist_ok=True)
    paths = sorted(e1.RAW.glob("*/*.npz")) + sorted(e1.TEST.glob("*/*.npz"))
    # 시간 맞추기를 하면 만들 수 없는 클립(everypass)은 두 조건 모두에서 빼서 같은 클립으로 비교한다
    data = {c: {p: e1.preprocess(p, steps) for p in paths} for c, steps, _ in CONDITIONS}
    drop = {p for d in data.values() for p, m in d.items() if m is None}
    keep = [p for p in paths if p not in drop]
    test = [p for p in keep if e1.TEST in p.parents]
    train_val = [p for p in keep if p not in test]
    major = max(sum(p.parent.name == c for p in train_val) for c in NAMES)

    summary = ["| 전처리 | 모델 | 테스트 (시드 42) | 테스트 평균 (시드 0~9) | 검증 | 학습 | 채널 교차검증 (최소~최대) | 교차검증 롱킥 / 패스 / 슛 |",
               "|---|---|---|---|---|---|---|---|"]
    text = [f"빠진 클립 (두 조건 공통): {', '.join(p.stem for p in drop) or '없음'}\n",
            f"교차검증 대상 {len(train_val)}개. 가장 많은 클래스만 찍어도 {major}/{len(train_val)} = {major / len(train_val):.0%}\n"]
    for cname, steps, stride in CONDITIONS:
        W = {p: seqs(data[cname][p], stride) for p in keep}
        for mname, make in MODELS.items():
            rows, seeds, acc, conf, per = run(make, W, test, train_val)
            sc = {s: f"{sum(p.parent.name == NAMES[pr.argmax()] for t, p, pr in rows if t == s)}/{sum(t == s for t, *_ in rows)}"
                  for s in ("test", "val", "train")}
            summary.append(f"| {cname} | {mname} | {sc['test']} | {np.mean(seeds):.1f}/3 ({' '.join(map(str, seeds))}) | {sc['val']} | {sc['train']} | "
                           f"{np.mean(acc):.0%} ({min(acc):.0%}~{max(acc):.0%}) | {conf[0,0]}/{conf[0].sum()}, {conf[1,1]}/{conf[1].sum()}, {conf[2,2]}/{conf[2].sum()} |")
            print(summary[-1], flush=True)
            text += [f"\n## {cname} / {mname}\n", "| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |", "|---|---|---|---|---|"]
            text += [f"| {t} | {p.stem} | {p.parent.name} | {NAMES[pr.argmax()]} | {' / '.join(f'{v:.2f}' for v in pr)} |"
                     for t, p, pr in rows if t != "train"]
            text += ["\n채널 교차검증: 클립별 예측 횟수 (5시드, longkick / pass / shoot)\n", "| 클립 | 정답 | longkick / pass / shoot |", "|---|---|---|"]
            text += [f"| {p.stem} | {p.parent.name} | {' / '.join(map(str, v))} |" for p, v in per.items()]
    (REPORT / "result.md").write_text("# 실험 6 결과 (자동 생성)\n\n## 요약\n\n" + "\n".join(summary) + "\n\n" + "\n".join(text) + "\n",
                                      encoding="utf-8")


if __name__ == "__main__":
    main()
