# 3번에서 저장한 모델로 내가 만든 이미지를 판정

from pathlib import Path
root_folder = Path(__file__).resolve().parent
model_folder = root_folder / "models"
data_folder = root_folder / "data"
output_folder = root_folder / "outputs"

model_path = model_folder / "21_cnn.pt"
history_path = model_folder / "21_cnn_history.csv"
data_path = model_folder / "21_cnn_data.npz"

number_path = data_folder / "number.png"

# 안전장치
if not model_path.is_file():
    raise SystemExit("모델이 존재하지 않습니다")

import torch
import torch.nn as nn

# 모델 복원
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
model.load_state_dict(torch.load(model_path, weights_only=True)) # 가중치 복원
model.eval() # 평가모드 ON

# opencv로 data/number.png를 읽어서 예측하도록 코드 작성
import cv2
import numpy as np

# 이미지 읽기
image = cv2.imdecode(
    np.fromfile(number_path, dtype=np.uint8),
    cv2.IMREAD_GRAYSCALE #읽을 때부터 흑백으로
)
image = cv2.resize(image, (8,8), interpolation=cv2.INTER_AREA)
image_arr = image.astype(np.float32) / 255.0 # 이미지 표준화까지

# 읽은 이미지를 Tensor로 변환 (데이터 순서까지 맞춰준다)
new_X = torch.tensor(image_arr, dtype=torch.float32).reshape(1, 1, 8, 8)

# 예측
with torch.no_grad():
    new_scores = model(new_X)

# print(new_scores) # 각 숫자에 대한 점수 배열
new_probs = torch.softmax(new_scores, dim=1)
# print(new_probs.numpy()) # 각 숫자에 대한 확률 배열
new_preds = torch.argmax(new_probs, dim=1)
print("예측", new_preds.item())
print("확률", new_probs[0, new_preds].item())

# 차트에 imshow 기능을 써서 이미지를 표시 (Seaborn에서 불가능)
import matplotlib.pyplot as plt
plt.figure(figsize=(5, 5))
plt.imshow(image_arr, cmap="gray", vmin=0, vmax=1)
plt.axis("off")
plt.tight_layout()
plt.show()


