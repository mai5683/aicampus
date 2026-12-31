"""
npz가 아닌 실제 이미지를 읽어오기

폴더의 구조를 다음과 같이 맞춰야 합니다.
data
    /shapes
        /train
            /circle - 000.png , 001.png , ...
            /rectangle - 000.png , 001.png , ...
            /triangle - 000.png , 001.png , ...
        /val
            /circle - 000.png , 001.png , ...
            /rectangle - 000.png , 001.png , ...
            /triangle - 000.png , 001.png , ...
        /test
            /circle - 000.png , 001.png , ...
            /rectangle - 000.png , 001.png , ...
            /triangle - 000.png , 001.png , ...
"""

# 경로 설정
from pathlib import Path

import torch
import torch.nn as nn

from torch.utils.data import DataLoader
from torchvision import transforms
from torchvision.datasets import ImageFolder

import numpy as np
import pandas as pd

root_dir = Path(__file__).resolve().parent
shape_dir = root_dir / "data" / "shapes"
model_dir = root_dir / "models"

# 하이퍼 파라미터 정의
EPOCHS = 100
LEARNING_RATE = 0.001
TRAIN_BATCH_SIZE = 32   # 학습용 이미지 240장 (80x3)
VAL_BATCH_SIZE = 60     # 검증용 이미지 60장 (20x3)
TEST_BATCH_SIZE = 60    # 테스트용 이미지 60장 (20x3)

# 이미지를 읽으면서 할 일을 정의
train_transform = transforms.Compose([ # 학습용 전처리
    transforms.RandomHorizontalFlip(),          # 정답을 유지하며 무작위 좌우 반전
    transforms.RandomVerticalFlip(),            # 정답을 유지하며 무작위 상하 반전
    # transforms.RandomRotation(15),              # ±15도 안에서 회전
    transforms.RandomAffine(
        degrees=25, # 필수옵션 (회전 안하더라도 0이라고 꼭 써줘야함) , ±회전 각도 지정
        translate=(0.1, 0.1), # ±이동 비율 (%)
        scale=(0.8, 1.2), # 확대 비율(배)
    ),
    transforms.ColorJitter(brightness=0.5),     # 밝기를 ±0.5배 변화
    transforms.ToTensor() # 마지막은 항상 이걸로!
])
val_transform = transforms.Compose([ # 검증용 전처리
    transforms.ToTensor()
])
test_transform = transforms.Compose([ # 테스트용 전처리
    transforms.ToTensor()
])

# 이미지를 읽어오도록 처리 (주의 : 흑백도 3채널로 읽음)
train_data = ImageFolder(shape_dir / "train", transform=train_transform) # 학습용
val_data = ImageFolder(shape_dir / "val", transform=val_transform) # 검증용
test_data = ImageFolder(shape_dir / "test", transform=test_transform) # 테스트용

# 정답 목록을 추출 (셋 다 동일해야 하므로 학습용 폴더에서 추출)
CLASS_NAMES = np.array(train_data.classes) # 향후 편의를 위해 list를 ndarray로 변경해서 저장

# -----------------------------------------------------------------
# 모델 설계 : CNN 3회 → 은닉층 → 최종 3종류 도형
# -----------------------------------------------------------------
model = nn.Sequential(                                              # (N, 3, 64, 64)
    nn.Conv2d(3, 16, 3, padding=1),    # (N, 16, 64, 64)
    nn.ReLU(),
    nn.MaxPool2d(2),                                                # (N, 16, 32, 32)

    nn.Conv2d(16, 32, 3, padding=1),   # (N, 32, 32, 32)
    nn.ReLU(),
    nn.MaxPool2d(2),                                                # (N, 32, 16, 16)

    nn.Flatten(),                                                   # (N, 8192)
    nn.Linear(8192, 64),                         # (N, 64)
    nn.ReLU(),

    # nn.Dropout(p=확률, seed=시드),
    nn.Dropout(0.3), #30% 확률로 뉴런을 끄고 학습
    nn.Linear(64, 3),                            # (N, 3)
)
criterion = nn.CrossEntropyLoss() # 분류용 손실 함수
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

# ----------------------------------------------------------------------
# 데이터 추출을 위한 DataLoader 정의
# ----------------------------------------------------------------------
train_loader = DataLoader(train_data, batch_size=TRAIN_BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_data, batch_size=VAL_BATCH_SIZE)
test_loader = DataLoader(test_data, batch_size=TEST_BATCH_SIZE)

# ----------------------------------------------------------------------
# 학습 및 지표 추출
# ----------------------------------------------------------------------
val_images, val_labels = next(iter(val_loader)) # 검증용 배치 로더에서 다음 데이터(60장) 추출해둠

train_losses, train_accs, val_losses, val_accs = [], [], [], []

best_loss = float("inf") # 가장 좋은 시절의 loss를 기록

