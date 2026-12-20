# 실험 2: 좌표 99개 대신 킥 특징값 10개를 넣는다. 왜/어떻게/결과는 report/EXPERIMENTS.md 에 기록.
# 전처리는 실험 1의 좌우 + 시간(배속 포함)을 그대로 쓰고, 모델은 수업 코드의 ActionMLP를 입력 크기만 바꿔 쓴다.
#   .venv\Scripts\python.exe scripts\exp2_features.py
import sys
from pathlib import Path
import numpy as np, torch
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1
from exp1_preprocess import p2, p3

REPORT = ROOT / "report/exp2_features"
STEPS = ("mirror", "time")      # 좌우를 맞춰야 "차는 다리"가 항상 오른쪽이다. 각도·속도 값은 카메라 방향과 무관해서 각도 맞추기는 안 쓴다
SEQ, STRIDE, FPS = 30, 2, 30    # 조각 길이는 수업 코드와 같은 30프레임, 간격은 실험 1과 같다
NAMES = ["longkick", "pass", "shoot"]
UP = np.array([0, 1, 0])

# 이름, 뜻 (보고서 표에 그대로 나간다)
FEATURES = [
    ("knee_kick", "차는 다리 무릎 각도 (도, 180 = 쭉 폄)"),
    ("knee_support", "디딤발 무릎 각도 (도)"),
    ("hip_kick", "차는 다리 엉덩이 각도: 어깨-엉덩이-무릎 (도, 작을수록 다리를 앞으로 많이 들어 올림)"),
    ("trunk_lean", "상체 기울기 (도, + 앞으로 숙임, - 뒤로 젖힘)"),
    ("foot_speed", "차는 발목 속도 (m/s)"),
    ("foot_height", "차는 발목 높이 - 디딤발 발목 높이 (m)"),
    ("foot_turn", "차는 발이 바깥으로 돌아간 정도: 발 방향과 몸 앞 방향 사이 각 (도, 인사이드 패스는 크다)"),
    ("ankle_point", "발목 각도: 무릎-발목-발끝 (도, 발등으로 차면 발끝을 펴서 크다)"),
    ("arm_spread", "두 손목 사이 거리 / 어깨 너비"),
    ("pelvis_turn", "골반이 도는 속도 (도/초)"),
]


def angle(a, b, c):
    u, v = a - b, c - b
    return np.degrees(np.arccos(np.clip((u * v).sum(-1) / np.linalg.norm(u, axis=-1) / np.linalg.norm(v, axis=-1), -1, 1)))


def flat(v):
    """세로(y) 성분을 빼서 바닥 평면 위 방향만 남긴다."""
    return v * [1, 0, 1]


def features(m):
    """(T, 33, 3) 좌표 → (T, 10) 특징값. 좌우 맞추기 후라 차는 다리는 항상 오른쪽(24, 26, 28, 30, 32)이다."""
    m = savgol_filter(m, 5, 2, axis=0)                            # BlazePose 떨림 때문에 속도가 튀지 않도록 살짝 매끄럽게
    hip, sho = (m[:, 23] + m[:, 24]) / 2, (m[:, 11] + m[:, 12]) / 2
    hip_line = flat(m[:, 23] - m[:, 24])                          # 오른쪽 → 왼쪽 엉덩이
    fwd = np.cross(UP, hip_line)                                  # 몸 앞 방향 (오른쪽→왼쪽 선에 수직, 바닥 평면)
    fwd /= np.linalg.norm(fwd, axis=1, keepdims=True)
    trunk = sho - hip
    lean = np.degrees(np.arcsin(np.clip((trunk * fwd).sum(1) / np.linalg.norm(trunk, axis=1), -1, 1)))
    foot = flat(m[:, 32] - m[:, 30])                              # 뒤꿈치 → 발끝
    turn = np.degrees(np.arccos(np.clip((foot * fwd).sum(1) / np.linalg.norm(foot, axis=1), -1, 1)))
    yaw = np.unwrap(np.arctan2(hip_line[:, 2], hip_line[:, 0]))
    f = np.stack([
        angle(m[:, 24], m[:, 26], m[:, 28]),
        angle(m[:, 23], m[:, 25], m[:, 27]),
        angle(m[:, 12], m[:, 24], m[:, 26]),
        lean,
        np.linalg.norm(np.gradient(m[:, 28], 1 / FPS, axis=0), axis=1),
        m[:, 28, 1] - m[:, 27, 1],
        turn,
        angle(m[:, 26], m[:, 28], m[:, 32]),
        np.linalg.norm(m[:, 15] - m[:, 16], axis=1) / np.linalg.norm(m[:, 11] - m[:, 12], axis=1),
        np.abs(np.degrees(np.gradient(yaw, 1 / FPS))),
    ], 1)
    assert f.shape[1] == len(FEATURES) and np.isfinite(f).all()
    return f


