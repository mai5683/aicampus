"""
07_DL/03_1_커피판매량학습.py을 PyTorch 버전으로 바꿔서 푸세요.
"""

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from pathlib import Path

from sklearn.metrics import r2_score


torch.manual_seed(42)

# 기본 학습 설정
EPOCHS = 1000
BATCH_SIZE = 9
LEARNING_RATE = 0.5

# 모델 저장 폴더 준비
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
models_dir.mkdir(exist_ok=True)

# 카페 판매 데이터 9건: [기온(°C), 할인율(%), 판매량(잔)]
sales = torch.tensor([
    [20,  0,  70], [20, 10,  90], [20, 20, 110],
    [25,  0,  85], [25, 10, 105], [25, 20, 125],
    [30,  0, 100], [30, 10, 120], [30, 20, 140],
], dtype = torch.float32)


# 1. `sales`에서 입력 특징(`X`: 기온, 할인율)과 정답(`y`: 판매량)을 분리하세요.
# (주의) 특징과 정답의 차원이 동일해야 한다.
X = sales[:, :-1]
y = sales[:, -1:]
print(f"X = {X.shape}")
print(f"y = {y.shape}")

# 모델 설계
model = nn.Linear(2, 1)

# 학습 방법 설정
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

# 학습
loss_list = []
r2_list = []

for epoch in range(1, EPOCHS+1):
    optimizer.zero_grad()           # 기울기 이력 초기화
    pred = model(X)                 # 예측
    loss = criterion(pred, y)       # 손실 계산
    loss.backward()                 # 손실 보정 기울기 구하기
    optimizer.step()                # 가중치 수정

    loss_list.append(loss.item())   # 손실 기록
    r2_list.append(r2_score(y, pred.detach()))  # pred는 기울기 정보 제거 필요
    print(f"Epoch {epoch:4d} | Loss: {loss_list[-1]:.4f} | R2: {r2_list[-1]:.4f}")

print("학습 완료")

# 학습 완료한 모델의 가중치, 편향 정보
print("<모델 정보 분석>")
print(f"온도 가중치 = {model.weight[0, 0].item():.4f}")
print(f"할인율 가중치 = {model.weight[0, 1].item():.4f}")
print(f"편향 가중치 = {model.bias[0].item():.4f}")

# 4. 기존 데이터(sales)에 대한 예측값과 실제 판매량의 오차를 비교 표(DataFrame)로 출력하세요.
with torch.no_grad():
    preds = model(X)

# print(preds)
# print(type(preds))

# Tensor는 못 쓰니까 NumPy로 변경
X_np = X.numpy()
y_np = y.numpy().flatten()
preds_np = preds.numpy().flatten()


# (Q) DataFrame을 만들 때에 torch.tensor()를 쓸 수 있을까?
# (A) 안 된다. tensor에는 .astype()이 없고, 기울기(grad) 정보가 있으면 오류남.
#      DataFrame을 쓰고 싶다면 numpy로 변환하는 걸 권장. 뒤에 .numpy() 쓰면 변환됨.
df_analysis = pd.DataFrame({
    "기온" : X_np[:, 0].astype(int),
    "할인율" : X_np[:, 1].astype(int),
    "실제" : y_np.astype(int),
    "예측" : np.round(preds_np, 2),
    "오차" : np.round(preds_np - y_np, 2)
})
print(df_analysis.to_string(index=False), "\n") # 문자열로 변경 (인덱스 미포함)

# 5. 학습된 모델을 `models/16_coffee.pt`로 저장하세요.
model_path = models_dir / "16_coffee.pt"
torch.save(model.state_dict(), model_path)
print("모델 저장 완료")

# 6. 학습 이력(loss, R²) 정보를 csv로 저장
history_path = models_dir / "16_coffee_history.csv"
df_history = pd.DataFrame({
    "epoch" : range(1, EPOCHS+1),
    "loss" : loss_list,
    "r2" : r2_list
})
df_history.to_csv(history_path, index=False, encoding="utf-8-sig")
print("학습 이력 저장 완료")


