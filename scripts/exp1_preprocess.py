# 실험 1: 전처리 3개(각도·좌우·시간)를 켜고 끄며 기준 실험과 비교한다. 왜/어떻게/결과는 report/EXPERIMENTS.md 에 기록.
# 수업 코드(p2, p3, p4)는 고치지 않고 경로와 STRIDE 값만 바꿔서 부른다. 저장소 최상위에서 실행:
#   .venv\Scripts\python.exe scripts\exp1_preprocess.py
import contextlib, io, itertools, json, shutil, sys
from pathlib import Path
import cv2, numpy as np, torch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import p2_create_dataset as p2, p3_train_mlp as p3, p4_predict as p4

CLIPS, RAW, TEST = ROOT / "data/source/clips", ROOT / "data/raw_keypoints", ROOT / "data/test_keypoints"
OUT, REPORT = ROOT / "data/exp1", ROOT / "report/exp1_preprocess"
STEPS = ("view", "mirror", "time")   # 각도 맞추기, 좌우 맞추기, 시간 맞추기
CROP, KICK_AT = 45, 22               # 시간 맞추기: 1.5초(45프레임)를 남기고 타격을 가운데(22번째)에 둔다
CV_SEEDS = range(5)

# 공에 발이 닿는 시각(초)과 차는 발. 영상을 프레임 단위로 보고 적었다.
# shortcut: 손으로 적은 값이라 새 클립을 넣으면 한 줄 추가해야 한다. 클립이 많아지면 자동 검출로 바꾼다.
KICK = {
    "becomeelite_0312_0317": (1.70, "R"), "becomeelite_0401_0406": (3.36, "R"), "cooket5_037.9_042.95": (4.47, "L"),
    "everypass_111.5_115.3": (2.66, "R"), "op1gk_122.85_126.2": (2.02, "R"), "passguide_620.6_623.3": (0.93, "R"),
    "rcperformance_247.0_251.5": (1.34, "L"),
    "noemie_013.0_017.4": (2.02, "R"), "pespecialist_156.4_158.0": (0.57, "R"), "primecoaching_0034_0039": (3.36, "L"),
    "primecoaching_0042_0047": (2.47, "R"), "understandsoccer_248.4_253.0": (2.40, "R"), "yeongin_126.8_131.6": (2.80, "R"),
    "ayso_007.0_011.7": (2.77, "R"), "channelfcr_0052_0057": (3.78, "L"), "faletto_305.0_309.5": (3.01, "R"),
    "mattbrooks_000.6_004.3": (0.76, "R"), "skilla_024.9_029.3": (1.20, "R"),
    "snowasmr_0441_0446": (2.44, "R"), "snowasmr_0448_0453": (3.34, "R"), "snowasmr_0458_0503": (3.24, "R"),
    # 2026-12-17 추가: 사용자 정의에 맞는 슛 (상체 앞, 낮고 강한 발등 슛). progressive는 뒤에서 찍은 왼발 킥
    "progressive_547.0_550.5": (1.40, "L"), "forumsport_152.6_157.0": (0.97, "R"), "goale_217.6_222.6": (2.74, "R"),
}
# 슬로모션 배율. 도움닫기 한 걸음 시간을 실제 속도 클립(약 0.3초)과 비교해 정했다.
# 예: cooket5는 한 걸음이 약 1.0초 → 3배 느림. 시간 맞추기를 할 때 이 배율만큼 빠르게 돌린다.
SLOW = {"becomeelite_0401_0406": 3, "cooket5_037.9_042.95": 3, "everypass_111.5_115.3": 4,
        "channelfcr_0052_0057": 2, "skilla_024.9_029.3": 2}
L_HIP, R_HIP = 23, 24
# BlazePose 좌우 짝: 눈 1-3/4-6, 귀 7/8, 입 9/10, 11번부터는 홀수가 왼쪽, 짝수가 오른쪽
SWAP = np.array([0, 4, 5, 6, 1, 2, 3, 8, 7, 10, 9] + [i + 1 if i % 2 else i - 1 for i in range(11, 33)])


def to_30fps(motion, frames, fps):
    """시간 맞추기 ①: 실제 시각을 기준으로 1초에 30프레임이 되게 선형 보간한다."""
    t = frames / fps
    new_t = np.arange(t[0], t[-1] + 1e-9, 1 / 30)
    flat = motion.reshape(len(motion), -1)
    return np.stack([np.interp(new_t, t, c) for c in flat.T], 1).reshape(-1, 33, 3), new_t