def self_check():
    # 똑바로 서서 카메라(-z)를 보는 사람: 무릎 180도, 상체 기울기 0, 발은 앞을 향함(돌아간 각 0)
    m = np.zeros((10, 33, 3))
    m[:, 11], m[:, 12], m[:, 23], m[:, 24] = [.2, .5, 0], [-.2, .5, 0], [.1, 0, 0], [-.1, 0, 0]
    m[:, 25], m[:, 26], m[:, 27], m[:, 28] = [.1, -.45, 0], [-.1, -.45, 0], [.1, -.9, 0], [-.1, -.9, 0]
    m[:, 29], m[:, 30], m[:, 31], m[:, 32] = [.1, -.95, .05], [-.1, -.95, .05], [.1, -.95, -.15], [-.1, -.95, -.15]
    m[:, 15], m[:, 16] = [.2, 0, 0], [-.2, 0, 0]
    f = features(m)[5]
    assert np.allclose(f[[0, 1]], 180) and abs(f[3]) < 1e-6 and f[6] < 1e-6, f
    m[:, 11:13, 2] -= .2                                          # 어깨를 앞(-z)으로 → 앞으로 숙임 = +
    assert features(m)[5, 3] > 0


def windows(f):
    return np.stack([f[s:s + SEQ] for s in range(0, len(f) - SEQ + 1, STRIDE)])


def train(Xs, ys, Xv=None, yv=None, seed=42):
    """수업 코드 p3와 같은 학습(Adam, lr 0.001, batch 16, 30 에폭). 검증이 있으면 검증 최고 에폭을 쓴다.
    특징값마다 단위가 달라서(도, m/s, m) 학습 조각의 평균·표준편차로 표준화한다."""
    X, y = np.concatenate(Xs), np.concatenate(ys)
    mu, sd = X.mean((0, 1)), X.std((0, 1)) + 1e-6
    norm = lambda a: torch.tensor((a - mu) / sd, dtype=torch.float32)
    torch.manual_seed(seed)
    model = p3.ActionMLP(input_size=SEQ * len(FEATURES), num_classes=3)
    opt, loss = torch.optim.Adam(model.parameters(), lr=p3.LEARNING_RATE), torch.nn.CrossEntropyLoss()
    X, y = norm(X), torch.tensor(y, dtype=torch.long)
    best, best_state = -1, None
    for _ in range(p3.EPOCHS):
        model.train()
        for b in torch.randperm(len(X)).split(p3.BATCH_SIZE):
            opt.zero_grad(); loss(model(X[b]), y[b]).backward(); opt.step()
        if Xv is not None:
            model.eval()
            with torch.no_grad():
                acc = (model(norm(np.concatenate(Xv))).argmax(1).numpy() == np.concatenate(yv)).mean()
            if acc > best:
                best, best_state = acc, {k: v.clone() for k, v in model.state_dict().items()}
    if best_state:
        model.load_state_dict(best_state)
    model.eval()
    return lambda w: torch.softmax(model(norm(w)), 1).mean(0).detach().numpy()


