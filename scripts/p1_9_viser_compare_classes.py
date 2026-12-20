# 롱킥, 패스, 슛 클립을 3개씩 불러와 수업 보정(p1_2)과 추가 보정(p1_4)을 Viser에 나란히 띄운다.
# 줄 = 동작 종류, 칸마다 왼쪽 주황 = 수업 보정, 오른쪽 초록 = 추가 보정.
# 사용법 (final_project 폴더에서): python scripts/p1_9_viser_compare_classes.py
#   브라우저가 열리고 Ctrl+C를 누를 때까지 반복 재생한다. 오른쪽 패널에서 멈춤, 프레임, 속도를 바꿀 수 있다.
import os
import sys
import time
import webbrowser

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from scripts.p1_2_post_processing import create_height_corrected_target, load_raw_keypoints
from scripts.p1_4_extra_post_processing import extra_post_process
from utils.viser_test import POSE_CONNECTIONS, PoseViser

CLASSES = ["longkick", "pass", "shoot"]
PER_CLASS = 3
FPS = 30
PAIR_GAP, CLIP_GAP, ROW_GAP = 1.1, 3.2, 3.5   # 두 보정 사이, 클립 사이, 동작 줄 사이 (m)
COLORS = {"target": [1.0, 0.55, 0.1], "extra": [0.15, 0.65, 0.25]}

clips = []   # (동작, 이름, {"target": (T,33,3), "extra": (T,33,3)})
for c in CLASSES:
    paths = sorted(f for f in os.listdir(os.path.join(ROOT, "data", "raw_keypoints", c)) if f.endswith(".npz"))[:PER_CLASS]
    for f in paths:
        raw = load_raw_keypoints(os.path.join(ROOT, "data", "raw_keypoints", c, f)).astype(float)
        clips.append((c, f[:-4], {"target": create_height_corrected_target(raw), "extra": extra_post_process(raw)[0]}))
        print(f"loaded {c}/{f} ({len(raw)} frames)", flush=True)

vis = PoseViser(grid_size=9.0, grid_spacing=0.5, fps=FPS)
vis.server.scene.set_up_direction("+y")
vis.pose_points.visible = vis.pose_lines.visible = False

handles = []   # (좌표, 옮길 거리, 점, 선)
for i, (c, name, seqs) in enumerate(clips):
    row, col = CLASSES.index(c), i - CLASSES.index(c) * PER_CLASS
    base = np.array([(col - 1) * CLIP_GAP, 0.0, (row - 1) * ROW_GAP])
    vis.server.scene.add_label(f"/label{i}", f"{c} | {name}", position=base + [0, 2.1, 0], anchor="bottom-center")
    for k, (kind, s) in enumerate(seqs.items()):
        dx = base + [(k - 0.5) * PAIR_GAP, 0, 0]
        col_rgb = np.array(COLORS[kind])
        pts = vis.server.scene.add_point_cloud(f"/p{i}_{kind}", points=s[0] + dx, colors=np.tile(col_rgb, (33, 1)),
                                               point_size=0.025, point_shape="circle")
        lines = vis.server.scene.add_line_segments(f"/l{i}_{kind}", points=np.zeros((len(POSE_CONNECTIONS), 2, 3)),
                                                   colors=np.tile(col_rgb, (len(POSE_CONNECTIONS), 2, 1)), line_width=3.0)
        handles.append((s, dx, pts, lines))

T_MAX = max(len(s) for s, *_ in handles)
gui = vis.server.gui
gui.add_markdown("**주황** = 수업 보정 (p1_2)  \n**초록** = 추가 보정 (p1_4)")
playing = gui.add_checkbox("재생", True)
frame = gui.add_slider("프레임", 0, T_MAX - 1, 1, 0)
speed = gui.add_slider("속도", 0.1, 1.0, 0.1, 1.0)


def show(f):
    # 클립 길이가 달라서 짧은 클립은 자기 길이에서 다시 처음으로 돈다
    for s, dx, pts, lines in handles:
        p = s[f % len(s)] + dx
        pts.points = p
        lines.points = np.array([[p[a], p[b]] for a, b in POSE_CONNECTIONS])


frame.on_update(lambda _: show(int(frame.value)))
show(0)


@vis.server.on_client_connect
def _(client):
    # 앞쪽 위에서 비스듬히 내려다봐서 세 줄이 겹치지 않게 한다
    client.camera.position = (0.0, 7.5, 11.0)
    client.camera.look_at = (0.0, 0.5, 0.0)
    client.camera.up_direction = (0.0, 1.0, 0.0)


url = f"http://localhost:{vis.server.get_port()}"
print("opening", url, flush=True)
webbrowser.open(url)
try:
    while True:
        if playing.value:
            frame.value = (int(frame.value) + 1) % T_MAX   # on_update가 화면을 바꾼다
        time.sleep(1 / (FPS * speed.value))
except KeyboardInterrupt:
    vis.server.stop()
