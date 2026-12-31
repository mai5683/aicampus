"""
# 딥러닝 실습 : 부품 자동 선별기 만들기 (PyTorch)

파일명 : `25_PyTorch부품자동선별.py`

공장에서 부품 사진이 계속 들어옵니다. 사진을 보고 합격 / 불합격 / 재검사 상자로 자동으로 나누는 프로그램을 만드세요.
모델이 헷갈리는 부품은 억지로 정하지 말고 사람이 다시 보도록 "재검사"로 보냅니다.

[자료]
- `data/parts` : 학습용 컬러 사진 64×64 (`train`, `val`, `test` 안에 `normal`, `scratch`, `stain` 폴더)
- `data/parts_new` : 방금 들어온 사진 30장 (`part_01.png` ~ `part_30.png`, 종류별 폴더 없음)
- `data/parts_new/answer.csv` : 새 사진의 정답 (마지막 6번에서만 사용)

[요구사항]
1. `data/parts`로 부품 사진을 분류하는 CNN을 학습하고, 테스트 정확도를 출력하세요.
2. 새 사진 30장을 한 장씩 읽어 `normal`, `scratch`, `stain`일 확률을 구하세요.
3. `normal`일 확률로 판정하세요.
   - 90% 이상이면 "합격"
   - 10% 이하이면 "불합격"
   - 그 사이는 "재검사"
4. 사진을 `outputs/25_sorted/` 안의 `합격`, `불합격`, `재검사` 폴더에 복사하세요.
5. 파일 이름, 확률 3개, 판정을 표로 만들어 `outputs/25_report.csv`로 저장하고, 판정별 개수를 출력하세요.
6. `answer.csv`와 비교해서 "불량인데 합격으로 보낸 부품"과 "정상인데 불합격으로 보낸 부품"이 몇 개인지 구하세요.

[생각해 볼 것]
- 학습은 24번 코드를 가져다 고쳐 써도 됩니다. 사진의 색과 크기가 다르니 모델에서 바꿀 곳을 찾으세요.
- `data/parts_new`에는 종류별 폴더가 없어서 `ImageFolder`를 쓸 수 없습니다. 사진 한 장은 어떻게 읽을까요?
- 모델은 사진 여러 장을 받습니다. 한 장만 넣을 때는 모양을 어떻게 맞춰야 할까요?
- 점수를 확률로 바꾸는 방법은 19번에 있습니다.

[추가 질문]
1. "불량인데 합격"과 "정상인데 불합격" 중 무엇이 더 큰 문제일까요?
2. 합격 기준을 90%에서 99%로 올리면 재검사 상자는 어떻게 될까요?
3. 합격으로 잘못 보낸 부품의 사진을 직접 열어 보세요. 모델이 왜 놓쳤을까요?
"""
import cv2
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from pathlib import Path

from torch.utils.data import DataLoader
from torchvision import transforms
from torchvision.datasets import ImageFolder

# 경로
base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data" / "parts"
new_dir = base_dir / "data" / "parts_new"
output_dir = base_dir / "outputs"
output_dir.mkdir(exist_ok=True)
model_dir = base_dir / "models"

# 하이퍼 파라미터
EPOCHS = 100
LEARNING_RATE = 0.001
TRAIN_BATCH_SIZE = 32   # 32 / 180
VAL_BATCH_SIZE = 60     # 60 / 60
TEST_BATCH_SIZE = 60    # 60 / 60

# [요구사항]
# 1. `data/parts`로 부품 사진을 분류하는 CNN을 학습하고, 테스트 정확도를 출력하세요.
torch.manual_seed(42)

# Transforms → ImageFolder → DataLoader
train_transform = transforms.Compose([
    # 필요하다면 데이터 증강을 처리
    transforms.ToTensor()
])
val_transform = transforms.Compose([
    transforms.ToTensor()
])
test_transform = transforms.Compose([
    transforms.ToTensor()
])

train_data = ImageFolder(data_dir / "train", transform=train_transform)
val_data = ImageFolder(data_dir / "val", transform=val_transform)
test_data = ImageFolder(data_dir / "test", transform=test_transform)

CLASS_NAMES = np.array(train_data.classes)

train_loader = DataLoader(train_data, batch_size=TRAIN_BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_data, batch_size=VAL_BATCH_SIZE)
test_loader = DataLoader(test_data, batch_size=TEST_BATCH_SIZE)

