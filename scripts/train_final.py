# 최종 모델 학습·저장 (2026-12-21): 실험 3-b(특징값 18개 + 수업 코드 ActionMLP, 시드 42)를 학습해 checkpoints/final_exp3b.pth로 저장한다.
# 특징값·분할·학습은 exp3v2b_test_swap.py(= exp3v2_user_features.py + 테스트 슛 2개 바꿈)와 같다. 영상 없이 키포인트(.npz)만 있으면 된다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\train_final.py
import inspect
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp3v2b_test_swap  # noqa: F401  import만으로 테스트 슛 2개를 바꾼다
import exp0v2b_test9 as x0
import exp1_preprocess as e1
import exp1v2_preprocess as x1
import exp2_features as e2
import exp2v2_features as x2
import exp3v2_user_features as x3
from exp2_features import NAMES
from p1_4_extra_post_processing import extra_post_process

MODEL_PATH = ROOT / "checkpoints" / "final_exp3b.pth"


def build():
    """클립마다 조각 (2, 30, 18). 돌려주는 것: 조각, 테스트·학습·검증 경로, 라벨 함수 (x3.main 앞부분과 같음)."""
    raw = x0.load_all()
    ks, crop = {}, e1.crop_kick
    e1.crop_kick = lambda m, k: (lambda r: ks.__setitem__("k", r[1]) or r)(crop(m, k))   # 자른 뒤 차는 순간 위치를 기록
    data = {}
    for p, m in raw.items():
        mm = x1.preprocess(p.stem, extra_post_process(m)[0])
        leg = x2.kick_leg(mm, ks["k"])
        data[p] = np.concatenate([x2.features(mm, leg), x3.user_features(mm, ks["k"], leg)], 1)
    e1.crop_kick = crop
    test = [p for p in data if e1.TEST in p.parents]
    trval = [p for p in data if p not in test]
    rng, val = np.random.default_rng(e1.p2.SEED), set()
    for c in NAMES:
        val |= set(e1.p2.split_video_paths(sorted(p for p in trval if p.parent.name == c), rng)[1])
    tr = [p for p in trval if p not in val]
    W = {p: e2.windows(f) for p, f in data.items()}
    lab = lambda p: np.full(len(W[p]), NAMES.index(p.parent.name))
    return W, test, tr, sorted(val), lab


def load(path=MODEL_PATH):
    """저장한 모델 → 예측 함수 (조각들 → 세 클래스 확률, 조각 평균)."""
    ck = torch.load(path, weights_only=False)
    model = e2.p3.ActionMLP(input_size=ck["seq"] * len(ck["features"]), num_classes=len(ck["names"]))
    model.load_state_dict(ck["state_dict"]); model.eval()
    norm = lambda a: torch.tensor((a - ck["mu"]) / ck["sd"], dtype=torch.float32)
    return lambda w: torch.softmax(model(norm(w)), 1).mean(0).detach().numpy()


def main():
    W, test, tr, val, lab = build()
    predict = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    # e2.train은 예측 함수만 돌려주므로 모델과 표준화 값을 그 안에서 꺼낸다
    inner = inspect.getclosurevars(predict).nonlocals
    norm = inspect.getclosurevars(inner["norm"]).nonlocals
    MODEL_PATH.parent.mkdir(exist_ok=True)
    torch.save({"state_dict": inner["model"].state_dict(), "mu": norm["mu"], "sd": norm["sd"],
                "names": NAMES, "features": [n for n, _ in x3.FEATS], "seq": e2.SEQ, "stride": e2.STRIDE}, MODEL_PATH)
    loaded = load()
    hit = 0
    for p in test:
        pr = loaded(W[p])
        assert np.allclose(pr, predict(W[p]), atol=1e-6)          # 저장·불러오기 확인
        hit += NAMES[pr.argmax()] == p.parent.name
        print(f"{p.stem:32s} 정답 {p.parent.name:8s} 예측 {NAMES[pr.argmax()]:8s} ({' / '.join(f'{x:.2f}' for x in pr)})")
    print(f"테스트 {hit}/{len(test)} · 저장: {MODEL_PATH}")


if __name__ == "__main__":
    main()
