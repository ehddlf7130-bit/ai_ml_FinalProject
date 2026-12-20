# 실험 1 (2026-12-20): 실험 0의 과제 2 후처리 좌표에 전처리를 더한다. 사용자 지정 순서:
#   30fps로 맞추기 → 시간 맞추기(슬로모션을 실제 속도로) → 차는 순간 앞뒤 1.5초(45프레임)만 남기기 → 각도 맞추기
#   차는 발 뒤집기(좌우 맞추기)는 하지 않는다 (사용자 지시).
# 테스트 9개, 분할, 모델, 학습, 채널 교차검증은 실험 0과 같다 (exp0v2b_test9의 함수를 그대로 쓴다).
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp1v2_preprocess.py
# 결과: report/v2_exp1_preprocess/result.md, 키포인트·데이터셋·모델은 data/exp1v2/post_pre/
import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1
import exp0v2b_test9 as x0
from p1_4_extra_post_processing import extra_post_process

OUT = ROOT / "report" / "v2_exp1_preprocess"
e1.OUT = ROOT / "data" / "exp1v2"

# 공에 발이 닿는 시각(클립 시작부터 초). 0.067초 간격 프레임을 보고 적었다 (2026-12-20).
# 나머지 16개는 e1.KICK에 이미 있는 값을 쓴다.
KICK_NEW = {
    "acceleratefootball_242.5_246.8": 2.47, "acceleratefootball_252.0_257.0": 4.00, "alexramos_054.5_059.8": 3.17,
    "alexramos_131.0_136.5": 3.75, "conorokeefe_240.5_246.0": 2.97, "conorokeefe_501.3_506.8": 4.87,
    "hlumelogk_156.9_201.0": 2.98, "kitlab_005.0_010.0": 1.20, "lvgk_324.5_329.1": 1.33, "unisport_051.0_056.0": 4.12,
    "vinnythegk_207.0_212.3": 3.80,
    "chukjeongwon_436.5_441.5": 3.25, "glosemeyer85_012.5_018.0": 3.57,
    "jerseymikes_056.2_101.3": 2.15,   # 발과 공이 화면 밖이라 다리를 휘두른 시각으로 어림
    "lmfussball_005.0_006.6": 0.33, "lmfussball_009.9_011.5": 0.45, "lmfussball_032.4_033.9": 0.45,
    "saitv_322.3_323.9": 0.58, "saitv_357.4_358.8": 0.52, "soccertutorial_024.0_028.5": 3.02, "yeongin_128.9_130.5": 0.73,
    "7mlc_056.4_100.6": 1.08, "7mlc_337.7_341.7": 1.37, "7mlc_411.4_415.8": 1.68, "9kang_314.0_318.4": 1.03,
    "marinos_145.9_150.9": 1.42, "nextmotivation_609.5_614.3": 2.82,
    "soccerfactorytv_116.0_120.5": 1.75, "soccerfactorytv_209.6_214.6": 3.22,
}
KICK = {**{k: v[0] for k, v in e1.KICK.items()}, **KICK_NEW}
# 클립 영상의 fps: cv2.VideoCapture(mp4).get(CAP_PROP_FPS) 값을 그대로 저장한 것 (영상은 저장소에 올리지 않음)
CLIP_FPS = json.loads((ROOT / "data/source/clip_fps.json").read_text(encoding="utf-8"))


def preprocess(stem, motion):
    """(T,33,3) 후처리 좌표 → (45,33,3). 순서: 30fps → 슬로모션 배속 → 차는 순간 1.5초 자르기 → 각도 맞추기."""
    npz = next(p for d in (e1.RAW, e1.TEST) for p in d.glob(f"*/{stem}.npz"))
    frames = np.load(npz, allow_pickle=True)["data"][::33, 0].astype(float)   # 사람이 잡힌 영상 프레임 번호
    fps = CLIP_FPS[stem]                             # 영상 fps (영상 없이 키포인트만으로 재현하도록 json에 저장, 2026-12-21)
    slow = e1.SLOW.get(stem, 1)                      # 슬로모션이면 fps를 배율만큼 올린 것처럼 = 빨리 감기
    m, t = e1.to_30fps(motion, frames, fps * slow)
    k = int(np.abs(t - KICK[stem] / slow).argmin())
    if len(m) < e1.CROP:
        # shortcut: 1.5초보다 짧은 클립(saitv_357, 1.4초)은 마지막 자세를 반복해 채운다. 짧은 클립이 늘면 자르는 길이를 줄인다
        m = np.concatenate([m, np.repeat(m[-1:], e1.CROP - len(m), 0)])
    m, k = e1.crop_kick(m, k)
    return e1.align_view(m, k, 15)                   # 차는 순간 ±0.5초의 엉덩이 선을 +x로


def main():
    e1.self_check()
    raw = x0.load_all()
    assert set(p.stem for p in raw) <= set(KICK), set(p.stem for p in raw) - set(KICK)
    pre = {p: preprocess(p.stem, extra_post_process(m)[0]) for p, m in raw.items()}
    assert all(m.shape == (e1.CROP, 33, 3) and np.isfinite(m).all() for m in pre.values())
    rows, acc, conf = x0.run("post_pre", pre)

    trainval = [p for p in raw if e1.TEST not in p.parents]
    count = Counter(p.parent.name for p in trainval)
    score = {s: f"{sum(r[2] == r[3] for r in rows if r[0] == s)}/{sum(r[0] == s for r in rows)}" for s in ("test", "val", "train")}
    md = ["# 실험 1 결과 (자동 생성)", "",
          f"- 학습·검증 {len(trainval)}개 ({', '.join(f'{c} {count[c]}' for c in x0.NAMES)}), 테스트 9개. "
          f"찍기 기준 {max(count.values()) / len(trainval):.0%}",
          f"- 클립 하나 = 45프레임 → 30프레임 조각 {len(range(0, e1.CROP - 30 + 1, 15))}개 (수업 코드 간격 15 그대로)", "",
          "| 조건 | 테스트 | 검증 | 학습 | 채널 교차검증 (5시드) |", "|---|---|---|---|---|",
          f"| 후처리 + 전처리 | {score['test']} | {score['val']} | {score['train']} | "
          f"{np.mean(acc):.0%} ({', '.join(f'{a:.0%}' for a in acc)}) |",
          "", "## 테스트 클립 (확률 순서 롱킥 / 패스 / 슛)", "", "| 클립 | 정답 | 예측 |", "|---|---|---|"]
    by = {r[1]: r for r in rows if r[0] == "test"}
    for c in x0.NAMES:
        for s in x0.TEST9[c]:
            r = by[s]
            md.append(f"| {s} | {c} | {r[3]} {'✅' if r[3] == c else '❌'} ({' / '.join(f'{x:.2f}' for x in r[4])}) |")
    md += ["", "## 채널 교차검증 혼동표 (행 = 정답, 5시드 합계)", "", "| 정답 \\ 예측 | longkick | pass | shoot |", "|---|---|---|---|"]
    md += [f"| {c} ({conf[i].sum()}) | " + " | ".join(map(str, conf[i])) + " |" for i, c in enumerate(x0.NAMES)]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "result.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
