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
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from torch import nn

# 시드 고정
torch.manual_seed(42)

# 하이퍼 파라미터
EPOCHS = 300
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
# fig, axes = plt.subplots(1, 5, figsize=(12, 3))
#
# print(f"픽셀 최대값 = {np.max(X)} , 최소값 = {np.min(X)}")
#
# for i in range(5):
#     axes[i].imshow(X[i], cmap="gray")
#     axes[i].set_title(f"{y[i]:.2f}")
#     axes[i].axis("off")
#
# plt.tight_layout()
# plt.show()

# 2. 사진을 CNN에 넣을 수 있게 준비하고, 학습 80% / 테스트 20%로 나누세요 (`random_state=42`).
# - 사진의 형태는 (N, 1, 32, 32)여야 합니다 (채널이 2번째여야 합니다)
# - 확인해보니 이미지 픽셀은 0~255로 구성되어 있으므로 0~1로 변환해야 합니다
# - 데이터는 현재 numpy 형태이므로 tensor로 변환해야 합니다
X = torch.tensor(X / 255, dtype=torch.float32).reshape(-1, 1, 32, 32) # 바꿀 최종 형태를 알려줌
# X = torch.tensor(X / 255, dtype=torch.float32).reshape(-1, 32, 32, 1).permute(0, 3, 1, 2) # before, after 위치를 알려줌
y = torch.tensor(y, dtype=torch.float32).reshape(-1, 1)
new_X = torch.tensor(new_X / 255, dtype=torch.float32).reshape(-1, 1, 32, 32)
print("<데이터 변환 확인>")
print(f"X = {X.shape} , 타입 = {type(X)}")
print(f"X의 최대값 = {torch.max(X)} , 최소값 = {torch.min(X)}")
print(f"y = {y.shape} , 타입 = {type(y)}")
print(f"new_X = {new_X.shape} , 타입 = {type(new_X)}")
print(f"new_X의 최대값 = {torch.max(new_X)} , 최소값 = {torch.min(new_X)}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, # stratify=y # 쓰면 큰일남 (회귀)
)
print(f"학습 : X = {X_train.shape} , y = {y_train.shape}")
print(f"테스트 : X = {X_test.shape} , y = {y_test.shape}")

# ----------------------------------------------------------------------------------
# train data를 좌우 반전시켜 2배로 증강
# ----------------------------------------------------------------------------------
# 이미지의 형태는 현재 (N, 1, 32, 32)이며 이중에 폭은 dim=3(axis=3)입니다
# flip 명령으로 dim=3을 뒤집도록 지시
# X_flip = torch.flip(X_train, dims=[3])
# X_train = torch.cat([X_train, X_flip]) # 정상480 + 좌우반전480
# y_train = torch.cat([y_train, y_train]) # 모델이 망하는 지름길 (이미지만 뒤집고 정답을 변경하지 않음)
# y_train = torch.cat([y_train, 100 - y_train]) # 뒤집힌 이미지에 맞게 정답을 수정 (이번 사례에서만 가능)

# 3. 사진 1장을 받아 압력 값을 내보내는 CNN을 설계·학습하고, 에폭별 손실과 `R²`를 기록하세요.
model = nn.Sequential(
    # (N, 1, 32, 32) → (N, 16, 32, 32)
    nn.Conv2d(1, 16, 3, padding=1),
    nn.ReLU(),
    nn.MaxPool2d(2), # (N, 16, 32, 32) → (N, 16, 16, 16)
    nn.Flatten(),
    nn.Linear(16 * 16 * 16 , 16 * 16), # 은닉층
    nn.ReLU(),
    nn.Linear(16 * 16 , 16), # 은닉층
    nn.ReLU(),
    nn.Linear(16 , 1) # 회귀이므로 최종 출력이 1개
)
criterion = nn.MSELoss() # 회귀 손실 함수
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE) # 옵티마이저

train_losses, train_r2s, test_losses, test_r2s = [], [], [], []
for epoch in range(1, EPOCHS+1):
    # 학습
    model.train()
    optimizer.zero_grad()
    train_pred = model(X_train) # 회귀
    train_loss = criterion(train_pred, y_train)
    train_loss.backward()
    optimizer.step()

    # 테스트
    model.eval()
    with torch.no_grad():
        test_pred = model(X_test)
        test_loss = criterion(test_pred, y_test)

    # 기록 추가
    train_losses.append(train_loss.item())
    test_losses.append(test_loss.item())

    train_r2 = r2_score(y_train, train_pred.detach())
    test_r2 = r2_score(y_test, test_pred.detach())
    train_r2s.append(train_r2)
    test_r2s.append(test_r2)

    train_MAE = mean_absolute_error(y_train, train_pred.detach())
    test_MAE = mean_absolute_error(y_test, test_pred.detach())
    print(
        f"MAE : 학습 = {train_MAE:.4f} , 테스트 = {test_MAE:.4f} , "
        f"R² : 학습 = {train_r2:.4f} , 테스트 = {test_r2:.4f}"
    )

    if epoch % 100 == 0:
        print(f"{epoch}회 학습 완료")

print("학습 완료")

df_history = pd.DataFrame({
    "epoch": np.arange(1, EPOCHS+1),
    "train_loss": train_losses,
    "test_loss": test_losses,
    "train_r2": train_r2s,
    "test_r2": test_r2s
})

# print("<학습 기록>")
# print(df_history.to_string(index=False))

# 4. 학습된 모델을 `models/22_gauge_torch.pt`로, 학습 기록을 `models/22_gauge_history.csv`로,
#       분할 데이터와 새 사진(`X_train`, `y_train`, `X_test`, `y_test`, `new_X`)을
#       `models/22_gauge_data.npz`로 저장하세요.
model_dir = base_dir / "models"
model_dir.mkdir(exist_ok=True)

model_path = model_dir / "22_gauge_torch.pt"
history_path = model_dir / "22_gauge_history.csv"
data_path = model_dir / "22_gauge_data.npz"

torch.save(model.state_dict(), model_path) # 모델 가중치 저장
df_history.to_csv(history_path, index=False, encoding="utf-8-sig") # 학습 이력 저장
np.savez_compressed(
    data_path,
    X_train=X_train.numpy(), y_train=y_train.numpy(),
    X_test=X_test.numpy(), y_test=y_test.numpy(),
    new_X=new_X.numpy()
)
print("데이터 저장 완료")

# [도전 과제]
# - 모델을 고쳐서 테스트 `MAE`를 2 아래로 줄여 보세요.
# → CNN보다 은닉층을 추가해서 해결하였음 (너무 많은 압축이 있었다...)

# [추가 질문]
# 1. 손실을 `CrossEntropyLoss`로 쓰면 왜 안 될까요? 회귀니까...
# 2. 이 모델에 온도계 사진을 넣으면 어떻게 될까요? 학습에 혼란이 생기지만 티는 안냄
# 3. 사진을 좌우로 뒤집어 학습 자료를 두 배로 늘리려고 합니다(증강). 정답은 어떻게 해야 할까요?

