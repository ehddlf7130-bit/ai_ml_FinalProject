# data/source/clips/<클래스>/*.mp4 로 수업 코드 p1 -> p2 -> p3 를 돌리고, 클립마다 p4 방식으로 예측한다.
# 수업 코드는 고치지 않고 함수만 가져다 쓴다. 저장소 최상위에서 실행.
import contextlib, html, io, json, sys
from pathlib import Path
import numpy as np, torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import p1_create_raw_keypoints as p1, p2_create_dataset as p2, p3_train_mlp as p3, p4_predict as p4

CLIPS = ROOT / "data" / "source" / "clips"
# 테스트 클립: 학습·검증에서 빼서 data/test_keypoints/<클래스>/ 에 둔다 (2026-12-17 사용자 지정)
TEST = {"pespecialist_156.4_158.0", "passguide_620.6_623.3", "faletto_305.0_309.5"}

# 1) 키포인트 추출 (이미 있으면 건너뜀)
for mp4 in sorted(CLIPS.glob("*/*.mp4")):
    out_dir = (Path(p1.RAW_TEST_DIR) if mp4.stem in TEST else p2.INPUT_DIR) / mp4.parent.name
    out_dir.mkdir(parents=True, exist_ok=True)
    if (out_dir / f"{mp4.stem}.npz").exists():
        continue
    # 영상마다 새 모델: 앞 영상의 추적 상태가 다음 영상 첫 프레임에 섞이지 않게
    p1.pose_model = p1.mp_pose.Pose(static_image_mode=False, model_complexity=2, smooth_landmarks=True,
                                    enable_segmentation=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)
    p1.extract_3d_keypoints(str(mp4), str(out_dir), mp4.stem)

# 2) 데이터셋, 3) 학습. 출력은 결과 페이지에도 넣으려고 잡아 둔다
log = io.StringIO()
with contextlib.redirect_stdout(log):
    p2.build_dataset()
    p3.main()
print(log.getvalue())

# 4) 클립별 예측. p2와 같은 시드로 나눠서 어떤 클립이 검증용이었는지 표시한다
rng = np.random.default_rng(p2.SEED)
val = set()
for d in sorted(p for p in p2.INPUT_DIR.iterdir() if p.is_dir()):
    _, v = p2.split_video_paths(sorted(list(d.glob("*.npz")) + list(d.glob("*.npy"))), rng)
    val |= set(v)

labels = json.load(open(p4.LABEL_PATH, encoding="utf-8"))
names = {i: k for k, i in labels.items()}
model = p3.ActionMLP(num_classes=len(labels))
model.load_state_dict(torch.load(p4.MODEL_PATH, weights_only=True)); model.eval()

print("\n분할  | 정답     | 예측     | 확률(" + "/".join(names[i] for i in range(len(names))) + ") | 클립 (프레임)")
train = sorted(set(p2.INPUT_DIR.glob("*/*.npz")) - val)
splits = {"test": sorted(Path(p1.RAW_TEST_DIR).glob("*/*.npz")), "val": sorted(val), "train": train}
sections = []
for split, paths in splits.items():
    hit = n = 0; cards = []
    for path in paths:
        motion = p4.load_raw_keypoints(path)
        with torch.no_grad():
            prob = torch.softmax(model(torch.from_numpy(p4.create_sequences(motion))), 1).mean(0)
        pred, true = names[prob.argmax().item()], path.parent.name
        hit += pred == true; n += 1
        print(f"{split:5} | {true:8} | {pred:8} | {' '.join(f'{p:.2f}' for p in prob.tolist())} | {path.stem} ({len(motion)})")
        bars = "".join(f'<div class=bar><span>{names[i]}</span><i style="width:{p*100:.0f}%"></i><b>{p:.2f}</b></div>'
                       for i, p in enumerate(prob.tolist()))
        cards.append(f'<figure class="{"ok" if pred == true else "ng"}"><video src="../source/clips/{true}/{path.stem}.mp4" '
                     f'controls loop muted preload=metadata></video><figcaption><b>정답 {true} → 예측 {pred}</b> '
                     f'{"✅" if pred == true else "❌"}<br>{path.stem} ({len(motion)}프레임){bars}</figcaption></figure>')
    print(f"--> {split} 클립 정확도 {hit}/{n}\n")
    title = {"test": "테스트 (지정한 클립, 학습·검증 모두 안 씀)", "val": "검증 (학습에 안 쓰고 모델 고를 때만 씀)", "train": "학습에 쓴 클립"}[split]
    sections.append(f"<h2>{title}: {hit}/{n} 맞힘</h2><div class=g>{''.join(cards)}</div>")

out = ROOT / "data" / "output" / "classify_result.html"
out.write_text(
    '<!doctype html><meta charset="utf-8"><title>분류 결과</title><style>body{font-family:sans-serif;margin:24px;'
    'background:#111;color:#eee}.g{display:flex;gap:16px;flex-wrap:wrap}figure{margin:0;padding:8px;border:3px solid}'
    '.ok{border-color:#2a7}.ng{border-color:#d44}video{width:380px;background:#000;display:block}figcaption{font-size:13px;'
    'margin-top:6px}.bar{display:flex;align-items:center;gap:6px;margin-top:3px}.bar span{width:64px}.bar i{height:10px;'
    'background:#59f}.bar b{font-weight:normal}pre{background:#222;padding:12px;font-size:12px}</style>'
    "<h1>클립별 예측 결과 (테두리: 초록 = 맞힘, 빨강 = 틀림)</h1>" + "".join(sections)
    + f"<h2>데이터셋·학습 로그</h2><pre>{html.escape(log.getvalue())}</pre>", encoding="utf-8")
print("결과 페이지:", out)
