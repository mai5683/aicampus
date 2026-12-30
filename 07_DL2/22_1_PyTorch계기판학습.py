"""
# 딥러닝 실습 : PyTorch 계기판 압력 회귀 모델 학습 및 저장

파일명 : `22_1_PyTorch계기판학습.py`

`data/gauges.npz`의 32×32 흑백 계기판 사진 600장(`X`, 픽셀 0~255)과 바늘이 가리키는 압력(`y`, 0~100 소수)으로 PyTorch CNN 회귀 모델을 학습하고, 모델·학습 기록·분할 데이터를 저장하세요. (`new_X`는 압력을 모르는 새 사진 4장입니다.)

[요구사항]
1. `data/gauges.npz`를 불러와 모양을 확인하고, 사진 5장을 압력 값과 함께 화면에 그리세요.
2. 사진을 CNN에 넣을 수 있게 준비하고, 학습 80% / 테스트 20%로 나누세요 (`random_state=42`).
3. 사진 1장을 받아 압력 값을 내보내는 CNN을 설계·학습하고, 에폭별 손실과 `R²`를 기록하세요.
4. 학습된 모델을 `models/22_gauge_torch.pt`로, 학습 기록을 `models/22_gauge_history.csv`로, 분할 데이터와 새 사진(`X_train`, `y_train`, `X_test`, `y_test`, `new_X`)을 `models/22_gauge_data.npz`로 저장하세요.

[도전 과제]
- 모델을 고쳐서 테스트 `MAE`를 2 아래로 줄여 보세요.

[추가 질문]
1. 손실을 `CrossEntropyLoss`로 쓰면 왜 안 될까요?
2. 이 모델에 온도계 사진을 넣으면 어떻게 될까요?
3. 사진을 좌우로 뒤집어 학습 자료를 두 배로 늘리려고 합니다(증강). 정답은 어떻게 해야 할까요?
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from torch import nn

# 시드 고정
torch.manual_seed(42)

# 하이퍼 파라미터
EPOCHS = 100
LEARNING_RATE = 0.01

# 데이터 불러오기
base_dir = Path(__file__).resolve().parent
data = np.load(base_dir / "data" / "gauges.npz")
print(f"npz key = {data.files}")

X = data["X"]
y = data["y"]
new_X = data["new_X"]
print("<데이터 상태 확인>")
print(f"X = {X.shape} , 타입 = {type(X)}")
print(f"y = {y.shape} , 타입 = {type(y)}")
print(f"new_X = {new_X.shape} , 타입 = {type(new_X)}")

# [요구사항]
# 1. `data/gauges.npz`를 불러와 모양을 확인하고, 사진 5장을 압력 값과 함께 화면에 그리세요.
# → matplotlib의 imshow()를 이용하여 출력 (Seaborn 라이브러리에는 없음)
fig, axes = plt.subplots(1, 5, figsize=(12, 3))

print(f"픽셀 최대값 = {np.max(X)} , 최소값 = {np.min(X)}")

for i in range(5):
    axes[i].imshow(X[i], cmap="gray")
    axes[i].set_title(f"{y[i]:.2f}")
    axes[i].axis("off")

plt.tight_layout()
plt.show()

# 2. 사진을 CNN에 넣을 수 있게 준비하고, 학습 80% / 테스트 20%로 나누세요 (`random_state=42`).
# 3. 사진 1장을 받아 압력 값을 내보내는 CNN을 설계·학습하고, 에폭별 손실과 `R²`를 기록하세요.
# 4. 학습된 모델을 `models/22_gauge_torch.pt`로, 학습 기록을 `models/22_gauge_history.csv`로, 분할 데이터와 새 사진(`X_train`, `y_train`, `X_test`, `y_test`, `new_X`)을 `models/22_gauge_data.npz`로 저장하세요.

# [도전 과제]
# - 모델을 고쳐서 테스트 `MAE`를 2 아래로 줄여 보세요.

# [추가 질문]
# 1. 손실을 `CrossEntropyLoss`로 쓰면 왜 안 될까요?
# 2. 이 모델에 온도계 사진을 넣으면 어떻게 될까요?
# 3. 사진을 좌우로 뒤집어 학습 자료를 두 배로 늘리려고 합니다(증강). 정답은 어떻게 해야 할까요?

