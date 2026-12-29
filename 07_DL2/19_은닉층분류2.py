"""
PyTorch로 붓꽃(Iris) 종류 맞히기 (=분류)

사이킷런의 붓꽃 세트를 가져다가 PyTorch로 학습시켜 예측하도록 처리

(중요) 신경망 구조에서는 회귀와 분류가 크게 다르지 않다
"""
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.datasets import load_iris
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

# 시드 고정
torch.manual_seed(42)

# 데이터 준비
dataset = load_iris()
X = dataset.data # 특징
y = dataset.target # 정답
CLASS_NAMES = dataset.target_names # 정답이름
print("<데이터 형태>")
print(f"X = {X.shape}, y = {y.shape}")
print(f"X = {type(X)}, y = {type(y)}")

# 데이터 분할
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# (중요)
# - PyTorch에서 사용가능하도록 데이터를 Tensor로 변경
# - 분류는 정답이 정수(long)이다
# - 손실함수가 MSE가 아니라 Crossentropy이므로 계산방식이 다르다
# - 분류에서는 정답이 "1차원"이어야 한다 (Crossentropy 계산을 위해)
X_train = torch.tensor(X_train, dtype=torch.float32)
X_test = torch.tensor(X_test, dtype=torch.float32)
y_train = torch.tensor(y_train, dtype=torch.long) # 정수(long = int64)로 정답 관리
y_test = torch.tensor(y_test, dtype=torch.long)
print("<변환된 텐서의 형태>")
print(f"학습 : X = {X_train.shape} , y = {y_train.shape}")
print(f"테스트 : X = {X_test.shape} , y = {y_test.shape}")

# 모델 설계
# 입력(4) → 표준화 → 은닉(16) → 은닉(16) → 출력(3)
model = nn.Sequential(
    nn.BatchNorm1d(4, affine=False, momentum=None), # 표준화
    nn.Linear(4, 16),
    nn.ReLU(),
    nn.Linear(16, 16),
    nn.ReLU(),
    nn.Linear(16, 3), # 정답이 3종류이므로 out이 3
    # nn.Softmax(), 필요 없음... 알아서 해줌
)

# 학습 방법 설정

# <Keras 코드>
# model.compile(
#     optimizer=tf.keras.optimizers.Adam(learning_rate=0.01),
#     loss="spare_categorical_crossentropy",
#     metrics=["accuracy"]
# )

# <PyTorch 코드>
# criterion = nn.MSELoss() # 회귀일 경우
# criterion = nn.BCEWithLogitsLoss() # 이진분류인 경우 (이진분류를 여러번 하는 경우)
criterion = nn.CrossEntropyLoss() # 분류일 경우
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

# 학습 기록 저장소 : loss, val_loss, accuracy, val_accuracy
train_loss_list = []
val_loss_list = []
train_acc_list = []
val_acc_list = []

# 학습
EPOCHS = 100
for epoch in range(1, EPOCHS+1):
    model.train()                       # 학습 모드 ON
    optimizer.zero_grad()               # ① 지난 기울기 초기화
    scores = model(X_train)             # ② 예측하기 (꽃 종류마다 점수를 각각 부여, 총 3개)
    loss = criterion(scores, y_train)   # ③ 손실(벌점) 계산
    loss.backward()                     # ④ 기울기 계산하여 뒤로 전달
    optimizer.step()                    # ⑤ 가중치 수정

    model.eval()                        # 평가 모드 ON
    with torch.no_grad():               # 기울기 계산 과정 없이
        val_scores = model(X_test)      # 검증(validation) 수행
        val_loss = criterion(val_scores, y_test) # 검증 손실 계산

    # 정확도를 구해보자. 정확도는 실제 정답 중 몇개 맞췄니? 로 구한다
    # scores = [0.234, 1.532, -3.507]일 때 torch.argmax(scores) = 1 이다 (예측한 정답)
    # print((torch.argmax(scores.detach(), dim=1) == y_train).float().mean().item())
    train_preds = torch.argmax(scores.detach(), dim=1) # 현재시점의 예측 (Tensor)
    train_acc = accuracy_score(y_train, train_preds)

    val_preds = torch.argmax(val_scores.detach(), dim=1)
    val_acc = accuracy_score(y_test, val_preds)

    # 기록 추가
    train_loss_list.append(loss.item())
    val_loss_list.append(val_loss.item())
    train_acc_list.append(train_acc)
    val_acc_list.append(val_acc)

print("학습 완료")

# 데이터프레임으로 에폭별 기록을 저장
df_history = pd.DataFrame({
    "epoch" : range(1, EPOCHS+1),
    "train_loss" : train_loss_list,
    "val_loss" : val_loss_list,
    "train_acc" : train_acc_list,
    "val_acc" : val_acc_list
})
print("<학습 기록>")
print(df_history.to_string(index=False))

# 모델 가중치 및 이력 저장
from pathlib import Path
root_folder = Path(__file__).resolve().parent

model_folder = root_folder / "models"
model_folder.mkdir(exist_ok=True)

model_path = model_folder / "19_iris.pt"
torch.save(model.state_dict(), model_path) # 모델(중에서 가중치만) 저장

history_path = model_folder / "19_iris_history.csv"
df_history.to_csv(history_path, index=False, encoding="utf-8-sig") # 학습 기록 저장

data_path = model_folder / "19_iris_data.npz"
np.savez_compressed(
    data_path,
    X_train=X_train.numpy(),
    y_train=y_train.numpy(),
    X_test=X_test.numpy(),
    y_test=y_test.numpy(),
)
print("모델, 학습이력, 데이터 저장 완료")



# 예측 (다른 파일에서 모델 불러와서 해도 됨)
new_X = torch.tensor([
    [5.0, 3.5, 1.4, 0.2],   # 꽃잎이 작은 꽃
    [6.0, 2.8, 4.8, 1.6],   # 꽃잎이 중간인 꽃
], dtype=torch.float32)

model.eval() # <---- 매우 중요 (평가모드로 전환)
with torch.no_grad():
    new_scores = model(new_X)  # 점수 계산 (정답은 제일 높은 숫자가 있는 인덱스)
    new_probs = torch.softmax(new_scores, dim=1) # 점수 기반으로 줄별 확률 계산 (합계 = 1)

answer = torch.argmax(new_scores, dim=1)
print(new_scores)
print(new_probs)
print(answer)


