# 실험 4 (2026-12-20): 모델만 MLP → 1D CNN으로 바꾼다 (사용자 요청).
#   CNN 구조는 exp6_cnn.ActionCNN 그대로: 합성곱 2층(채널 64, 창 5프레임) → 시간 축 최댓값 → 3클래스.
#   나머지(특징값 18개, 테스트 9개 = 실험 3 다시 돌린 것과 같음, 분할, 표준화, 학습 설정, 채널 교차검증)는 exp3v2b_test_swap.py와 같다.
# 실행 (final_project 폴더): .venv\Scripts\python.exe scripts\exp4v2_cnn.py
# 결과: report/v2_exp4_cnn/result.md
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import exp3v2b_test_swap  # noqa: F401  테스트 슛 바꾸기 (mattbrooks, soccerfactorytv, marinos)
import exp3v2_user_features as x3
import exp2_features as e2
from exp6_cnn import ActionCNN

# e2.train()은 p3.ActionMLP(input_size=30 × 특징값 수)를 만든다 → 같은 자리에 CNN을 넣는다. 입력은 (N, 30, 18) 그대로.
e2.p3.ActionMLP = lambda input_size, num_classes: ActionCNN(in_ch=input_size // e2.SEQ, num_classes=num_classes)
x3.OUT = ROOT / "report" / "v2_exp4_cnn"

if __name__ == "__main__":
    assert e2.p3.ActionMLP(input_size=e2.SEQ * 18, num_classes=3)(torch.zeros(2, e2.SEQ, 18)).shape == (2, 3)
    x3.main()
    f = x3.OUT / "result.md"
    f.write_text(f.read_text(encoding="utf-8").replace("# 실험 3 결과", "# 실험 4 결과 (CNN)")
                 .replace("| 킥 특징값 10 + 사용자 정의 8 |", "| 1D CNN (특징값 18개) |"), encoding="utf-8")
