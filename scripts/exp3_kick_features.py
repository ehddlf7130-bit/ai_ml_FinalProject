# 실험 3: 사용자(축구 경험)가 설명한 롱킥과 슛의 차이로 특징값을 다시 만든다. 기록은 report/EXPERIMENTS.md.
# 전처리, 모델, 학습, 평가 방법은 실험 2와 똑같고 특징값만 바꾼다 (학습·평가 함수는 실험 2 것을 가져다 쓴다).
#   .venv\Scripts\python.exe scripts\exp3_kick_features.py
import sys
from pathlib import Path
import cv2, numpy as np
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1, exp2_features as e2
from exp2_features import angle, flat, FPS, NAMES, windows, train
from exp1_preprocess import p2

UP = np.array([0, 1, 0])
L_ANK, R_ANK, L_HEEL, L_TOE, R_TOE, R_KNEE = 27, 28, 29, 31, 32, 26   # 좌우 맞추기 후라 차는 발 = 오른쪽

# 이름, 뜻, 사용자 설명 중 어디에 해당하는지
FEATURES = [
    ("trunk_fwd", "상체 앞뒤 기울기 (도, + 앞으로 숙임, - 뒤로 누움)", "킥: 약간 뒤로 누움 / 슛: 무게 중심이 앞"),
    ("trunk_side", "상체 옆 기울기 (도, + 디딤발 쪽으로 기울어짐)", "킥: 상체가 옆으로 누움"),
    ("com_ahead", "몸 중심이 디딤발보다 앞에 있는 거리 (m)", "슛: 무게 중심이 앞"),
    ("com_speed", "몸 중심이 디딤발 위로 앞으로 나가는 속도 (m/s)", "슛: 달려나가는 힘을 공에 실음"),
    ("toe_height", "차는 발끝이 땅에서 떠 있는 높이 (m)", "킥: 공 하단, 잔디를 쓸듯이 / 슛: 공 중앙"),
    ("foot_up_speed", "차는 발목이 위로 올라가는 속도 (m/s)", "킥: 밑에서 위로 퍼 올림"),
    ("foot_fwd_speed", "차는 발목이 앞으로 나가는 속도 (m/s)", "차는 힘 (슛·킥 공통, 패스와 구분)"),
    ("ankle_point", "발목 각도: 무릎-발목-발끝 (도, 클수록 발끝을 폄)", "슛: 발목을 펴서 참"),
]


def kick_frame(path):
    """전처리 후 구간에서 공을 차는 프레임. 실험 1의 KICK 표(영상을 보고 적은 시각)를 실험 1과 똑같이 변환한다.
    대부분 22번째지만, 클립 끝에 걸리면 밀린다 (pespecialist 17, skilla 18, channelfcr 27, becomeelite_0401 29, cooket5 39).
    처음에는 발이 가장 빠른 프레임으로 찾았는데 cooket5, yeongin에서 틀려서 바꿨다."""
    frames = np.load(path, allow_pickle=True)["data"][::33, 0].astype(float)
    fps = cv2.VideoCapture(str(e1.CLIPS / path.parent.name / f"{path.stem}.mp4")).get(cv2.CAP_PROP_FPS)
    slow = e1.SLOW.get(path.stem, 1)
    m, t = e1.to_30fps(e1.p4.load_raw_keypoints(path).astype(float), frames, fps * slow)
    return e1.crop_kick(m, int(np.abs(t - e1.KICK[path.stem][0] / slow).argmin()))[1]


def frame_axes(m, k):
    """앞 = 차는 발이 휘두르는 방향 (바닥 평면). 옆 = 그와 수직이고 디딤발 쪽.
    실험 2는 엉덩이 선으로 앞을 정했는데, 3개 클립(becomeelite_0401, cooket5, skilla)에서 반대로 나왔다."""
    d = flat(m[min(k + 1, len(m) - 1), R_ANK] - m[k - 4, R_ANK])
    d /= np.linalg.norm(d)
    s = np.cross(UP, d)
    if ((m[:, 23] - m[:, 24]) @ s).mean() < 0:                       # 오른쪽(차는 쪽) → 왼쪽(디딤발 쪽)을 +로
        s = -s
    return d, s


