"""
# 딥러닝 실습 1-1 : 아이스커피 판매량 회귀 모델 학습 및 저장 (Keras)

파일명 : 03_1_Keras커피판매량학습.py

주어진 카페의 기온(°C)·할인율(%)별 일일 아이스커피 판매량(잔) 데이터(9건)로
Keras 회귀 모델을 학습하고 모델 파일을 저장하세요.

[요구사항]
1. `sales`에서 입력 특징(`X`: 기온, 할인율)과 정답(`y`: 판매량)을 분리하세요.
2. Keras 회귀 모델을 설계(`Sequential`)·설정(`compile`)하고 학습(`fit`)하세요.
3. 학습된 모델의 가중치(`w1`, `w2`)와 편향(`b`)을 출력하세요.
4. 기존 데이터(sales)에 대한 예측값과 실제 판매량의 오차를 비교 표(DataFrame)로 출력하세요.
5. 학습된 모델을 `models/03_coffee.keras`로 저장하세요.

[추가 질문]
1. 이 문제의 출력층에 활성화 함수를 추가해야할까요?
2. `LEARNING_RATE`를 `0.001`로 줄이면 1,000 epoch 뒤 학습 결과는 어떻게 달라지나요?
3. 에폭별 손실 곡선을 확인할 수 있을까요?
"""

import logging
import os
from pathlib import Path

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

# 카페 판매 데이터 9건: [기온(°C), 할인율(%), 판매량(잔)]
sales = np.array([
    [20,  0,  70], [20, 10,  90], [20, 20, 110],
    [25,  0,  85], [25, 10, 105], [25, 20, 125],
    [30,  0, 100], [30, 10, 120], [30, 20, 140],
], dtype=np.float32)

X = sales[:, :-1]
y = sales[:, -1]

model = tf.keras.Sequential([
    tf.keras.Input(shape=(2,)),
    tf.keras.layers.Dense(1)
])
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.01),
    loss="mse"
)

history = model.fit(
    X, y, epochs=EPOCHS, batch_size=BATCH_SIZE, verbose=0
)
print("<학습 완료>")
print("─"*30)

weights, bias = model.layers[0].get_weights()
print(f"기온 w1 = {weights[0, 0]:.4f}잔/℃")
print(f"할인율 w2 = {weights[1, 0]:.4f}잔/%p")
print(f"편향 b = {bias[0]:.4f}잔")
print("─"*30)

# 모델 저장 폴더 준비
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
models_dir.mkdir(exist_ok=True)

model_path = models_dir / "03_coffee.keras"
model.save(model_path)
print("모델 저장 완료")


