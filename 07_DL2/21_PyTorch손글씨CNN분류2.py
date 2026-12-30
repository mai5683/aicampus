"""
사이킷런 digits 세트 (혹은 어딘가에 저장된 npz 파일) 이용한 CNN 학습

11번에서 했던 Keras 기반 CNN을 PyTorch로 합니다.

[주의사항]
1. 사진의 모양이 다릅니다.
  - Keras : (N, 8, 8, 1) = 8x8 크기의 흑백(1채널) 이미지 N장
  - PyTorch : (N, 1, 8, 8) = 의미는 같으나 순서가 다름
2. Conv2D 구성방식이 다릅니다.
  - Keras : Conv2D(16, 3, padding="same", activation="relu")
  - PyTorch : nn.Conv2d(1, 16, 3, padding=1) , relu는 외부로 빠짐
  - Keras는 층 , PyTorch는 흐름을 구성
3. 전처리(Rescaling 등)을 모델에 구성할 수 없습니다.
  - 별도의 transforms를 구성하여야 함
"""

import torch
import torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

# 시드 고정
torch.manual_seed(42)

# 데이터셋 로드
digits = load_digits()
X = digits.images
y = digits.target

# 전처리 (Rescaling) : 향후 전처리 로직을 적용
X /= 16

# 데이터 분할
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 이미지를 모델에 넣을 수 있는 형태로 변형

# <Keras 코드>
# X_train = X_train.reshape(-1, 8, 8, 1)
# X_test = X_test.reshape(-1, 8, 8, 1)

# <PyTorch 코드>
X_train = X_train.reshape(-1, 1, 8, 8)
X_test = X_test.reshape(-1, 1, 8, 8)

X_train = torch.tensor(X_train, dtype=torch.float32)
X_test = torch.tensor(X_test, dtype=torch.float32)
y_train = torch.tensor(y_train, dtype=torch.long)
y_test = torch.tensor(y_test, dtype=torch.long)

# 하이퍼 파라미터 설정
EPOCHS = 300
LEARNING_RATE = 0.001

# 모델 설계
model = nn.Sequential(
    # (N, 1, 8, 8) → (N, 16, 8, 8)
    nn.Conv2d(1, 16, 3, padding=1),
    nn.ReLU(),
    # (N, 16, 8, 8) → (N, 16, 4, 4)
    nn.MaxPool2d(2),
    # (N, 16, 4, 4) → (N, 32, 4, 4)
    nn.Conv2d(16, 32, 3, padding=1),
    nn.ReLU(),
    # (N, 32, 4, 4) → (N, 512)
    nn.Flatten(),
    nn.Linear(512, 32),
    nn.ReLU(),
    nn.Linear(32, 10)
)

criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

# EPOCHS(300)회의 학습
for epoch in range(1, EPOCHS+1):
    model.train()
    optimizer.zero_grad()
    scores = model(X_train)
    loss = criterion(scores, y_train)
    loss.backward()
    optimizer.step()

print("학습 완료")