def features(m, k):
    m = savgol_filter(m, 5, 2, axis=0)                               # 속도가 튀지 않게 (실험 2와 같음)
    d, s = frame_axes(m, k)
    hip, sho = (m[:, 23] + m[:, 24]) / 2, (m[:, 11] + m[:, 12]) / 2
    com = (hip + sho) / 2                                            # 몸 중심을 엉덩이와 어깨의 가운데로 어림
    trunk = sho - hip
    tl = np.linalg.norm(trunk, axis=1)
    ground = m[:, [L_ANK, L_HEEL, L_TOE], 1].min(1)                  # 디딤발의 가장 낮은 점을 땅으로
    ahead = (com - m[:, L_ANK]) @ d
    va = np.gradient(m[:, R_ANK], 1 / FPS, axis=0)
    f = np.stack([
        np.degrees(np.arcsin(np.clip(trunk @ d / tl, -1, 1))),
        np.degrees(np.arcsin(np.clip(trunk @ s / tl, -1, 1))),
        ahead,
        np.gradient(ahead, 1 / FPS),
        m[:, R_TOE, 1] - ground,
        va[:, 1],
        va @ d,
        angle(m[:, R_KNEE], m[:, R_ANK], m[:, R_TOE]),
    ], 1)
    assert f.shape[1] == len(FEATURES) and np.isfinite(f).all()
    return f


def self_check():
    # 카메라(-z) 쪽으로 오른발을 휘두르는 사람. 어깨를 앞(-z)과 왼쪽(+x)으로 옮기면 앞·옆 기울기가 둘 다 +
    m = np.zeros((40, 33, 3))
    m[:, 11], m[:, 12], m[:, 23], m[:, 24] = [.2, .5, 0], [-.2, .5, 0], [.1, 0, 0], [-.1, 0, 0]
    m[:, 25], m[:, 27], m[:, 29], m[:, 31] = [.1, -.45, 0], [.1, -.9, 0], [.1, -.95, .05], [.1, -.95, -.15]
    m[:, 26], m[:, 28], m[:, 32] = [-.1, -.45, 0], [-.1, -.9, 0], [-.1, -.95, -.15]
    m[:, 28, 2] = np.linspace(.5, -.5, 40)                           # 오른발이 -z로 휘둘러짐
    m[:, 32, 2] = m[:, 28, 2] - .15
    f = features(m, 20)
    assert abs(f[20, 0]) < 1e-6 and abs(f[20, 1]) < 1e-6 and f[20, 6] > 0, f[20]
    m[:, 11:13] += [.1, 0, -.1]
    f = features(m, 20)
    assert f[20, 0] > 0 and f[20, 1] > 0 and f[20, 2] > 0, f[20]


