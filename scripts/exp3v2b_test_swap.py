# 실험 3 다시 (2026-12-20): 테스트 슛 2개를 바꾼다 (사용자 요청).
#   테스트로: mattbrooks_000.6_004.3, soccerfactorytv_116.0_120.5 / 학습 쪽으로: faletto_305.0_309.5, ayso_007.0_011.7
#   주의: soccerfactorytv_209.6_214.6(슛)은 학습 쪽에 남는다 → 같은 채널이 테스트와 학습에 같이 있다.
# 나머지(특징값 18개, 분할 방법, 학습, 채널 교차검증)는 exp3v2_user_features.py와 같다. 이전 파일은 고치지 않는다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp3v2b_test_swap.py
# 결과: report/v2_exp3b_test_swap/result.md
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp0v2b_test9 as x0
import exp3v2_user_features as x3

x0.TEST9["shoot"] = ["mattbrooks_000.6_004.3", "soccerfactorytv_116.0_120.5", "marinos_145.9_150.9"]
x3.OUT = ROOT / "report" / "v2_exp3b_test_swap"

if __name__ == "__main__":
    x3.main()
