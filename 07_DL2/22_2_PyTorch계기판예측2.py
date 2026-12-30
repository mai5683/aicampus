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

npz_data = np.load(data_path)
X_test = torch.tensor(npz_data["X_test"], dtype=torch.float32)
y_test = torch.tensor(npz_data["y_test"], dtype=torch.float32)
new_X = torch.tensor(npz_data["new_X"], dtype=torch.float32)


idx = 5 # 내가 보고 싶은 이미지의 인덱스

# image = X_test[idx] # 모델에서 요구하는 형태가 아님... (1, 32, 32)
# print(f"image shape = {image.shape}")

image = X_test[idx:idx+1] # 모델에서 요구하는 형태! (N, 1, 32, 32)
# print(f"image shape = {image.shape}")

with torch.no_grad():
    conv_out = model[0](image)      # Conv2d (model[0]) 통과
    relu_out = model[1](conv_out)   # ReLU (model[1]) 통과
    pool_out = model[2](relu_out)   # MaxPool2d (model[2]) 통과

print("<이미지의 변화>")
print(f"최초 상태 = {image.shape}")
print(f"Conv2d를 지나면 = {conv_out.shape}")
print(f"ReLU를 지나면 = {relu_out.shape}")
print(f"MaxPool2d를 지나면 = {pool_out.shape}")

# 서브플롯을 이용해서 cnn의 과정을 시각화
fig, axes = plt.subplots(4, 4, figsize=(10,8))

for count in range(16):
    axes.flat[count].imshow(conv_out[0, count], cmap="gray")
    axes.flat[count].axis("off")

plt.suptitle("CNN 통과 후 이미지 상태")

output_dir = base_dir / "outputs"
plt.savefig(output_dir / "22_gauge_layer1.png")
plt.tight_layout()
plt.show()

# 서브플롯을 이용해서 maxpooling의 과정을 시각화
fig, axes = plt.subplots(4, 4, figsize=(10,8))

for count in range(16):
    axes.flat[count].imshow(pool_out[0, count], cmap="gray")
    axes.flat[count].axis("off")

plt.suptitle("MaxPooling 통과 후 이미지 상태")

output_dir = base_dir / "outputs"
plt.savefig(output_dir / "22_gauge_layer2.png")
plt.tight_layout()
plt.show()