def main():
    """실험 2의 main()과 같은 순서. 다른 점은 특징값과, 표에서 "차는 순간"을 실제 타격 프레임으로 읽는 것뿐이다."""
    self_check()
    out = ROOT / "report/exp3_kick_features"
    out.mkdir(parents=True, exist_ok=True)
    e2.FEATURES = FEATURES                                           # train()이 입력 크기를 len(FEATURES)로 정한다
    data, K = {}, {}
    for p in sorted(e1.RAW.glob("*/*.npz")) + sorted(e1.TEST.glob("*/*.npz")):
        m = e1.preprocess(p, e2.STEPS)
        if m is not None:                                            # everypass는 빠진다 (실험 1, 2와 같음)
            K[p] = kick_frame(p)
            data[p] = features(m, K[p])
    test = [p for p in data if e1.TEST in p.parents]
    trval = [p for p in data if p not in test]
    W = {p: windows(f) for p, f in data.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))

    rng, val = np.random.default_rng(p2.SEED), set()                 # 기준 실험과 같은 검증 클립 고르기
    for c in NAMES:
        val |= set(p2.split_video_paths(sorted(p for p in trval if p.parent.name == c), rng)[1])
    tr = [p for p in trval if p not in val]
    predict = train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    rows = [("test" if p in test else "val" if p in val else "train", p, NAMES[predict(W[p]).argmax()], predict(W[p]))
            for p in test + sorted(val) + tr]
    score = {s: f"{sum(p.parent.name == q for t, p, q, _ in rows if t == s)}/{sum(t == s for t, *_ in rows)}" for s in ("test", "val", "train")}

    acc, conf = [], np.zeros((3, 3), int)                            # 채널 교차검증 (실험 1, 2와 같음)
    for seed in e1.CV_SEEDS:
        hit = 0
        for ch in sorted({p.stem.split("_")[0] for p in trval}):
            inn = [p for p in trval if p.stem.split("_")[0] != ch]
            pred = train([W[p] for p in inn], [lab(p) for p in inn], seed=seed)
            for p in trval:
                if p.stem.split("_")[0] == ch:
                    y, q = NAMES.index(p.parent.name), pred(W[p]).argmax()
                    conf[y, q] += 1; hit += y == q
        acc.append(hit / len(trval))

    summary = (f"| 테스트 | 검증 | 학습 | 채널 교차검증 (최소~최대) |\n|---|---|---|---|\n"
               f"| {score['test']} | {score['val']} | {score['train']} | {np.mean(acc):.0%} ({min(acc):.0%}~{max(acc):.0%}) |")
    stat = ["| 특징값 | 뜻 | 사용자 설명 | 롱킥 | 패스 | 슛 |", "|---|---|---|---|---|---|"]
    for i, (n, d, why) in enumerate(FEATURES):
        cell = []
        for c in NAMES:
            v = np.array([data[p][K[p], i] for p in trval if p.parent.name == c])
            cell.append(f"{v.mean():.2f} ± {v.std():.2f}" if abs(v.mean()) < 10 else f"{v.mean():.0f} ± {v.std():.0f}")
        stat.append(f"| {n} | {d} | {why} | " + " | ".join(cell) + " |")
    clip = ["| 클래스 | 클립 | 타격 프레임 | " + " | ".join(n for n, *_ in FEATURES) + " |", "|---|---|---|" + "---|" * len(FEATURES)]
    clip += [f"| {p.parent.name} | {p.stem} | {K[p]} | " + " | ".join(f"{v:.2f}" for v in data[p][K[p]]) + " |"
             for p in sorted(data, key=lambda p: (p.parent.name, p.stem))]
    text = ["# 실험 3 결과 (자동 생성)\n", f"입력: 조각 하나 = {e2.SEQ}프레임 × 특징값 {len(FEATURES)}개 = {e2.SEQ * len(FEATURES)}개 숫자\n", summary,
            "\n## 클립별 예측 (테스트, 검증)\n", "| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |", "|---|---|---|---|---|"]
    text += [f"| {t} | {p.stem} | {p.parent.name} | {q} {'O' if p.parent.name == q else 'X'} | {' / '.join(f'{v:.2f}' for v in pr)} |"
             for t, p, q, pr in rows if t != "train"]
    text += ["\n채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)\n"]
    text += [f"- {c}: {' / '.join(map(str, conf[i]))}" for i, c in enumerate(NAMES)]
    text += ["\n## 차는 순간의 특징값 (클래스 평균 ± 표준편차, 테스트 3개 제외)\n"] + stat
    text += ["\n## 클립별 차는 순간의 특징값\n"] + clip
    (out / "result.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print(summary); print("\n".join(stat))
    print(f"교차검증 맞힘 롱킥 {conf[0,0]}/{conf[0].sum()}, 패스 {conf[1,1]}/{conf[1].sum()}, 슛 {conf[2,2]}/{conf[2].sum()}")


if __name__ == "__main__":
    main()
