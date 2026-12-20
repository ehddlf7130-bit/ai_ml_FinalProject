# 실험 3 다시 (2026-12-21, 사용자 요청): 테스트 슛을 사용자가 생각한 '잘 찬(이상적인) 슛' 3개로 바꾼다.
#   질문: 실험 3의 MLP가 이상적인 슛을 슛이라고 판단하는가?
#   테스트로: goale_217.6_222.6, faletto_305.0_309.5, progressive_547.0_550.5 (셋 다 학습에 같은 채널 없음)
#   학습 쪽으로: 실험 3-b의 테스트 슛 mattbrooks_000.6_004.3, soccerfactorytv_116.0_120.5, marinos_145.9_150.9
# 나머지(특징값 18개, 분할 방법, 학습, 채널 교차검증)는 exp3v2_user_features.py와 같다. 이전 파일은 고치지 않는다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp3v2c_ideal_test.py
# 결과: report/v2_exp3c_ideal_test/result.md, 보고서 그림 report/final_report/assets/ideal_<채널>.png (클립 영상 필요)
#   그림만 다시: ... exp3v2c_ideal_test.py --pictures
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import train_final as tf          # import 때 테스트가 실험 3-b로 바뀌므로 아래에서 다시 정한다
import exp0v2b_test9 as x0
import exp1_preprocess as e1
import exp1v2_preprocess as x1
import exp2_features as e2
import exp3v2_user_features as x3
from exp2_features import NAMES

x0.TEST9["shoot"] = ["goale_217.6_222.6", "faletto_305.0_309.5", "progressive_547.0_550.5"]
x3.OUT = ROOT / "report" / "v2_exp3c_ideal_test"



def seed_check():
    """이상적인 슛 3개를 시드 0~9로 다시 학습한 모델이 각각 무엇으로 보는가."""
    W, test, tr, val, lab = tf.build()
    rows = []
    for seed in range(10):
        pr = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val], seed=seed)
        rows.append({p.stem: pr(W[p]) for p in test if p.parent.name == "shoot"})
    md = ["", "## 이상적인 슛 3개: 시드 0~9 예측 (롱킥 / 패스 / 슛)", "", "| 클립 | 슛으로 본 시드 수 | 슛 확률 평균 | 시드별 예측 |", "|---|---|---|---|"]
    for s in x0.TEST9["shoot"]:
        ps = [r[s] for r in rows]
        md.append(f"| {s} | {sum(q.argmax() == 2 for q in ps)}/10 | {np.mean([q[2] for q in ps]):.2f} | "
                  + ", ".join(NAMES[q.argmax()] for q in ps) + " |")
    with open(x3.OUT / "result.md", "a", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


def pictures():
    """보고서용: 이상적인 슛 3개의 차는 순간 프레임 + 시드 42 모델(x3.main과 같은 모델)의 예측·확률."""
    W, test, tr, val, lab = tf.build()
    pr = e2.train([W[p] for p in tr], [lab(p) for p in tr], [W[p] for p in val], [lab(p) for p in val])
    ko = {"longkick": "롱킥", "pass": "패스", "shoot": "슛"}
    font = lambda s: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", s)
    (ROOT / "report" / "final_report" / "assets").mkdir(parents=True, exist_ok=True)
    for p in test:
        if p.parent.name != "shoot":
            continue
        prob = pr(W[p]); q = NAMES[prob.argmax()]
        cap = cv2.VideoCapture(str(e1.CLIPS / "shoot" / f"{p.stem}.mp4"))
        cap.set(cv2.CAP_PROP_POS_MSEC, x1.KICK[p.stem] * 1000)
        ok, fr = cap.read()
        assert ok, p
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); im.thumbnail((520, 300))
        cell = Image.new("RGB", (520, 364), "black"); cell.paste(im, ((520 - im.width) // 2, (300 - im.height) // 2))
        d = ImageDraw.Draw(cell)
        d.rectangle([0, 300, 520, 364], fill=(31, 95, 69) if q == "shoot" else (160, 40, 40))
        d.text((12, 306), f"{'O' if q == 'shoot' else 'X'} 예측 {ko[q]} {prob.max():.0%}", font=font(26), fill="white")
        d.text((12, 338), f"정답 슛 · {p.stem.split('_')[0]} · 롱킥/패스/슛 {' / '.join(f'{x:.2f}' for x in prob)}", font=font(15), fill="white")
        cell.save(ROOT / "report" / "final_report" / "assets" / f"ideal_{p.stem.split('_')[0]}.png")
        print(p.stem, q, prob.round(2))


if __name__ == "__main__":
    if "--pictures" not in sys.argv:
        x3.main()
        seed_check()
    pictures()