for epoch in range(1, EPOCHS+1):
    # 학습 모드
    model.train()
    train_loss_total = 0
    train_correct_count = 0
    for images, labels in train_loader: # 학습용 배치 로더에서 이미지를 32장씩 가져옴
        # 배치별로 학습 5종 코드
        optimizer.zero_grad()
        batch_scores = model(images)
        batch_loss = criterion(batch_scores, labels)
        batch_loss.backward()
        optimizer.step()
        train_loss_total += batch_loss.item() * len(images) # 훈련 손실 누적
        batch_correct = torch.argmax(batch_scores.detach(), dim=1) == labels # 정답 판정 (True, False, True, ...)
        train_correct_count += batch_correct.sum() # batch_correct의 True 개수 합산하여 누적
    train_loss = train_loss_total / len(train_data) # 훈련 손실 계산
    train_acc = train_correct_count / len(train_data) # 훈련 정확도 (=맞춘 비율)

    # 평가 모드 (학습 전에 꺼내둔 검증이미지로 테스트 수행)
    model.eval()
    with torch.no_grad():
        val_scores = model(val_images)
        val_loss = criterion(val_scores, val_labels)
        val_correct = torch.argmax(val_scores.detach(), dim=1) == val_labels
        val_acc = val_correct.sum() / len(val_images)

    # 검증이 끝나고 나서 직전보다 나아졌다면 기록
    if val_loss < best_loss:
        best_loss = val_loss
        torch.save(model.state_dict(), model_dir / "24_shape.pt")

    # 출력 및 기록
    print(
        f"{epoch:4d}회 : "
        f"train_loss = {train_loss:.4f} , "
        f"val_loss = {val_loss:.4f} , "
        f"train_acc = {train_acc * 100:.2f}% , "
        f"val_acc = {val_acc * 100:.2f}%"
    )
    train_losses.append(train_loss)
    train_accs.append(train_acc)
    val_losses.append(val_loss)
    val_accs.append(val_acc)

    # EarlyStopping 효과 (= 검증용 정확도가 100%가 되면 멈춰라)
    if val_acc == 1:
        break

print("학습 완료")

# ----------------------------------------------------------
# 학습 종료 후 바로 테스트 진행
# ----------------------------------------------------------

# 가장 좋은 상태의 모델로 복원
model.load_state_dict(torch.load(model_dir / "24_shape.pt", weights_only=True))
model.eval()

# 테스트도 한 번에 수행할 것이기 때문에 반복 없이 추출하여 사용
test_images, test_labels = next(iter(test_loader))
with torch.no_grad():
    test_scores = model(test_images)
    test_preds = torch.argmax(test_scores.detach(), dim=1) # 예측
    test_correct = test_preds == test_labels # 예측과 정답이 같은지
    test_acc = test_correct.sum() / len(test_images) # 테스트 정확도

print(f"테스트 정확도 : {test_acc * 100:.2f}%")


# --------------------------------------------------
# [증강 명령 모음] 앞에 transforms.을 붙여 Compose 안에 넣습니다.
# p는 바꿀 확률입니다. p=0.5면 두 번에 한 번꼴로 바뀝니다.
#
# 1. 위치와 모양 바꾸기
#     RandomRotation(18)                         ±18도 안에서 회전
#     RandomHorizontalFlip(p=0.5)                좌우 뒤집기
#     RandomVerticalFlip(p=0.5)                  위아래 뒤집기
#     RandomAffine(0, translate=(0.1, 0.1))      가로세로 10%까지 옮기기 (맨 앞의 0은 회전 안 함)
#     RandomAffine(0, scale=(0.8, 1.2))          0.8~1.2배로 줄이거나 키우기
#     RandomAffine(0, shear=10)                  ±10도 안에서 옆으로 기울이기
#     RandomResizedCrop(64, scale=(0.8, 1.0))    사진의 80~100%만 잘라 64×64로 맞추기
#     RandomCrop(64, padding=8)                  둘레를 8칸 넓힌 뒤 64×64로 자르기
#     RandomPerspective(distortion_scale=0.3)    비스듬히 찍은 것처럼 만들기
#     ElasticTransform(alpha=50.0)               물결처럼 구불구불하게 (손글씨에 어울림)
#
# 2. 밝기와 색 바꾸기
#     ColorJitter(brightness=0.5)                밝기 0.5~1.5배
#     ColorJitter(contrast=0.5)                  대비 0.5~1.5배 (밝고 어두운 차이)
#     ColorJitter(saturation=0.5)                채도 0.5~1.5배 (색의 진하기)
#     ColorJitter(hue=0.1)                       색조 조금 바꾸기 (빨강 -> 주황)
#     RandomGrayscale(p=0.1)                     가끔 흑백으로
#     RandomAutocontrast()                       가끔 대비를 자동으로 맞추기
#     RandomEqualize()                           가끔 밝기를 고르게 펴기
#     RandomInvert(p=0.1)                        가끔 밝고 어두움을 뒤집기
#     RandomPosterize(bits=3)                    가끔 색의 단계를 줄이기
#     RandomSolarize(threshold=128)              가끔 128 이상 밝은 곳만 뒤집기
#
# 3. 흐리게 하거나 가리기
#     GaussianBlur(3)                            초점이 안 맞은 것처럼 흐리게
#     RandomAdjustSharpness(2)                   가끔 더 또렷하게
#     RandomErasing(p=0.5)                       네모로 일부를 지우기 (이것만 ToTensor() 뒤에 넣음)
#
# 4. 알아서 골라 주기 (위의 여러 가지를 섞어 줌. 하나만 골라 씀)
#     TrivialAugmentWide()                       한 가지를 골라 아무 세기로 (가장 간단함)
#     RandAugment()                              두 가지를 골라 차례로
#     AutoAugment()                              미리 찾아 둔 좋은 조합 중에서 고르기
#     AugMix()                                   여러 가지로 바꾼 사진을 겹치기
#
# [고르는 요령]
# - 처음에는 회전, 옮기기, 밝기 2~3개면 충분합니다. 다 넣으면 사람도 못 알아보는 사진이 됩니다.
# - 정답이 바뀌는 명령은 빼세요. 좌회전 표지판의 좌우 뒤집기, 숫자 6과 9의 위아래 뒤집기가 그렇습니다.
# - 색으로 구분하는 문제에는 색조와 흑백을 빼세요. (빨간불과 초록불)
# - 이 도형 사진은 흑백이라 채도와 색조를 바꿔도 달라지지 않습니다.
# --------------------------------------------------





