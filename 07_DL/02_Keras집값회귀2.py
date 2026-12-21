"""
저장된 Keras 모델을 불러 와서 예측
"""

# (중요) 경고 제거 설정 (반드시 import tnesorflow보다 위에 써야 한다.)
import os
import platform
import logging

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# TF_CPP_MIN_LOG_LEVEL : "0"= 전부 표시, "1"= 정보 숨김, "2"= 에러만 표시, "3"= 전부 숨김
# TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)


# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf
import numpy as np

# 모델을 불러 와서 정보를 확인하고 신규 데이터의 결과를 예측
from pathlib import Path
model_folder = Path(__file__).resolve().parent / "models"
model_path = model_folder / "02_house.keras"

model = tf.keras.models.load_model(model_path)  # 모델을 경로로부터 불러 오는 코드 (앞에서 이미 학습된 상태)
model.summary()     # 요약 정보 확인


# 학습 결과 (가중치, 편향) 미리 확인
# - 과거 : model.coefs_, model.intercepts_로 확인
# - 현재 : weights, bias = model.layers[0].get_weights()
weights, bias = model.layers[0].get_weights()
# print(weights)
# print(type(weights))
# print(bias)
# print(type(bias))
print(f"면적 가중치 w1 = {weights[0, 0]:.4f}")
print(f"면적 가중치 w2 = {weights[1, 0]:.4f}")
print(f"편향 b = {bias[0]:.4f}")
print("─"*30)

# 예측
new_X = np.array([
    [25, 1.0],   # 25m², 1.0km
    [35, 2.0]    # 35m², 2.0km
], dtype=np.float32)  # dtype=np.float32 : Tensorflow가 기본적으로 사용

# verbose=0으로 진행바 제거 가능
# 결과는 (None, 1) 형태로 나옴  → None은 입력값에 따라 달라진다.
predictions = model.predict(new_X, verbose=0)
# print(predictions)
# print(type(predictions))

# 결과 출력
import pandas as pd
df_result = pd.DataFrame(new_X, columns=["면적", "거리"])
df_result["예상가"] = predictions.flatten()
print("<예측 결과>")
print(df_result)