def crop_kick(motion, k):
    """시간 맞추기 ②: 타격 앞뒤만 남긴다. 클립 끝에 걸리면 길이는 유지하고 자리만 옮긴다."""
    s = int(np.clip(k - KICK_AT, 0, len(motion) - CROP))
    return motion[s:s + CROP], k - s


def mirror(motion):
    """좌우 맞추기: 거울처럼 x를 뒤집고, 왼쪽 관절과 오른쪽 관절의 번호를 바꾼다."""
    return motion[:, SWAP] * [-1, 1, 1]


def align_view(motion, k, half):
    """각도 맞추기: 타격 앞뒤 half프레임의 평균 엉덩이 선(오른쪽→왼쪽)이 +x를 보도록 세로축(y)으로 돌린다.
    클립 전체를 한 각도로만 돌린다. 프레임마다 돌리면 차면서 골반이 도는 동작이 사라진다."""
    w = motion[max(0, k - half):k + half + 1]
    x, _, z = (w[:, L_HIP] - w[:, R_HIP]).mean(0)
    c, s = np.array([x, z]) / np.hypot(x, z)
    return motion @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def preprocess(path, steps):
    """steps에 든 전처리만 적용한다. 비어 있으면 기준 실험과 똑같은 좌표가 나온다.
    시간 맞추기 후 실제 길이가 CROP보다 짧으면 None (조각을 만들 수 없음)."""
    motion = p4.load_raw_keypoints(path).astype(float)
    if not steps:
        return motion
    fps = cv2.VideoCapture(str(CLIPS / path.parent.name / f"{path.stem}.mp4")).get(cv2.CAP_PROP_FPS)
    frames = np.load(path, allow_pickle=True)["data"][::33, 0].astype(float)
    kick, foot = KICK[path.stem]
    t = frames / fps
    if "time" in steps:
        slow = SLOW.get(path.stem, 1)                  # 슬로모션이면 fps를 배율만큼 올린 것처럼 = 빨리 감기
        motion, t = to_30fps(motion, frames, fps * slow)
        kick, fps = kick / slow, 30
        if len(motion) < CROP:
            return None
    k = int(np.abs(t - kick).argmin())
    if "time" in steps:
        motion, k = crop_kick(motion, k)
    if "mirror" in steps and foot == "L":
        motion = mirror(motion)
    if "view" in steps:
        motion = align_view(motion, k, round(fps / 2))
    return motion


def self_check():
    m = np.random.default_rng(0).normal(size=(60, 33, 3))
    assert np.allclose(mirror(mirror(m)), m)
    a = align_view(m, 30, 15)
    hip = (a[15:46, L_HIP] - a[15:46, R_HIP]).mean(0)
    assert hip[0] > 0 and abs(hip[2]) < 1e-9                                    # 엉덩이 선이 +x
    assert np.allclose(np.linalg.norm(a[:, 11] - a[:, 13], axis=1), np.linalg.norm(m[:, 11] - m[:, 13], axis=1))  # 뼈 길이 유지
    c, k = crop_kick(m, 5)
    assert len(c) == CROP and np.array_equal(c[k], m[5])
    r, t = to_30fps(m, np.arange(60.), 60)
    assert np.allclose(r, m[::2]) and np.isclose(t[1], 1 / 30)
    assert set(SLOW) <= set(KICK)                                               # 배율 표의 이름 오타 방지


def clip_prob(model, motion):
    with torch.no_grad():
        return torch.softmax(model(torch.from_numpy(p4.create_sequences(motion))), 1).mean(0).numpy()


def run_like_baseline(name, data):
    """기준 실험과 같은 순서: 수업 코드 p2로 나누고 p3로 학습(검증 최고 에폭 저장)한 뒤 클립마다 예측한다."""
    d = OUT / name
    shutil.rmtree(d, ignore_errors=True)
    for p, m in data.items():
        if TEST not in p.parents:
            (d / "keypoints" / p.parent.name).mkdir(parents=True, exist_ok=True)
            np.save(d / "keypoints" / p.parent.name / f"{p.stem}.npy", m)
    p2.INPUT_DIR, p2.OUTPUT_DIR = d / "keypoints", d / "dataset"
    p3.DATA_DIR, p3.MODEL_DIR = d / "dataset", d / "checkpoints"
    p2.OUTPUT_DIR.mkdir(); p3.MODEL_DIR.mkdir()
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        p2.build_dataset(); p3.main()
    (d / "log.txt").write_text(log.getvalue(), encoding="utf-8")
    labels = json.load(open(d / "dataset/labels.json", encoding="utf-8"))
    rng, val = np.random.default_rng(p2.SEED), set()
    for c in labels:                                                           # p2와 같은 시드로 검증 클립을 알아낸다
        val |= {x.stem for x in p2.split_video_paths(sorted((d / "keypoints" / c).glob("*.npy")), rng)[1]}
    model = p3.ActionMLP(num_classes=3)
    model.load_state_dict(torch.load(p3.MODEL_DIR / "best_mlp.pth", weights_only=True)); model.eval()
    names, rows = list(labels), []
    for p, m in data.items():
        prob = clip_prob(model, m)
        split = "test" if TEST in p.parents else "val" if p.stem in val else "train"
        rows.append((split, p.stem, p.parent.name, names[prob.argmax()], prob))
    return rows


