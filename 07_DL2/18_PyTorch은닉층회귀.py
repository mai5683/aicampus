"""
PyTorch를 이용하여 은닉층이 필요한 회귀를 풀어봅시다!

15~17번과 다르게 특징의 증가에 따라 일정하게 결과가 나오지 않는 예제를 살펴봅시다
- 입력(X) : 수면 시간
- 정답(y) : 집중력 점수 (100점 만점)
"""
import pandas as pd
import torch
import torch.nn as nn
from jinja2 import optimizer
from sklearn.metrics import r2_score

# 데이터(X)와 정답(y) 준비
sleeps = torch.tensor([
    [3, 20],
    [4, 41],
    [5, 60],
    [6, 78],
    [7, 90],
    [8, 95],
    [9, 88],
    [10, 74],
    [11, 55],
    [12, 33],
], dtype=torch.float32)

X = sleeps[:, :-1]
y = sleeps[:, -1:]
print(f"X = {X.shape}")
print(f"y = {y.shape}")

# 모델 설계

# <Keras 코드>
# norm = tf.keras.layers.Normalization()
# norm.adapt(X)
# model = tf.keras.Sequential([
#     tf.keras.Input(shape=(1,)),
#     norm,
#     tf.keras.layers.Dense(16, activation="relu"),
#     tf.keras.layers.Dense(16, activation="relu"),
#     tf.keras.layers.Dense(1),
# ])

# <PyTorch 코드>
torch.manual_seed(42)
model = nn.Sequential(
    # 표준화
    # - num_features : 특징 개수
    # - affine : 표준화 완료 후 추가 학습 여부
    # - momentum : None으로 설정하면 평균과 분산 등을 단순 누적 평균으로 계산함
    nn.BatchNorm1d(1, affine=False, momentum=None),
    nn.Linear(1, 16),
    nn.ReLU(),
    nn.Linear(16, 16),
    nn.ReLU(),
    nn.Linear(16, 1),
)

criterion = nn.MSELoss() # 회귀니까 MSE 사용
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

loss_list = []
r2_list = []

# 표준화 있으므로 모드를 명시하는것이 좋다
model.train() # 학습 모드 <-----> model.eval() : 평가 모드
for epoch in range(1, 1001):
    # 학습 5총사
    optimizer.zero_grad()
    pred = model(X)
    loss = criterion(pred, y)
    loss.backward()
    optimizer.step()

    r2 = r2_score(y, pred.detach())

    # print(f"epoch = {epoch:4d} | loss = {loss.item():.4f} | R² = {r2:.4f}")
    loss_list.append(loss.item())
    r2_list.append(r2)

print("학습 완료")
print(f"손실 변화 : {loss_list[0]:.4f} → {loss_list[-1]:.4f}")
print(f"R² 변화 : {r2_list[0]:.4f} → {r2_list[-1]:.4f}")

# 예측 (주의 : model.eval()로 모드 전환을 해야함)
new_X = torch.tensor([
    [4.5],
    [7.5],
    [11.5],
], dtype=torch.float32)

model.eval() # 평가 모드로 전환 (fit_transform → transform 전환)
with torch.no_grad(): # 기울기 계산 OFF
    new_preds = model(new_X).numpy().flatten()

# print(new_preds.shape)
# print(type(new_preds))

df_result = pd.DataFrame({
    "수면시간" : new_X.numpy().flatten(),
    "집중력점수" : new_preds
})
print("<예측 결과>")
print(df_result)
