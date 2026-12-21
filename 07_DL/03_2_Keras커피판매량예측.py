"""
# 딥러닝 실습 1-2 : 저장된 아이스커피 모델 불러와 분석 및 예측 (Keras)

파일명 : 03_2_Keras커피판매량예측.py

`03_1_Keras커피판매량학습.py`에서 저장한 `models/03_coffee.keras` 모델을 불러와
학습된 파라미터를 분석하고 새로운 날의 판매량을 예측하세요.

[요구사항]
1. `models/03_coffee.keras` 모델을 불러오고 `model.summary()`로 구조를 확인하세요.
2. 불러온 모델의 가중치(`w1`: 기온, `w2`: 할인율)와 편향(`b`)을 꺼내 출력하세요.
3. `new_X` 2건의 예상 판매량을 예측해 출력하세요.

[추가 질문]
1. 학습된 `w1`, `w2`, `b` 값을 볼 때 기온이 1°C 오르면 판매량은 약 몇 잔 변하나요?
2. 저장된 모델을 불러올 때 `compile()`이나 `fit()`을 다시 호출하지 않아도 예측되는 이유는 무엇인가요?
"""

import logging
import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import tensorflow as tf
import numpy as np

from pathlib import Path

model_folder = Path(__file__).resolve().parent / "models"
model_path = model_folder / "03_coffee.keras"

model = tf.keras.models.load_model(model_path)
model.summary()

weights, bias = model.layers[0].get_weights()
print(f"기온 w1 = {weights[0, 0]:.4f}잔/℃")
print(f"할인율 w2 = {weights[1, 0]:.4f}잔/%p")
print(f"편향 b = {bias[0]:.4f}잔")
print("─"*30)

# 예측 대상 2건: [기온(°C), 할인율(%)]
new_X = np.array([
    [22,  5],
    [28, 15],
], dtype=np.float32)

predictions = model.predict(new_X, verbose=0)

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
# print(sales)

X = sales[:, :-1]
y = sales[:, -1]

import pandas as pd
df_result = pd.DataFrame(new_X, columns=["기온", "할인율"])
df_result["예상 판매량"] = predictions.flatten()
print("<예측 결과>")
print(df_result)