def channel_cv(data):
    """채널 하나를 통째로 빼고 학습 → 뺀 채널을 예측. 테스트 3개는 쓰지 않는다. 시드별 정확도를 돌려준다.
    뺀 채널로 에폭을 고르면 답을 엿보는 셈이라, 30 에폭을 다 돌린 모델을 쓴다."""
    names = ["longkick", "pass", "shoot"]
    items = [(p.stem.split("_")[0], names.index(p.parent.name), m) for p, m in data.items() if TEST not in p.parents]
    acc, conf = [], np.zeros((3, 3), int)
    for seed in CV_SEEDS:
        hit = 0
        for ch in sorted({i[0] for i in items}):
            seqs = [(p4.create_sequences(m), y) for c, y, m in items if c != ch]
            X = torch.from_numpy(np.concatenate([s for s, _ in seqs]))
            Y = torch.tensor(np.concatenate([[y] * len(s) for s, y in seqs])).long()
            torch.manual_seed(seed)
            model = p3.ActionMLP(num_classes=3)
            opt, loss = torch.optim.Adam(model.parameters(), lr=p3.LEARNING_RATE), torch.nn.CrossEntropyLoss()
            for _ in range(p3.EPOCHS):
                for b in torch.randperm(len(X)).split(p3.BATCH_SIZE):
                    opt.zero_grad(); loss(model(X[b]), Y[b]).backward(); opt.step()
            for c, y, m in items:
                if c == ch:
                    pred = clip_prob(model, m).argmax()
                    conf[y, pred] += 1; hit += pred == y
        acc.append(hit / len(items))
    return acc, conf


def main():
    self_check()
    REPORT.mkdir(parents=True, exist_ok=True)
    paths = sorted(RAW.glob("*/*.npz")) + sorted(TEST.glob("*/*.npz"))
    class_stride = p2.STRIDE
    out = ["| 전처리 | 테스트 | 검증 | 학습 | 채널 교차검증 (5시드 평균, 최소~최대) |", "|---|---|---|---|---|"]
    detail = []
    for n in range(4):
        for steps in itertools.combinations(STEPS, n):
            name = "+".join(steps) or "base"
            # 시간 맞추기를 하면 클립이 45프레임뿐이라, 조각 수가 기준 실험과 비슷하도록 간격을 줄인다
            p2.STRIDE = p4.STRIDE = 2 if "time" in steps else class_stride
            data = {p: preprocess(p, steps) for p in paths}
            dropped = [p.stem for p, m in data.items() if m is None]
            data = {p: m for p, m in data.items() if m is not None}
            rows = run_like_baseline(name, data)
            acc, conf = channel_cv(data)
            score = {s: f"{sum(r[2] == r[3] for r in rows if r[0] == s)}/{sum(r[0] == s for r in rows)}" for s in ("test", "val", "train")}
            out.append(f"| {name} | {score['test']} | {score['val']} | {score['train']} | "
                       f"{np.mean(acc):.0%} ({min(acc):.0%}~{max(acc):.0%}) |")
            print(out[-1], flush=True)
            detail += [f"\n## {name}\n", f"빠진 클립 (실제 길이가 {CROP}프레임보다 짧음): {', '.join(dropped) or '없음'}\n", "| 구분 | 클립 | 정답 | 예측 | longkick / pass / shoot |", "|---|---|---|---|---|"]
            detail += [f"| {s} | {c} | {y} | {q} {'O' if y == q else 'X'} | {' / '.join(f'{v:.2f}' for v in pr)} |"
                       for s, c, y, q, pr in sorted(rows, key=lambda r: ("test", "val", "train").index(r[0])) if s != "train"]
            detail += ["\n채널 교차검증 혼동표 (행 = 정답, 열 = 예측 longkick/pass/shoot, 5시드 합계)", ""]
            detail += [f"- {c}: {' / '.join(map(str, conf[i]))}" for i, c in enumerate(("longkick", "pass", "shoot"))]
    (REPORT / "result.md").write_text("# 실험 1 결과 (자동 생성)\n\n" + "\n".join(out + detail) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
