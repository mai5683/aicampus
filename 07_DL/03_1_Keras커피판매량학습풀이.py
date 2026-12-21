"""
# 딥러닝 실습 1-1 : 아이스커피 판매량 회귀 모델 학습 및 저장 (Keras)

파일명 : 03_1_Keras커피판매량학습.py

주어진 카페의 기온(°C)·할인율(%)별 일일 아이스커피 판매량(잔) 데이터(9건)로
Keras 회귀 모델을 학습하고 모델 파일을 저장하세요.

[요구사항]
1. `sales`에서 입력 특징(`X`: 기온, 할인율)과 정답(`y`: 판매량)을 분리하세요.
2. Keras 회귀 모델을 설계(`Sequential`)·설정(`compile`)하고 학습(`fit`)하세요.
3. 학습된 모델의 가중치(`w1`, `w2`)와 편향(`b`)을 출력하세요.
4. 기존 데이터(`sales`)에 대한 예측값과 실제 판매량의 오차를 비교 표(`DataFrame`)로 출력하세요.
5. 학습된 모델을 `models/03_coffee.keras`로 저장하세요.

[추가 질문]
1. 이 문제의 출력층에 활성화 함수를 추가해야할까요?
 → 범위가 넓은 연속 숫자를 맞추는 회귀이므로 출력층에 활성화 함수를 붙이면 안된다.
2. `LEARNING_RATE`를 `0.001`로 줄이면 1,000 epoch 뒤 학습 결과는 어떻게 달라지나요?
 → 실제 정답에 다가가는 속도가 느려서 학습 뒤에 큰 손실이 발생
3. 에폭별 손실 곡선을 확인할 수 있을까요?
 → model.fit()의 결과로 매 에폭별 정보가 담긴 데이터가 반환되므로 이를 분석하여 처리할 수 있습니다.
"""

import logging
import os
from pathlib import Path

import pandas as pd
from keras.src.utils.summary_utils import weight_memory_size

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import numpy as np
import tensorflow as tf

tf.keras.utils.set_random_seed(42)

# 기본 학습 설정
EPOCHS = 1000
BATCH_SIZE = 9
LEARNING_RATE = 0.5

# 모델 저장 폴더 준비
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
models_dir.mkdir(exist_ok=True)

# 카페 판매 데이터 9건: [기온(°C), 할인율(%), 판매량(잔)]
sales = np.array([
    [20,  0,  70], [20, 10,  90], [20, 20, 110],
    [25,  0,  85], [25, 10, 105], [25, 20, 125],
    [30,  0, 100], [30, 10, 120], [30, 20, 140],
], dtype=np.float32)

# 1. `sales`에서 입력 특징(`X`: 기온, 할인율)과 정답(`y`: 판매량)을 분리하세요.
# - X = sales[["기온", "할인율"]] # 현재 준비된 데이터와 맞지 않음
X = sales[:, :-1]   # 맨 뒷열 빼고
y = sales[:, -1]    # 맨 뒷열만
print(f"X = {X.shape}, y = {y.shape}")

# 2. Keras 회귀 모델을 설계(`Sequential`)·설정(`compile`)하고 학습(`fit`)하세요.
model = tf.keras.Sequential([
    tf.keras.Input(shape=(2,)),     # 입력층 (특징2개 : 기온, 할인율)
    tf.keras.layers.Dense(1)        # 출력층 (뉴런1개, 회귀기 때문에 활성화 함수 없음)
])
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE), # 최적화도구
    loss="mse", # 손실지표종류
    # metrics=["mae", "accuracy"]
)

history = model.fit(X, y, epochs=EPOCHS, batch_size=BATCH_SIZE, verbose=1)

# history에는 매 에폭별 상황에 대한 정보가 존재합니다.
# - compile에서 아무 옵션도 지정하지 않으면 loss만 확인 가능 (MSE)
# - 다른정보를 보고싶다면 compile 시 metrics 옵션을 추가해야 합니다. (ex : metrics=["mae", accuracy"])
loss_history = history.history["loss"]

# loss_history에서 100번 단위로만 출력
for epoch in [0, 99, 199, 299, 399, 499, 599, 699, 799, 899, 999]:
    print(f"{epoch:4d} 번째 에폭의 손실 = {loss_history[epoch]:.6f}")

# 3. 학습된 모델의 가중치(`w1`, `w2`)와 편향(`b`)을 출력하세요.
# - 과거 : model.coefs_ , model.intercepts_
weights, bias = model.layers[0].get_weights()
print(f"기온 가중치 = {weights[0, 0]:.4f}")
print(f"할인율 가중치 = {weights[1, 0]:.4f}")
print(f"편향 = {bias[0]:.4f}")

# 4. 기존 데이터(`sales`)에 대한 예측값과 실제 판매량의 오차를 비교 표(`DataFrame`)로 출력하세요.
preds = model.predict(X).flatten()
df_analysis = pd.DataFrame({
    "기온" : X[:, 0].astype(int),
    "할인율" : X[:, 1].astype(int),
    "실제" : y.astype(int),
    "예측" : np.round(preds, 2),
    "오차" : np.round(preds - y, 2)
})
print("<예측과 실제 차이 비교>")
# print(df_analysis, "\n")
print(df_analysis.to_string(index=False), "\n") # 문자열로 변경 (인덱스 미포함)

# 5. 학습된 모델을 `models/03_coffee.keras`로 저장하세요.
model_path = models_dir / "03_coffee.keras"
model.save(model_path)
print("모델이 저장되었습니다")

# 차트 출력
import seaborn as sns
import matplotlib.pyplot as plt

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

# 에폭별 손실에 대한 DataFrame 생성
df_history = pd.DataFrame({
    "반복횟수" : range(1, EPOCHS + 1),
    "손실" : loss_history # history.history["loss"]
})

# 라인 차트
chart = sns.lineplot(
    data=df_history,
    x="반복횟수",
    y="손실",
    errorbar=None,
    linewidth=1,
    color="black"
)

chart.set_title("아이스커피 판매량 학습 손실 시각화")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("손실(MSE)")

plt.tight_layout()
plt.show()