# 검증과 테스트는 한번에 할거니까 미리 데이터를 추출해둔다
val_images, val_labels = next(iter(val_loader))
test_images, test_labels = next(iter(test_loader))

# 모델
model = nn.Sequential(
    # CNN                                                            # (N, 3, 64, 64)
    nn.Conv2d(3, 16, 3, padding=1),     # (N, 16, 64, 64)
    nn.ReLU(),
    nn.MaxPool2d(2),                                                 # (N, 16, 32, 32)

    nn.Conv2d(16, 32, 3, padding=1),    # (N, 32, 32, 32)
    nn.ReLU(),
    nn.MaxPool2d(2),                                                 # (N, 32, 16, 16)

    # 은닉층
    nn.Flatten(),                                                    # (N, 8192)
    nn.Linear(8192, 128),                         # (N, 128)
    nn.ReLU(),

    # 출력
    nn.Linear(128, 3),                            # (N, 3)
)
criterion = nn.CrossEntropyLoss() # 분류용 손실함수
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

# 학습
train_losses, train_accs, val_losses, val_accs = [], [], [], []
best_loss = float("inf")
patient_count = 0
for epoch in range(1, EPOCHS+1):
    # print(f"{epoch}회 학습 시작")
    model.train()
    train_loss_total, train_correct_count = 0 , 0
    for batch_images, batch_labels in train_loader:
        optimizer.zero_grad()
        batch_scores = model(batch_images)
        batch_loss = criterion(batch_scores, batch_labels)
        batch_loss.backward()
        optimizer.step()
        train_loss_total += batch_loss.item() * len(batch_images) # loss 총량 누적
        train_correct_count += (torch.argmax(batch_scores.detach(), dim=1) == batch_labels).sum() # 카운트 누적
    train_loss = train_loss_total / len(train_data)
    train_acc = train_correct_count / len(train_data)

    model.eval()
    with torch.no_grad():
        val_scores = model(val_images)
        val_loss = criterion(val_scores, val_labels).item()
        val_correct_count = (torch.argmax(val_scores.detach(), dim=1) == val_labels).sum()
        val_acc = val_correct_count / len(val_data)

    # 기록
    print(
        f"{epoch}회 : "
        f"train_loss = {train_loss:.4f}, "
        f"val_loss = {val_loss:.4f}, "
        f"train_acc = {train_acc * 100:.2f}%, "
        f"val_acc = {val_acc * 100:.2f}%"
    )
    train_losses.append(train_loss)
    val_losses.append(val_loss)
    train_accs.append(train_acc)
    val_accs.append(val_acc)

    # 최적의 모델 저장 및 종료 설정
    if val_loss < best_loss: # 더 좋아졌으면
        patient_count = 0
        best_loss = val_loss
        torch.save(model.state_dict(), model_dir / "25_parts.pt")
    else: # 더 좋아지지 않았으면
        patient_count += 1
        print(f"참은 횟수 : {patient_count}번")
        if patient_count == 5: # 다섯번 참았다면 나가세요! (EarlyStopping 효과)
            break

print("학습 완료")
# 저장된 최적의 가중치를 불러와서 복원
model.load_state_dict(torch.load(model_dir / "25_parts.pt", weights_only=True))
model.eval()

# 테스트 후 정확도 출력
with torch.no_grad():
    test_scores = model(test_images)
    test_preds = torch.argmax(test_scores.detach(), dim=1)
    test_correct_count = (test_preds == test_labels).sum()

test_acc = test_correct_count / len(test_data) # 테스트 정확도
print(f"테스트 정확도 = {test_acc * 100:.2f}%")

# 2. 새 사진 30장을 한 장씩 읽어 `normal`, `scratch`, `stain`일 확률을 구하세요.
# [1] glob("*.png")로 다 읽어와서 Pillow or OpenCV로 읽은 뒤 transform에 투입
# [2] ImageFolder/DataLoader를 사용
# → 정답별로 폴더가 나눠져 있을 때 사용하는 방식 (현재 사용이 어려움)
# → ImageFolder는 하위 폴더가 1개라도 있어야 한다는 규칙이 있음
# → parts_new 안에 하위 폴더 없이 이미지가 있으므로 사용이 불가능
# → Custom Dataset + DataLoader를 만들어서 사용한다면 가능

# new_transform = transforms.ToTensor()
new_transform = transforms.Compose([ transforms.ToTensor() ])
# new_data = ImageFolder(new_dir, transform=new_transform)
# new_loader = DataLoader(new_data, batch_size=30)

