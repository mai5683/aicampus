"""
9번부터 한 번도 쓰지 않았던 테스트용 이미지를 불러와서
10번에서 만든 Dense방식, 11번에서 만든 CNN방식으로 예측하도록 지시 후 지표 비교

[확인해야 할 항목]
1. 테스트 정확도 및 분류 리포트 (정밀도, 재현율, F1점수)
2. 혼동행렬(confusion matrix)
3. 오답 이미지의 시각화

학습 없이 저장된 모델(.keras)과 데이터(.npz)를 불러와서 처리
"""

# (중요) 경고 제거 설정 (반드시 import tnesorflow보다 위에 써야 한다.)
import os
import tensorflow as tf
import logging
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# TF_CPP_MIN_LOG_LEVEL : "0"= 전부 표시, "1"= 정보 숨김, "2"= 에러만 표시, "3"= 전부 숨김
# TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 경로 설정 및 파일 불러오기
from pathlib import Path

root_folder = Path(__file__).resolve().parent

data_folder = root_folder / "data"
data_path = data_folder / "digits.npz"
if not data_path.is_file():
    raise SystemExit("먼저 데이터 생성이 필요합니다.")

model_folder = root_folder / "models"
dense_model_path = model_folder / "10_dense.keras"
cnn_model_path = model_folder / "11_cnn.keras"
if not dense_model_path.is_file():
    raise SystemExit("Dense 모델이 존재하지 않습니다.")
if not cnn_model_path.is_file():
    raise SystemExit("CNN 모델이 존재하지 않습니다.")

# 모델 불러오기
dense_model = tf.keras.models.load_model(dense_model_path)
cnn_model = tf.keras.models.load_model(cnn_model_path)

# 테스트 데이터를 npz에서 추출
package = np.load(data_path)
X_test_raw = package["X_test"]  # 주의 : Dense와 CNN이 요구하는 X 형태가 다름
y_test = package["y_test"]

# (추가) X_test_raw를 특정 방향으로 이동시켰을 때 어떻게 되는지...
# X_test_raw = np.roll(X_test_raw, 1, axis=1)   # 아래로 한 칸 (행 방향 ↓ / 개수, 높이, 너비)
# X_test_raw = np.roll(X_test_raw, -1, axis=1)   # 위로 한 칸 (행 방향 ↑ / 개수, 높이, 너비)
# X_test_raw = np.roll(X_test_raw, -1, axis=2)   # 좌측으로 한 칸 (열 방향 ← / 개수, 높이, 너비)
# X_test_raw = np.roll(X_test_raw, 1, axis=2)   # 우측으로 한 칸 (열 방향 → / 개수, 높이, 너비)
# X_test_raw[:, :, 0] = 0        # 맨 왼쪽 칸에 0을 넣어서 회전한 이미지 제거

# Dense 예측 (형태 변환 없이 그대로 넣어서 예측)
dense_probs = dense_model.predict(X_test_raw, verbose=0)
# print(dense_probs)
dense_preds = np.argmax(dense_probs, axis=1)
# print(dense_preds)

# CNN 예측 (컬러 채널을 하나 추가해서 예측)
X_test_reshape = X_test_raw.reshape(-1, 8, 8, 1)
cnn_probs = cnn_model.predict(X_test_reshape, verbose=0)
cnn_preds = np.argmax(cnn_probs, axis=1)


# [확인해야 할 항목]

# 1. 테스트 정확도 및 분류 리포트 (정밀도, 재현율, F1점수)
# - 정답 : y_test, 예측 : dense_preds
print("<Dense 방식의 분류 리포트>")
print(classification_report(
    y_test, dense_preds,
    # labels=list(range(10)),
    zero_division=0,
    digits=4
))
print("─"*50)

print("<CNN 방식의 분류 리포트>")
print(classification_report(
    y_test, cnn_preds,
    # labels=list(range(10)),
    zero_division=0,
    digits=4
))
print("─"*50)


# 2. 혼동행렬(confusion matrix)
dense_cm = confusion_matrix(y_test, dense_preds, labels=list(range(10)))
df_dense_cm = pd.DataFrame(dense_cm, index=list(range(10)), columns=list(range(10)))
print("<Dense 방식의 혼동행렬>")
print(df_dense_cm)
print("─"*50)

cnn_cm = confusion_matrix(y_test, cnn_preds, labels=list(range(10)))
df_cnn_cm = pd.DataFrame(cnn_cm, index=list(range(10)), columns=list(range(10)))
print("<CNN 방식의 혼동행렬>")
print(df_cnn_cm)

# 시각화
import matplotlib.pyplot as plt
import seaborn as sns
np.set_printoptions(suppress=True) # 과학적 표기법 미사용 (e+01)

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.labelweight": "bold",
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

fig, axes = plt.subplots(1, 2, figsize=(11, 5))

# (좌) Dense 혼동행렬, (우) CNN 혼동행렬
# (좌) Dense 혼동행렬
chart = sns.heatmap(
    df_dense_cm, annot=True, fmt="d",
    cmap="Grays", cbar=False,
    linewidths=0.5, linecolor="gray",
    square=True, ax=axes[0]
)
chart.set_title("Dense방식")
chart.set_xlabel("예측")
chart.set_ylabel("실제")

# (우) CNN 혼동행렬
chart = sns.heatmap(
    df_cnn_cm, annot=True, fmt="d",
    cmap="Grays", cbar=False,
    linewidths=0.5, linecolor="gray",
    square=True, ax=axes[1]
)
chart.set_title("CNN방식")
chart.set_xlabel("예측")
chart.set_ylabel("실제")


# plt.tight_layout()
# plt.show()


# 3. 오답 이미지의 시각화
dense_wrong_indices = np.flatnonzero(y_test != dense_preds)[:12]
cnn_wrong_indices = np.flatnonzero(y_test != cnn_preds)[:12]

# Dense 시각화
if len(dense_wrong_indices) > 0:
    row, col = 0, 0
    fig, axes = plt.subplots(2, 6, figsize=(15, 6))
    for idx in dense_wrong_indices:
            chart = sns.heatmap(
                X_test_raw[idx],
                cmap="Grays", vmin=0, vmax=15,
                cbar=False, xticklabels=False, yticklabels=False,
                square=True, ax=axes[row][col]
            )
            chart.set_title(f"실제 : {y_test[idx]}, 예측 : {dense_preds[idx]}")
            col += 1
            if col > 5:
                col = 0
                row += 1

    plt.suptitle("Dense 방식의 오탐 사례", fontsize=30)
    plt.tight_layout()
    plt.show()

# CNN 시각화
if len(cnn_wrong_indices) > 0:
    row, col = 0, 0
    fig, axes = plt.subplots(2, 6, figsize=(15, 6))
    for idx in cnn_wrong_indices:
            chart = sns.heatmap(
                X_test_raw[idx],
                cmap="Grays", vmin=0, vmax=15,
                cbar=False, xticklabels=False, yticklabels=False,
                square=True, ax=axes[row][col]
            )
            chart.set_title(f"실제 : {y_test[idx]}, 예측 : {cnn_preds[idx]}")
            col += 1
            if col > 5:
                col = 0
                row += 1

    plt.suptitle("CNN 방식의 오탐 사례", fontsize=30)
    plt.tight_layout()
    plt.show()





