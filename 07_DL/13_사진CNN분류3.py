"""
앞서 저장한 정보들을 불러와서 필요한 처리를 수행

- 모델 : models/13_cifar_cnn.keras
- 기록 : models/13_cifar_cnn_history.csv
- 데이터 : data/13_cifar_cnn.npz
"""

# (중요) 경고 제거 설정 (반드시 import tensorflow보다 먼저)
import os
import platform
import logging

import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# - TF_CPP_MIN_LOG_LEVEL : "0"=전부표시, "1"=정보 숨김, "2"=에러만 표시, "3"=전부 숨김
# - TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf

# 경로 설정
from pathlib import Path
root_folder = Path(__file__).resolve().parent
model_folder = root_folder / "models"
data_folder = root_folder / "data"

model_path = model_folder / "13_cifar_cnn.keras"
history_path = model_folder / "13_cifar_cnn_history.csv"
npz_path = data_folder / "13_cifar_cnn.npz"

# 안전장치
if not model_path.is_file():
    raise SystemExit("모델이 존재하지 않습니다")
if not history_path.is_file():
    raise SystemExit("학습 이력이 존재하지 않습니다")
if not npz_path.is_file():
    raise SystemExit("npz 파일이 존재하지 않습니다")

model = tf.keras.models.load_model(model_path)
print("모델을 불러왔습니다")

npz = np.load(npz_path)
print("npz 파일을 불러왔습니다")

X_test = npz["X_test"].astype(np.float32)
y_test = npz["y_test"]

# 데이터셋 순서 : 비행기=0, 자동차=1, 고양이=2, 배=3
CLASS_NAMES = ["비행기", "자동차", "고양이", "배"]

# [요구사항]
# 3. 불러온 학습 모델의 테스트 정확도와 분류 리포트를 출력하세요.
test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
print(f"<학습 모델의 지표>")
print(f"테스트 손실 = {test_loss:.4f}")
print(f"테스트 정확도 = {test_acc * 100:.2f}%")

probs = model.predict(X_test, verbose=0) # 예측
preds = np.argmax(probs, axis=1) # 행방향 가장 큰 확률 위치 추출
print("<분류 리포트>")
print(classification_report(
    y_test, preds,
    # labels=range(len(CLASS_NAMES)), # 순서
    target_names=CLASS_NAMES, # 이름
    zero_division=0,
    digits=4
))

# 시각화
import matplotlib.pyplot as plt
import seaborn as sns
np.set_printoptions(suppress=True) # 과학적 표기법 미사용 (e+01)

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae Taom",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.2,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.figsize": (7, 6),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# 4. 학습·검증 곡선(`outputs/13_cifar_learning.png`),
# 혼동행렬(`outputs/13_cifar_confusion.png`),
# 테스트 오답 사진 최대 8장(`outputs/13_cifar_errors.png`)을 저장하고 화면에 표시하세요.
df_history = pd.read_csv(history_path, encoding="utf-8-sig")
output_folder = root_folder / "outputs"
output_folder.mkdir(exist_ok=True)

# 학습 검증 곡선
fig, axes = plt.subplots(1, 2, figsize=(11,5))

# (좌)
sns.lineplot(data=df_history, x="epoch", y="loss", label="학습 손실", color="blue", ax=axes[0])
sns.lineplot(data=df_history, x="epoch", y="val_loss", label="검증 손실", color="red", ax=axes[0])
axes[0].set_title("손실 변화")
axes[0].set_xlabel("반복 횟수 (Epoch)")
axes[0].set_ylabel("손실 (Loss)")

# (우)
sns.lineplot(data=df_history, x="epoch", y="accuracy", label="학습 정확도", color="blue", ax=axes[1])
sns.lineplot(data=df_history, x="epoch", y="val_accuracy", label="검증 정확도", color="red", ax=axes[1])
axes[1].set_title("정확도 변화")
axes[1].set_xlabel("반복 횟수 (Epoch)")
axes[1].set_ylabel("정확도 (Accuracy)")

plt.tight_layout()
plt.savefig(output_folder / "13_cifar_learning.png")
plt.show()

# 혼동행렬
cm = confusion_matrix(y_test, preds)
df_cm = pd.DataFrame(cm, index=CLASS_NAMES, columns=CLASS_NAMES)
print(df_cm)

chart = sns.heatmap(
    df_cm, annot=True, fmt="d", cmap="Reds", cbar=False,
    square=True, linecolor="gray", linewidth=1
)
chart.set_title("혼동행렬")
chart.set_xlabel("예측")
chart.set_ylabel("실제")
plt.tight_layout()
plt.savefig(output_folder / "13_cifar_confusion.png")
plt.show()

# 오답만 8개 추출
wrong_indices = np.flatnonzero(preds != y_test)[:8]
if len(wrong_indices) == 0:
    print("오답이 없습니다")
    exit(0)

fig, axes = plt.subplots(2, 4, figsize=(12,5))

count = 0
for index in wrong_indices:
    row = count // 4
    col = count % 4
    axes[row][col].axis("off") # 축 제거
    axes[row][col].imshow(X_test[index].astype(np.uint8))
    axes[row][col].set_title(f"정답 : {y_test[index]}, 예측 : {preds[index]}")
    count += 1

plt.tight_layout()
plt.savefig(output_folder / "13_cifar_errors.png")
plt.show()

# [추가 질문]
# 1. `11`번(손글씨 CNN)은 입력 모양이 `(8, 8, 1)`이었지만, 이번 실습의 입력 모양이 `(32, 32, 3)`인 이유는 무엇인가요?
# 2. 혼동행렬과 오답 사진을 보고, 모델이 가장 자주 헷갈리는 조합과 그 이유를 추측해 보세요.