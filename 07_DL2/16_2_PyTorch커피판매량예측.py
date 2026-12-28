"""
07_DL/03_2_커피판매량예측.py을 PyTorch 버전으로 바꿔서 푸세요.
"""

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from pathlib import Path

from matplotlib.ticker import ScalarFormatter
from torchinfo import summary

# 1. `models/16_coffee.pt` 모델을 불러오고 구조를 확인하세요.
# - pt모델에는 모델 전체가 아니라 가중치가 담겨 있다.
# - 모델을 생성하고 가중치를 덮어 씌우는 개념으로 진행
model_path = Path(__file__).resolve().parent / "models" / "16_coffee.pt"

model = nn.Linear(2, 1)    # 동일한 모델 생성
state_dict = torch.load(model_path, weights_only=True)  # 보안상 외부 코드 실행을 원천 차단
model.load_state_dict(state_dict)   # 가중치를 덮어 씌우는 코드

# keras의 summary() 효과를 내는 방법
# 1. 파라미터수를 직접 카운트하는 방법
print("<모델 불러오기 완료>")
print(model)

total_params = 0
for param in model.parameters():    # 모델 파라미터를 순회하면서
    print(f"파라미터 수 = {param.numel()}")
    total_params += param.numel()   # 요소(element)의 수(number)
print(f"총 파라미터 수 = {total_params}")

# 2. 라이브러리(torchinfo) 사용
#   python -m pip install torchinfo

# 처음 데이터가 몇 개인지 모르기 때문에 배치크기와 특징수를 알려줘야 나머지 구조를 알아냄.
# (더미데이터를 하나 보내서 파악)

# summary(model)    # 정보를 모르므로 총 파라미터만 나옴
summary(model, input_size=(1, 2))   # 배치없음(1), 특징(2)

# 2. 불러온 모델의 가중치(`w1`: 기온, `w2`: 할인율)와 편향(`b`)을 꺼내 출력하세요.
print(f"기온 가중치 = {model.weight[0, 0].item():.4f}")
print(f"할인율 가중치 = {model.weight[0, 1].item():.4f}")
print(f"편향 = {model.bias[0].item():.4f}")

# 3. `new_X` 2건의 예상 판매량을 예측해 출력하세요.
new_X = torch.tensor([
    [22,  5],
    [28, 15],
], dtype=torch.float32)

with torch.no_grad():   #PyTorch의 예측 영역 (기울기 작업 x)
    new_preds = model(new_X).numpy().flatten()

df_result = pd.DataFrame(new_X, columns=["기온", "할인율"])
df_result["예측 판매량"] = new_preds
print("<예측 결과>")
print(df_result, "\n")

# 차트 출력
history_path = Path(__file__).resolve().parent / "models" / "16_coffee_history.csv"
df_history = pd.read_csv(history_path, encoding="utf-8-sig")

import matplotlib.pyplot as plt
import seaborn as sns
np.set_printoptions(suppress=True) # 과학적 표기법 미사용 (e+01)

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.labelweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.2,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.figsize": (7, 6),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

fig, axes = plt.subplots(1, 2, figsize=(11, 5))

sns.lineplot(
    data=df_history, x="epoch", y="loss", ax=axes[0]
)

axes[0].set_title("커피 판매량 손실 변화")
axes[0].set_xlabel("반복 횟수 (Epoch)")
axes[0].set_ylabel("손실 (Loss)")
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
axes[0].set_xscale("log")
axes[0].set_xticks([1, 10, 100, 1000])
axes[0].xaxis.set_major_formatter(ScalarFormatter())

sns.lineplot(
    data=df_history, x="epoch", y="loss", ax=axes[0]
)

axes[1].set_title("커피 판매량 손실 변화")
axes[1].set_xlabel("반복 횟수 (Epoch)")
axes[1].set_ylabel("손실 (Loss)")
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
axes[1].set_xscale("log")
axes[1].set_xticks([1, 10, 100, 1000])
axes[1].xaxis.set_major_formatter(ScalarFormatter())

plt.tight_layout()
plt.show()



