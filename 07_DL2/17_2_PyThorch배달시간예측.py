"""
# 딥러닝 실습 : 저장된 배달 시간 모델 분석·평가·예측·시각화 (PyTorch)

파일명 : `17_2_PyTorch배달시간예측.py`

`17_1_PyTorch배달시간학습.py`에서 저장한 모델(`models/17_delivery_torch.pt`), 데이터(`models/17_delivery_data.npz`), 학습 기록(`models/17_delivery_history.csv`)을 불러와 분석·평가·예측·시각화를 진행하세요.

[요구사항]
1. `models/17_delivery_torch.pt` 모델을 불러와 가중치(`w1`, `w2`, `w3`)와 편향(`b`)을 출력하세요.
2. `models/17_delivery_data.npz`의 테스트 데이터로 성능(`MSE`, `MAE`, `R²`)을 평가하고, `new_X` 2건의 배달 시간을 예측해 표(`DataFrame`)로 출력하세요.
3. `models/17_delivery_history.csv`로 에폭별 학습·테스트 손실과 `R²` 변화 그래프를 그려 `outputs/17_delivery_learning.png`로 저장하고 화면에 표시하세요.

[추가 질문]
1. 배달 시간을 가장 많이 늘리는 특징은 무엇이며, 1 늘어날 때 약 몇 분씩 늘어나나요?
2. 학습 손실과 테스트 손실 곡선이 거의 비슷하게 내려간다면 어떤 상태라고 해석할 수 있나요?
"""

from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from matplotlib.ticker import ScalarFormatter
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from torchinfo import summary

models_dir = Path(__file__).resolve().parent / "models"
model_path = models_dir / "17_delivery_torch.pt"
history_path = models_dir / "17_delivery_history.csv"
data_path = models_dir / "17_delivery_data.npz"

# 안전 장치
if not model_path.is_file():
    raise SystemExit("모델 정보가 없습니다")
if not history_path.is_file():
    raise SystemExit("학습이력 정보가 없습니다")
if not data_path.is_file():
    raise SystemExit("데이터 정보가 없습니다")

# 모델 가중치를 불러와서 동일한 모델을 재구성 (≠ 모델 불러오기)
model = nn.Linear(3, 1) # 동일한 모델 준비
model.load_state_dict(torch.load(model_path, weights_only=True)) # 가중치 덮어쓰기
# 자 지금부터는 학습이 아니라 평가모드야!
# - 표준화는 현재까지 진행한 내용으로 진행하며 변경 OFF
# - 은닉층 처리(Dropout)가 나오기 시작하면 해당 기능 OFF
model.eval()

# 학습이력
df_history = pd.read_csv(history_path, encoding="utf-8-sig")

# 데이터
npz_data = np.load(data_path)
# X_test = npz_data["X_test"] # 이렇게 꺼내면 ndarray
X_test = torch.tensor(npz_data["X_test"], dtype=torch.float32) # tensor 형태
y_test = torch.tensor(npz_data["y_test"], dtype=torch.float32)
print(f"테스트 데이터 : X = {X_test.shape} , y = {y_test.shape}")

# [요구사항]
# 1. `models/17_delivery_torch.pt` 모델을 불러와 가중치(`w1`, `w2`, `w3`)와 편향(`b`)을 출력하세요.
# summary(model, input_size=(1, 3))
print("<모델 학습 정보>")
print(f"w1 = {model.weight[0, 0].item():.4f}")
print(f"w2 = {model.weight[0, 1].item():.4f}")
print(f"w3 = {model.weight[0, 2].item():.4f}")
print(f"b = {model.bias[0].item():.4f}")

# 2. `models/17_delivery_data.npz`의 테스트 데이터로 성능(`MSE`, `MAE`, `R²`)을 평가하고,
#   `new_X` 2건의 배달 시간을 예측해 표(`DataFrame`)로 출력하세요.
#   성능 평가 시 두 가지를 신경써야함
#   (1) model.eval()로 평가모드 전환
#   (2) with torch.no_grad()로 불필요한 계산을 방지
with torch.no_grad():
    test_preds = model(X_test)