def main():
    self_check()
    REPORT.mkdir(parents=True, exist_ok=True)
    paths = sorted(e1.RAW.glob("*/*.npz")) + sorted(e1.TEST.glob("*/*.npz"))
    data = {}
    for p in paths:
        m = e1.preprocess(p, STEPS)
        if m is not None:                                         # everypass: 배속하면 너무 짧아 빠진다 (실험 1과 같음)
            data[p] = features(m)
    test = [p for p in data if e1.TEST in p.parents]
    trval = [p for p in data if p not in test]

    # 1) 기준 실험과 같은 방식: p2와 같은 시드로 클래스마다 검증 클립을 고르고, 검증 최고 에폭 모델로 테스트
    rng, val = np.random.default_rng(p2.SEED), set()
    for c in NAMES:
        val |= set(p2.split_video_paths(sorted(p for p in trval if p.parent.name == c), rng)[1])
    tr = [p for p in trval if p not in val]
    W = {p: windows(f) for p, f in data.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
    predict = train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    rows = []
    for p in test + sorted(val) + tr:
        pr = predict(W[p]); s = "test" if p in test else "val" if p in val else "train"
        rows.append((s, p.stem, p.parent.name, NAMES[pr.argmax()], pr))
    score = {s: f"{sum(r[2] == r[3] for r in rows if r[0] == s)}/{sum(r[0] == s for r in rows)}" for s in ("test", "val", "train")}

    # 2) 채널 교차검증: 실험 1과 같은 방법 (채널 하나 빼고 학습, 5시드, 30 에폭 다 돌린 모델)
    acc, conf = [], np.zeros((3, 3), int)
    for seed in e1.CV_SEEDS:
        hit = 0
        for ch in sorted({p.stem.split("_")[0] for p in trval}):
            out = [p for p in trval if p.stem.split("_")[0] == ch]
            inn = [p for p in trval if p not in out]
            pred = train([W[p] for p in inn], [lab(p) for p in inn], seed=seed)
            for p in out:
                y, q = NAMES.index(p.parent.name), pred(W[p]).argmax()
                conf[y, q] += 1; hit += y == q
        acc.append(hit / len(trval))

    # 3) 넣은 값이 클래스마다 다른지: 차는 순간(구간의 22번째 프레임) 값의 클래스 평균, 테스트 제외
    k = e1.KICK_AT
    stat = ["| 특징값 | 뜻 | 롱킥 | 패스 | 슛 |", "|---|---|---|---|---|"]
    for i, (n, d) in enumerate(FEATURES):
        cell = []
        for c in NAMES:
            v = np.array([data[p][k, i] for p in trval if p.parent.name == c])
            cell.append(f"{v.mean():.2f} ± {v.std():.2f}" if abs(v.mean()) < 10 else f"{v.mean():.0f} ± {v.std():.0f}")
        stat.append(f"| {n} | {d} | " + " | ".join(cell) + " |")

    summary = (f"| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |\n|---|---|---|---|\n"
               f"| {score['test']} | {score['val']} | {score['train']} | {np.mean(acc):.0%} ({min(acc):.0%}~{max(acc):.0%}) |")
    print(summary)
    text = ["# 실험 2 결과 (자동 생성)\n", f"입력: 조각 하나 = {SEQ}프레임 × 특징값 {len(FEATURES)}개 = {SEQ * len(FEATURES)}개 숫자 (실험 1은 2,970개)\n",
            summary, "\n## 클립별 예측 (테스트, 검증)\n", "| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |", "|---|---|---|---|---|"]
    text += [f"| {s} | {c} | {y} | {q} {'O' if y == q else 'X'} | {' / '.join(f'{v:.2f}' for v in pr)} |" for s, c, y, q, pr in rows if s != "train"]
    text += ["\n채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)\n"]
    text += [f"- {c}: {' / '.join(map(str, conf[i]))}" for i, c in enumerate(NAMES)]
    text += ["\n## 차는 순간의 특징값 (클래스 평균 ± 표준편차, 테스트 3개 제외)\n"] + stat
    (REPORT / "result.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(stat))
    print(f"혼동표 롱킥/패스/슛 맞힘: {conf[0,0]}/{conf[0].sum()}, {conf[1,1]}/{conf[1].sum()}, {conf[2,2]}/{conf[2].sum()}")


if __name__ == "__main__":
    main()