# new_dir 안에 있는 모든 png를 이름순으로 정렬해서 가지고 오세요
from PIL import Image
new_images = sorted(new_dir.glob("*.png"))
rows = []
for image_path in new_images:
    # pillow 방식 (64, 64, 3)
    # image = Image.open(image_path).convert("RGB")

    # opencv 방식
    image = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR) # (64, 64, 3) BGR
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB) # (64, 64, 3) RGB

    # image = new_transform(image).reshape(1, 3, 64, 64) # PyTorch에서는 (1, 3, 64, 64)
    image = new_transform(image).unsqueeze(0) # 지정된 위치에 차원을 끼워넣는 명령

    # 예측
    with torch.no_grad():
        new_scores = model(image)
        new_probs = torch.softmax(new_scores.detach(), dim=1).flatten() * 100
        new_pred = torch.argmax(new_scores.detach(), dim=1).item()

    # print(
    #     f"이미지 {image_path.name} : "
    #     f"판정 = {CLASS_NAMES[new_pred]} , "
    #     f"(정상={new_probs[0]:.2f}%, "
    #     f"스크래치 = {new_probs[1]:.2f}%, "
    #     f"얼룩 = {new_probs[2]:.2f}%)"
    # )

    # 3. `normal`일 확률로 판정하세요.
    #    - 90% 이상이면 "합격"
    #    - 10% 이하이면 "불합격"
    #    - 그 사이는 "재검사"
    if new_probs[0] >= 90:
        result = "합격"
    elif new_probs[0] <= 10:
        result = "불합격"
    else:
        result = "재검사"
    print(
        f"이미지 {image_path.name} : "
        f"판정 = {result} , "
        f"(정상={new_probs[0]:.2f}%)"
    )

    rows.append([image_path.name, result, new_probs[0].item(), new_probs[1].item(), new_probs[2].item()])

# 4. 사진을 `outputs/25_sorted/` 안의 `합격`, `불합격`, `재검사` 폴더에 복사하세요.
df_report = pd.DataFrame(rows, columns=["파일명", "판정", "정상확률", "스크래치확률", "얼룩확률"])
print("<리포트>")
print(df_report.round(2).to_string(index=False))

# 5. 파일 이름, 확률 3개, 판정을 표로 만들어 `outputs/25_report.csv`로 저장하고, 판정별 개수를 출력하세요.
df_report.to_csv(output_dir / "25_report.csv", index=False, encoding="utf-8-sig")
print(df_report["판정"].value_counts())
print(df_report.groupby("판정").size().sort_values(ascending=False))

# 6. `answer.csv`와 비교해서 "불량인데 합격으로 보낸 부품"과 "정상인데 불합격으로 보낸 부품"이 몇 개인지 구하세요.
df_answer = pd.read_csv(new_dir / "answer.csv", encoding="utf-8-sig")
df_report["정답"] = df_answer["answer"] # 정답 붙이기

# 불량인데 합격으로 보낸 부품
condition = (df_report["정답"] != "normal") & (df_report["판정"] == "합격")
print(f"불량인데 합격처리된 부품 수 = {len(df_report[condition])}")
print(df_report[condition], "\n")

# 정상인데 불합격으로 보낸 부품
condition = (df_report["정답"] == "normal") & (df_report["판정"] == "불합격")
print(f"정상인데 불합격 처리된 부품 수 = {len(df_report[condition])}")
print(df_report[condition], "\n")

# [생각해 볼 것]
# - 학습은 24번 코드를 가져다 고쳐 써도 됩니다. 사진의 색과 크기가 다르니 모델에서 바꿀 곳을 찾으세요.
# - `data/parts_new`에는 종류별 폴더가 없어서 `ImageFolder`를 쓸 수 없습니다. 사진 한 장은 어떻게 읽을까요?
# - 모델은 사진 여러 장을 받습니다. 한 장만 넣을 때는 모양을 어떻게 맞춰야 할까요?
# - 점수를 확률로 바꾸는 방법은 19번에 있습니다.
#
# [추가 질문]
# 1. "불량인데 합격"과 "정상인데 불합격" 중 무엇이 더 큰 문제일까요?
# 2. 합격 기준을 90%에서 99%로 올리면 재검사 상자는 어떻게 될까요?
# 3. 합격으로 잘못 보낸 부품의 사진을 직접 열어 보세요. 모델이 왜 놓쳤을까요?