print(f"예측 형태 = {test_preds.shape}")
print(f"데이터 형태 = {type(test_preds)}")

# test_MAE = mean_absolute_error(y_test, test_preds) # 2차원이라 운좋아야 가능
test_MAE = mean_absolute_error(y_test.numpy().flatten(), test_preds.numpy().flatten()) # 1차원끼리 계산
test_MSE = mean_squared_error(y_test.numpy().flatten(), test_preds.numpy().flatten())
test_R2 = r2_score(y_test.numpy().flatten(), test_preds.numpy().flatten())

print()
print("<테스트 데이터 평가지표>")
print(f"MAE : {test_MAE:.4f}")
print(f"MSE : {test_MSE:.4f}")
print(f"R² : {test_R2:.4f}")

# 예측 대상 2건: [거리(km), 주문 개수, 신호등 개수]
new_X = torch.tensor([
    [3.5, 2, 4],
    [6.5, 1, 7],
], dtype=torch.float32)

with torch.no_grad():
    new_preds = model(new_X).numpy().flatten()

new_X_np = new_X.numpy() # new_X를 numpy로 변환
df_result = pd.DataFrame({
    "거리" : new_X_np[:, 0],
    "주문개수" : new_X_np[:, 1].astype(int),
    "신호등개수" : new_X_np[:, 2].astype(int),
    "예상시간" : new_preds
})

print("<신규 주문 예측 결과>")
print(df_result.to_string(index=False, formatters={"예상시간": "{:.2f}".format}))

# 3. `models/17_delivery_history.csv`로 에폭별 학습·테스트 손실과 `R²` 변화 그래프를 그려 `outputs/17_delivery_learning.png`로 저장하고 화면에 표시하세요.
import matplotlib.pyplot as plt
import seaborn as sns
np.set_printoptions(suppress=True) # 과학적 표기법 미사용 (e+01)

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae Taom",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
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

print(df_history)

# 서브플롯 생성
fig, axes = plt.subplots(1, 2, figsize=(11,5))

# (좌) 손실 변화
sns.lineplot(data=df_history, x="epoch", y="train_loss", ax=axes[0], color="blue")
sns.lineplot(data=df_history, x="epoch", y="val_loss", ax=axes[0], color="red")
axes[0].set_title("손실 변화")
axes[0].set_xlabel("반복 횟수 (Epoch)")
axes[0].set_ylabel("손실 (Loss)")
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
axes[0].set_xscale("log")
axes[0].set_xticks([1, 10, 100, 1000, 2000])
axes[0].xaxis.set_major_formatter(ScalarFormatter())

# (우) R² 변화
sns.lineplot(data=df_history, x="epoch", y="train_r2", ax=axes[1], color="blue")
sns.lineplot(data=df_history, x="epoch", y="val_r2", ax=axes[1], color="red")
axes[1].set_title("R² 변화")
axes[1].set_xlabel("반복 횟수 (Epoch)")
axes[1].set_ylabel("설명력 (R²)")
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
axes[1].set_xscale("log")
axes[1].set_xticks([1, 10, 100, 1000, 2000])
axes[1].xaxis.set_major_formatter(ScalarFormatter())

axes[1].axhline(y=1, color="gray", linestyle="--", label="설명력 100% 지점")
axes[1].legend()

plt.tight_layout()
plt.show()

# [추가 질문]
# 1. 배달 시간을 가장 많이 늘리는 특징은 무엇이며, 1 늘어날 때 약 몇 분씩 늘어나나요?
# 2. 학습 손실과 테스트 손실 곡선이 거의 비슷하게 내려간다면 어떤 상태라고 해석할 수 있나요?


