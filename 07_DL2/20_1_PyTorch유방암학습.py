"""
# 딥러닝 실습 : PyTorch 유방암 분류 모델 학습 및 저장

파일명 : `20_1_PyTorch유방암학습.py`

scikit-learn의 `load_breast_cancer()` 데이터(569명 × 30특징, 악성·양성 2종)로 PyTorch 분류 모델을 학습하고, 모델·학습 기록·분할 데이터를 저장하세요.

[요구사항]
1. `X`, `y`를 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 비율 유지).
2. 표준화 층을 포함한 PyTorch 분류 모델을 설계·학습하고, 에폭별 학습·테스트 손실과 정확도를 기록하세요.
3. 학습된 모델을 `models/20_cancer_torch.pt`로, 학습 기록을 `models/20_cancer_history.csv`로, 분할된 학습·테스트 데이터를 `models/20_cancer_data.npz`로 저장하세요.

[추가 질문]
1. 학습 횟수를 30회에서 300회로 늘리면 테스트 손실은 어떻게 달라지나요?
2. `07`번 Keras 코드와 비교했을 때 마지막 출력층의 뉴런 개수가 다른 이유는 무엇인가요?
"""

import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

torch.manual_seed(42)

cancer = load_breast_cancer()
X = cancer.data           # (569, 30)
y = cancer.target         # (569,) 0=악성, 1=양성
CLASS_NAMES = ["악성", "양성"]

print("<데이터 형태>")
print(f"X = {X.shape}, y = {y.shape}")
print(f"X = {type(X)}, y = {type(y)}")

EPOCHS = 300
LEARNING_RATE = 0.001

# [요구사항]
# 1. `X`, `y`를 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 비율 유지).
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Tensor 형태로 변환
X_train = torch.tensor(X_train, dtype=torch.float32)
y_train = torch.tensor(y_train, dtype=torch.long) # 분류는 정답이 정수

X_test = torch.tensor(X_test, dtype=torch.float32)
y_test = torch.tensor(y_test, dtype=torch.long)

print("<데이터 분리 결과>")
print(f"학습 : X = {X_train.shape}, y = {y_train.shape}")
print(f"테스트 : X = {X_test.shape}, y = {y_test.shape}")

# 2. 표준화 층을 포함한 PyTorch 분류 모델을 설계·학습하고, 에폭별 학습·테스트 손실과 정확도를 기록하세요.
model = nn.Sequential(
    nn.BatchNorm1d(30, affine=False, momentum=None),
    nn.Linear(30, 64),
    nn.ReLU(),
    nn.Linear(64, 16),
    nn.ReLU(),
    nn.Linear(16, 2) # 최종 결과 2개 (악성=0, 양성=1)
)

criterion = nn.CrossEntropyLoss() # 일반분류용 손실함수
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

train_loss_list, val_loss_list, train_acc_list, val_acc_list = [], [], [], [] # 저장소

for epoch in range(1, EPOCHS+1):
    model.train() # 학습
    optimizer.zero_grad()
    train_scores = model(X_train)
    train_loss = criterion(train_scores, y_train)
    train_loss.backward()
    optimizer.step()

    model.eval() # 테스트
    with torch.no_grad():
        test_scores = model(X_test)
        test_loss = criterion(test_scores, y_test)

    train_loss_list.append(train_loss.item()) # 학습 손실
    val_loss_list.append(test_loss.item()) # 검증 손실

    train_preds = torch.argmax(train_scores.detach(), dim=1)
    test_preds = torch.argmax(test_scores.detach(), dim=1)
    train_acc_list.append(accuracy_score(y_train, train_preds)) # 학습 정확도
    val_acc_list.append(accuracy_score(y_test, test_preds)) # 검증 정확도

print("학습 완료")

# 3. 학습된 모델을 `models/20_cancer_torch.pt`로,
#   학습 기록을 `models/20_cancer_history.csv`로,
#   분할된 학습·테스트 데이터를 `models/20_cancer_data.npz`로 저장하세요.
from pathlib import Path
root_folder = Path(__file__).resolve().parent
model_folder = root_folder / "models"
model_path = model_folder / "20_cancer_torch.pt"
history_path = model_folder / "20_cancer_history.csv"
data_path = model_folder / "20_cancer_data.npz"

torch.save(model.state_dict(), model_path) # 모델 저장

df_history = pd.DataFrame({
    "epoch": np.arange(1, EPOCHS+1),
    "train_loss":train_loss_list,
    "val_loss":val_loss_list,
    "train_accuracy":train_acc_list,
    "val_accuracy":val_acc_list,
})
print("<학습 기록>")
print(df_history.to_string(index=False))
df_history.to_csv(history_path, index=False, encoding="utf-8-sig")

np.savez_compressed(
    data_path,
    X_train=X_train.numpy(),
    y_train=y_train.numpy(),
    X_test=X_test.numpy(),
    y_test=y_test.numpy()
)
print("모델 및 데이터 저장 완료")

# [추가 질문]
# 1. 학습 횟수를 30회에서 300회로 늘리면 테스트 손실은 어떻게 달라지나요?
# → 횟수를 늘려도 테스트 손실과 정확도는 크게 변화가 없습니다.
# → LEARNING_RATE까지 같이 변화를 주면 달라집니다
# 2. `07`번 Keras 코드와 비교했을 때 마지막 출력층의 뉴런 개수가 다른 이유는 무엇인가요?




