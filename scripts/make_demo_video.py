# 데모 영상 (2026-12-21): 저장한 최종 모델(checkpoints/final_exp3b.pth)로 테스트 9개(학습·검증에 쓰지 않은 클립)를 예측하고,
# 클립을 0.5배속으로 이어 붙여 영상 위에 예측 라벨·확신도·정답·맞음/틀림을 표시한 MP4를 만든다.
# 가이드라인: 1~3분, 처음 보는 입력, 예측 라벨 표시, 모든 클래스, 틀린 장면 포함, 모델 설명 없음 (처음에 클래스 이름만).
# 클립 영상(data/source/clips, 저장소에 없음)이 필요하다. 없으면 data/source/cut_sheet_clips.py로 받는다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\make_demo_video.py   → data/demo/demo_video.mp4
import sys
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import train_final as tf
import exp0v2b_test9 as x0
import exp1_preprocess as e1
from exp2_features import NAMES

OUT = ROOT / "data" / "demo" / "demo_video.mp4"
W, H, FPS, SLOW = 1280, 720, 30, 0.5                  # 출력 크기·fps, 재생 속도 (0.5 = 반속)
KO = {"longkick": "롱킥", "pass": "패스", "shoot": "슛"}
COL = {"longkick": (230, 126, 34), "pass": (73, 160, 154), "shoot": (0, 108, 184)}
GOOD, BAD = (42, 157, 111), (217, 83, 79)
font = lambda s: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", s)


def overlay(true, prob):
    """클립 하나에 쓰는 표시 (RGBA): 왼쪽 위에 예측·확신도·정답, 그 아래 세 클래스 확률 막대."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pred = NAMES[int(prob.argmax())]
    ok = pred == true
    d.rounded_rectangle([20, 20, 470, 262], 14, fill=(0, 0, 0, 170))
    d.text((40, 30), f"예측  {KO[pred]}", font=font(46), fill=COL[pred] + (255,))
    d.text((300, 44), f"{prob.max():.0%}", font=font(32), fill="white")
    d.rounded_rectangle([40, 96, 450, 136], 8, fill=(GOOD if ok else BAD) + (255,))
    d.text((52, 100), f"{'O 맞음' if ok else 'X 틀림'}   ·   정답 {KO[true]}", font=font(24), fill="white")
    for i, (n, x) in enumerate(zip(NAMES, prob)):
        y = 152 + i * 36
        d.text((40, y), KO[n], font=font(22), fill="white")
        d.rectangle([110, y + 6, 110 + 300, y + 26], fill=(255, 255, 255, 50))
        d.rectangle([110, y + 6, 110 + int(300 * x), y + 26], fill=COL[n] + (255,))
        d.text((418, y), f"{x:.2f}", font=font(20), fill="white")
    return im


def fit(frame):
    """영상 프레임을 W×H 검은 바탕 가운데에 비율 유지로 넣는다."""
    h, w = frame.shape[:2]
    s = min(W / w, H / h)
    fr = cv2.resize(frame, (round(w * s), round(h * s)))
    out = np.zeros((H, W, 3), np.uint8)
    y, x = (H - fr.shape[0]) // 2, (W - fr.shape[1]) // 2
    out[y:y + fr.shape[0], x:x + fr.shape[1]] = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
    return out


def title():
    im = Image.new("RGB", (W, H), (20, 30, 40))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 260), "킥 동작 분류", font=font(64), fill="white", anchor="mm")
    for i, n in enumerate(NAMES):
        d.text((W // 2 + (i - 1) * 220, 380), KO[n], font=font(56), fill=COL[n], anchor="mm")
    d.text((W // 2, 480), "처음 보는 테스트 영상 9개 · 0.5배속", font=font(28), fill=(200, 210, 220), anchor="mm")
    return np.asarray(im)


def main():
    Wn, test, *_ = tf.build()
    predict = tf.load()
    by = {p.stem: p for p in test}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio_ffmpeg.write_frames(str(OUT), (W, H), fps=FPS, codec="libx264", pix_fmt_out="yuv420p", quality=8)
    writer.send(None)
    n = 0
    for _ in range(3 * FPS):                                  # 처음 3초: 클래스 이름
        writer.send(title()); n += 1
    for c in NAMES:
        for s in x0.TEST9[c]:
            p = by[s]
            prob = predict(Wn[p])
            cap = cv2.VideoCapture(str(next(e1.CLIPS.glob(f"*/{s}.mp4"))))
            src_fps, frames = cap.get(cv2.CAP_PROP_FPS), []
            while True:
                ok, fr = cap.read()
                if not ok:
                    break
                frames.append(fr)
            assert frames, s
            ov = overlay(c, prob)
            for i in range(int(len(frames) / src_fps / SLOW * FPS)):   # 출력 i번째 프레임 = 원본 i/FPS*SLOW 초
                bg = Image.fromarray(fit(frames[min(int(i / FPS * SLOW * src_fps), len(frames) - 1)]))
                bg.paste(ov, (0, 0), ov)
                writer.send(np.asarray(bg)); n += 1
            print(f"{s:32s} 정답 {c:8s} 예측 {NAMES[prob.argmax()]:8s} ({' / '.join(f'{x:.2f}' for x in prob)})")
    writer.close()
    assert 60 <= n / FPS <= 180, f"영상 길이 {n / FPS:.0f}초 (1~3분이어야 함)"
    print(f"저장: {OUT} ({n / FPS:.0f}초)")


if __name__ == "__main__":
    main()
