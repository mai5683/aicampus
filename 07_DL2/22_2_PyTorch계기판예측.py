"""
# 딥러닝 실습 : 저장된 계기판 압력 모델 평가·시각화·예측 (PyTorch)

파일명 : `22_2_PyTorch계기판예측.py`

`22_1_PyTorch계기판학습.py`에서 저장한 모델(`models/22_gauge_torch.pt`), 학습 기록(`models/22_gauge_history.csv`), 분할 데이터(`models/22_gauge_data.npz`)를 불러와 성능 평가·그래프 저장·신규 계기판 판정을 진행하세요.

[요구사항]
1. `models/22_gauge_torch.pt` 모델과 `models/22_gauge_data.npz`의 테스트 데이터로
    평균 오차(`MAE`)와 `R²`를 구하세요. (목표 : `MAE` 3 이하)
2. `models/22_gauge_history.csv`와 테스트 예측 결과로 손실 변화와
    "실제 압력 - 예측 압력" 비교 그래프를 그려 `outputs/22_gauge_result.png`로 저장하세요.
3. `new_X` 새 사진 4장의 압력을 예측하고, 80 이상이면 `"위험"`, 아니면 `"정상"`을 출력하세요.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import torch
from matplotlib.ticker import ScalarFormatter
from sklearn.metrics import mean_absolute_error, r2_score
from torch import nn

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

base_dir = Path(__file__).resolve().parent
model_path = base_dir / "models" / "22_gauge_torch.pt"
history_path = base_dir / "models" / "22_gauge_history.csv"
data_path = base_dir / "models" / "22_gauge_data.npz"

if not model_path.is_file() or not history_path.is_file() or not data_path.is_file():
    raise SystemExit("먼저 22_1_PyTorch계기판학습.py를 실행해 모델과 데이터를 저장해 주세요.")

# 저장된 데이터들 (모델, 기록, 데이터) 불러오기
model = nn.Sequential(
    nn.Conv2d(1, 16, 3, padding=1),    # model[0]
    nn.ReLU(),                                                      # model[1]
    nn.MaxPool2d(2),                                                # model[2]
    nn.Flatten(),                                                   # model[3]
    nn.Linear(16 * 16 * 16 , 16 * 16),                              # model[4]
    nn.ReLU(),                                                      # model[5]
    nn.Linear(16 * 16 , 16),                              # model[6]
    nn.ReLU(),                                                      # model[7]
    nn.Linear(16 , 1)                            # model[8]
)
model.load_state_dict(torch.load(model_path, weights_only=True)) # 가중치 복원
model.eval()

df_history = pd.read_csv(history_path, encoding="utf-8-sig")

npz_data = np.load(data_path)
X_test = torch.tensor(npz_data["X_test"], dtype=torch.float32)
y_test = torch.tensor(npz_data["y_test"], dtype=torch.float32)
new_X = torch.tensor(npz_data["new_X"], dtype=torch.float32)

# 테스트 예측 후 지표 출력 (MAE, R²)
with torch.no_grad():
    test_pred = model(X_test)

print(f"y_test = {y_test.shape}, test_pred = {test_pred.shape}")

# test_MAE = mean_absolute_error(y_test.numpy().flatten(), test_pred.numpy().flatten())
test_MAE = mean_absolute_error(y_test, test_pred)
print(f"테스트 MAE = {test_MAE:.4f}")
# test_r2 = r2_score(y_test.numpy().flatten(), test_pred.numpy().flatten())
test_r2 = r2_score(y_test, test_pred)
print(f"테스트 R² = {test_r2}")

# 그래프 저장 및 출력 (좌=손실, 우=실제-예측)

fig, axes = plt.subplots(1, 2, figsize=(11,5))

sns.lineplot(data=df_history, x="epoch", y="train_loss", color="blue", ax=axes[0], label="학습 손실")
sns.lineplot(data=df_history, x="epoch", y="test_loss", color="red", ax=axes[0], label="테스트 손실")
axes[0].set_title("손실 변화")
axes[0].set_xlabel("반복 횟수(Epoch)")
axes[0].set_ylabel("손실 (MSE)")
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
axes[0].set_xscale("log")
axes[0].set_xticks([1, 10, 100, 300])
axes[0].xaxis.set_major_formatter(ScalarFormatter())

sns.scatterplot(x=y_test.numpy().flatten(), y=test_pred.numpy().flatten(), color="blue", ax=axes[1])
axes[1].plot([0,100], [0,100], color="red", linestyle="--")
axes[1].set_title("실제 압력과 예측 압력")
axes[1].set_xlabel("실제 압력")
axes[1].set_ylabel("예측 압력")
axes[1].set_xlim(0, 100)
axes[1].set_ylim(0, 100)

plot_path = base_dir / "outputs" / "22_gauge_result.png"
plt.savefig(plot_path)
plt.tight_layout()
plt.show()

# new_X 예측
with torch.no_grad():
    new_pred = model(new_X)

# print(new_pred.numpy())
df_result = pd.DataFrame({
    "number" : range(1, len(new_X)+1),
    "gauge" : new_pred.numpy().flatten()
})
print("<예측 결과>")
print(df_result.to_string(index=False, formatters={"gauge":"{:.2f}".format}))


