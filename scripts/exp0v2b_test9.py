# 2차 실험 0-b (2026-12-20): 테스트 클립을 클래스마다 3개(총 9개)로 늘리고,
# 과제 2의 후처리(p1_4: 좌우 뒤바뀜 → 튄 값 중앙값 → Savitzky-Golay → 뼈 길이 고정 → p1_2 높이 보정)를 켠 것과 끈 것을 비교한다.
# 수업 코드(p2, p3)와 이전 실험 파일은 고치지 않고 함수만 부른다. 좌표 파일도 옮기지 않는다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp0v2b_test9.py
# 결과: report/v2_exp0b_test9/result.md, 조건별 키포인트·데이터셋·모델은 data/exp0v2b/<조건>/
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp1_preprocess as e1
from p1_4_extra_post_processing import _check_fix_lr_swaps, extra_post_process

# 기존 3개 + 클래스마다 2개. 학습 쪽에 같은 채널이 남지 않도록 클립이 하나뿐인 채널에서 골랐다
TEST9 = {
    "longkick": ["passguide_620.6_623.3", "op1gk_122.85_126.2", "vinnythegk_207.0_212.3"],
    "pass": ["pespecialist_156.4_158.0", "chukjeongwon_436.5_441.5", "noemie_013.0_017.4"],
    "shoot": ["faletto_305.0_309.5", "ayso_007.0_011.7", "marinos_145.9_150.9"],
}
OUT = ROOT / "report" / "v2_exp0b_test9"
e1.OUT = ROOT / "data" / "exp0v2b"
NAMES = ["longkick", "pass", "shoot"]


def load_all():
    """{경로: 원본 좌표}. 테스트 9개는 e1.TEST 아래 경로로 바꿔 둔다: e1 함수들이 이 경로로 테스트를 가려낸다."""
    test = {s for v in TEST9.values() for s in v}
    data = {}
    for p in sorted(e1.RAW.glob("*/*.npz")) + sorted(e1.TEST.glob("*/*.npz")):
        key = e1.TEST / p.parent.name / p.name if p.stem in test else e1.RAW / p.parent.name / p.name
        data[key] = e1.p4.load_raw_keypoints(p).astype(float)
    got = Counter(p.parent.name for p in data if e1.TEST in p.parents)
    assert got == {c: 3 for c in NAMES}, got   # 이름 오타 방지
    return data


def run(name, data):
    rows = e1.run_like_baseline(name, data)
    acc, conf = e1.channel_cv(data)
    return rows, acc, conf


def main():
    _check_fix_lr_swaps()
    raw = load_all()
    post = {p: extra_post_process(m)[0] for p, m in raw.items()}
    assert all(post[p].shape == raw[p].shape and np.isfinite(post[p]).all() for p in raw)
    results = {"원본 (수업 코드 그대로)": run("raw", raw), "과제 2 후처리": run("post", post)}

    trainval = [p for p in raw if e1.TEST not in p.parents]
    count = Counter(p.parent.name for p in trainval)
    md = ["# 2차 실험 0-b 결과 (자동 생성)", "",
          f"- 학습·검증 {len(trainval)}개 ({', '.join(f'{c} {count[c]}' for c in NAMES)}), "
          f"채널 {len({p.stem.split('_')[0] for p in trainval})}개, 테스트 9개 (클래스마다 3개)",
          f"- 찍기 기준 (가장 많은 클래스만 말하기): {max(count.values()) / len(trainval):.0%}", "",
          "| 조건 | 테스트 | 검증 | 학습 | 채널 교차검증 (5시드) |", "|---|---|---|---|---|"]
    for cond, (rows, acc, _) in results.items():
        score = {s: f"{sum(r[2] == r[3] for r in rows if r[0] == s)}/{sum(r[0] == s for r in rows)}" for s in ("test", "val", "train")}
        md.append(f"| {cond} | {score['test']} | {score['val']} | {score['train']} | "
                  f"{np.mean(acc):.0%} ({', '.join(f'{a:.0%}' for a in acc)}) |")
    md += ["", "## 테스트 클립 (확률 순서 롱킥 / 패스 / 슛)", "", "| 클립 | 정답 | " + " | ".join(results) + " |", "|---|---|---|---|"]
    by = {cond: {r[1]: r for r in rows if r[0] == "test"} for cond, (rows, _, _) in results.items()}
    for c in NAMES:
        for s in TEST9[c]:
            cells = [f"{by[k][s][3]} {'✅' if by[k][s][3] == c else '❌'} ({' / '.join(f'{x:.2f}' for x in by[k][s][4])})" for k in results]
            md.append(f"| {s} | {c} | " + " | ".join(cells) + " |")
    for cond, (_, _, conf) in results.items():
        md += ["", f"## 채널 교차검증 혼동표: {cond} (행 = 정답, 5시드 합계)", "",
               "| 정답 \\ 예측 | longkick | pass | shoot |", "|---|---|---|---|"]
        md += [f"| {c} ({conf[i].sum()}) | " + " | ".join(map(str, conf[i])) + " |" for i, c in enumerate(NAMES)]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "result.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
