"""
전이학습

남이 미리 공부시켜 둔 모델을 가져와서 마지막 층만 갈아끼우는 기법
- 사진 100만장 이상, 1,000가지 이상의 물건을 구분하도록 공부한 모델들이 많이 있습니다.
- 선, 모서리, 무늬 등은 이미 보는 방법을 알고 있으므로 마지막 구분시킬 물체만 가르치면 됩니다.

<가져다 쓸 수 있는 유명한 모델들>
- VGG16
- ResNet50
- MobileNetV2 : 2018년도에 만들어진 휴대폰에서도 돌아가도록 구성된 작고 빠른 모델 (가중치 약 350만 개)
- 그 외 AlexNet, GoogLeNet, EfficientNet, ViT 등...
- 전부다 분류 모델 (= 이 사진은 무엇에 대한 사진인가요? 를 맞추는 모델)

24번의 도형 이미지로 MobileNetV2를 써서 판정하는 예제
"""

from pathlib import Path

import torch
import torch.nn as nn

from torch.utils.data import DataLoader
from torchvision import transforms
from torchvision.datasets import ImageFolder

import numpy as np
import pandas as pd
from torchvision.models import mobilenet_v2

root_dir = Path(__file__).resolve().parent
shape_dir = root_dir / "data" / "shapes"
model_dir = root_dir / "models"

# 하이퍼 파라미터 정의
EPOCHS = 100
LEARNING_RATE = 0.001
TRAIN_BATCH_SIZE = 32   # 학습용 이미지 240장 (80x3)
VAL_BATCH_SIZE = 60     # 검증용 이미지 60장 (20x3)
TEST_BATCH_SIZE = 60    # 테스트용 이미지 60장 (20x3)

# -----------------------------------------------------------------
# MobileNetV2를 사용하기 위해 추가하는 내용
# - https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v2.html
# - 여기 나와있는대로 마지막 이미지 정규화 비율을 적용 (ToTensor 뒤에)
# - 224x224를 선호하지만 성능 이슈가 존재 (현실적인 96x96으로 타협 , 맨 처음에)
# -----------------------------------------------------------------
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
# IMAGENET_SIZE = (96, 96)
IMAGENET_SIZE = (224, 224)

# 이미지를 읽으면서 할 일을 정의
train_transform = transforms.Compose([ # 학습용 전처리
    transforms.Resize(IMAGENET_SIZE), # MobileNetV2용 크기 설정
    transforms.RandomHorizontalFlip(),          # 정답을 유지하며 무작위 좌우 반전
    transforms.RandomVerticalFlip(),            # 정답을 유지하며 무작위 상하 반전
    # transforms.RandomRotation(15),              # ±15도 안에서 회전
    transforms.RandomAffine(
        degrees=25, # 필수옵션 (회전 안하더라도 0이라고 꼭 써줘야함) , ±회전 각도 지정
        translate=(0.1, 0.1), # ±이동 비율 (%)
        scale=(0.8, 1.2), # 확대 비율(배)
    ),
    transforms.ColorJitter(brightness=0.5),     # 밝기를 ±0.5배 변화
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD), # MobileNetV2용 가중치 추가
])
val_transform = transforms.Compose([ # 검증용 전처리
    transforms.Resize(IMAGENET_SIZE), # MobileNetV2용 크기 설정
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD), # MobileNetV2용 가중치 추가
])
test_transform = transforms.Compose([ # 테스트용 전처리
    transforms.Resize(IMAGENET_SIZE), # MobileNetV2용 크기 설정
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD), # MobileNetV2용 가중치 추가
])

# 이미지를 읽어오도록 처리 (주의 : 흑백도 3채널로 읽음)
train_data = ImageFolder(shape_dir / "train", transform=train_transform) # 학습용
val_data = ImageFolder(shape_dir / "val", transform=val_transform) # 검증용
test_data = ImageFolder(shape_dir / "test", transform=test_transform) # 테스트용

# 정답 목록을 추출 (셋 다 동일해야 하므로 학습용 폴더에서 추출)
CLASS_NAMES = np.array(train_data.classes) # 향후 편의를 위해 list를 ndarray로 변경해서 저장

# -------------------------------------------------------------
# 모델 불러오기 (최초 실행 시 다운로드 진행)
# -------------------------------------------------------------
model = mobilenet_v2(weights="DEFAULT")
# 모델 커스터마이징
# - 모델에 존재하는 모든 가중치는 고치지 않도록 잠금 처리
for param in model.parameters():
    param.requires_grad = False
# - 마지막 층만 새것으로 교체
model.classifier[1] = nn.Linear(1280, 3)

# 기존 코드를 가져다가 붙이기
criterion = nn.CrossEntropyLoss() # 분류용 손실 함수

# -------------------------------------------------------------------------
# MobileNetV2의 마지막에 교체한 부분만 최적화 하도록 파라미터를 수정
# -------------------------------------------------------------------------
optimizer = torch.optim.Adam(model.classifier[1].parameters(), lr=LEARNING_RATE)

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
patient_count = 0
# -----------------------------------------------------------------------------------
# MobileNetV2의 모드를 "평가" 모드로 설정한 뒤 진행해야 합니다. (내가 만든 층은 그래도 학습됨)
# -----------------------------------------------------------------------------------
model.eval()

for epoch in range(1, EPOCHS+1):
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

    with torch.no_grad():
        val_scores = model(val_images)
        val_loss = criterion(val_scores, val_labels).item()
        val_correct = torch.argmax(val_scores.detach(), dim=1) == val_labels
        val_acc = val_correct.sum() / len(val_images)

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

    # 검증이 끝나고 나서 직전보다 나아졌다면 기록
    if val_loss < best_loss:
        patient_count = 0
        best_loss = val_loss
        torch.save(model.state_dict(), model_dir / "26_shape.pt")
        print("  → 더 좋은 모델로 갱신됨")
    else:
        patient_count += 1
        print(f"  → {patient_count}번 참음")
        if patient_count == 5:
            break

print("학습 완료")

# ----------------------------------------------------------
# 학습 종료 후 바로 테스트 진행
# ----------------------------------------------------------

# 가장 좋은 상태의 모델로 복원
model.load_state_dict(torch.load(model_dir / "26_shape.pt", weights_only=True))
model.eval()

# 테스트도 한 번에 수행할 것이기 때문에 반복 없이 추출하여 사용
test_images, test_labels = next(iter(test_loader))
with torch.no_grad():
    test_scores = model(test_images)
    test_preds = torch.argmax(test_scores.detach(), dim=1) # 예측
    test_correct = test_preds == test_labels # 예측과 정답이 같은지
    test_acc = test_correct.sum() / len(test_images) # 테스트 정확도

print(f"테스트 정확도 : {test_acc * 100:.2f}%")


