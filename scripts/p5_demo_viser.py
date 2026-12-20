# 데모 (2026-12-20): 최종 모델(실험 3-b, 시드 42)을 학습해 checkpoints/final_exp3b.pth로 저장하고,
# 테스트 9개를 수업 p4_predict.py처럼 Viser에 띄운다. 오른쪽 패널에서 클립을 고르면 정답, 예측 동작, 확신도, 세 확률이 바뀐다.
# 학습·특징값·분할은 exp3v2b_test_swap.py(= exp3v2_user_features.py + 테스트 슛 2개 바꿈)와 같다. 이전 파일은 고치지 않는다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\p5_demo_viser.py   (Ctrl+C로 끈다)
import inspect
import sys
import time
import webbrowser
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp3v2b_test_swap  # noqa: F401  import만으로 테스트 슛 2개를 바꾼다
import exp1_preprocess as e1
import exp0v2b_test9 as x0
import exp1v2_preprocess as x1
import exp2_features as e2
import exp2v2_features as x2
import exp3v2_user_features as x3
from exp2_features import NAMES
from p1_4_extra_post_processing import extra_post_process
from utils.viser_test import PoseViser

MODEL_PATH = ROOT / "checkpoints" / "final_exp3b.pth"
KO = {"longkick": "롱킥", "pass": "패스", "shoot": "슛"}
FPS = 30

# 1) 실험 3-b와 같은 특징값 (x3.main의 앞부분과 같음)
raw = x0.load_all()
ks, crop = {}, e1.crop_kick
e1.crop_kick = lambda m, k: (lambda r: ks.__setitem__("k", r[1]) or r)(crop(m, k))
data, shown = {}, {}
for p, m in raw.items():
    post = extra_post_process(m)[0]
    mm = x1.preprocess(p.stem, post)
    leg = x2.kick_leg(mm, ks["k"])
    data[p] = np.concatenate([x2.features(mm, leg), x3.user_features(mm, ks["k"], leg)], 1)
    shown[p] = post                                  # Viser에는 자르기 전 보정 좌표 전체를 보여 준다
e1.crop_kick = crop

test = [p for p in data if e1.TEST in p.parents]
trval = [p for p in data if p not in test]
rng, val = np.random.default_rng(e1.p2.SEED), set()
for c in NAMES:
    val |= set(e1.p2.split_video_paths(sorted(p for p in trval if p.parent.name == c), rng)[1])
tr = [p for p in trval if p not in val]
W = {p: e2.windows(f) for p, f in data.items()}
lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))

# 2) 학습(시드 42) 후 저장. e2.train은 예측 함수만 돌려주므로 모델과 표준화 값을 그 안에서 꺼낸다
predict = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
inner = inspect.getclosurevars(predict).nonlocals
norm = inspect.getclosurevars(inner["norm"]).nonlocals
MODEL_PATH.parent.mkdir(exist_ok=True)
torch.save({"state_dict": inner["model"].state_dict(), "mu": norm["mu"], "sd": norm["sd"],
            "names": NAMES, "features": [n for n, _ in x3.FEATS], "seq": e2.SEQ, "stride": e2.STRIDE}, MODEL_PATH)
print("saved", MODEL_PATH)

# 3) 테스트 9개 예측 (보고서 실험 3-b 표와 같은 순서)
by_stem = {p.stem: p for p in test}
clips = []
for c in NAMES:
    for s in x0.TEST9[c]:
        p = by_stem[s]
        pr = predict(W[p])
        clips.append((f"{KO[c]} | {s.split('_')[0]}", p, pr))
        print(f"{s:32s} 정답 {c:8s} 예측 {NAMES[pr.argmax()]:8s} ({' / '.join(f'{x:.2f}' for x in pr)})")

# 4) Viser: 수업 p4처럼 예측 동작과 확신도를 패널에 띄우고 뼈대를 반복 재생
vis = PoseViser(grid_size=3.0, grid_spacing=0.5, fps=FPS)
vis.server.scene.set_up_direction("+y")
gui = vis.server.gui
pick = gui.add_dropdown("클립", [name for name, *_ in clips])
answer = gui.add_text("정답", "", disabled=True)
pred_box = gui.add_text("Predicted Action", "", disabled=True)
conf_box = gui.add_number("Confidence", 0.0, disabled=True)
probs = gui.add_markdown("")
state = {"seq": None, "t": 0}


def select(_=None):
    name, p, pr = next(c for c in clips if c[0] == pick.value)
    seq = shown[p].copy()
    seq[:, :, [0, 2]] -= seq[:, [23, 24]][:, :, [0, 2]].mean((0, 1))   # 클립마다 이동 위치가 달라서 엉덩이 평균을 가운데로
    state["seq"], state["t"] = seq, 0
    k = int(pr.argmax())
    answer.value = KO[p.parent.name]
    pred_box.value = f"{KO[NAMES[k]]} {'✅' if NAMES[k] == p.parent.name else '❌'}"
    conf_box.value = round(float(pr[k]), 2)
    probs.content = "  \n".join(f"{KO[n]}: **{x:.2f}**" for n, x in zip(NAMES, pr))


pick.on_update(select)
select()


@vis.server.on_client_connect
def _(client):
    client.camera.position = (0.0, 1.6, 4.5)
    client.camera.look_at = (0.0, 0.8, 0.0)
    client.camera.up_direction = (0.0, 1.0, 0.0)


url = f"http://localhost:{vis.server.get_port()}"
print("opening", url, flush=True)
webbrowser.open(url)
try:
    while True:
        seq = state["seq"]
        vis._update_frame(seq[state["t"] % len(seq)])
        state["t"] += 1
        time.sleep(1 / FPS)
except KeyboardInterrupt:
    vis.server.stop()
