"""
주어진 정보로 집값을 예측하는 회귀 모델 만들기

- 입력(X) : 면적(m²), 역과의 거리(km)
- 정답(y) : 집값(단위 : 천만 원 → 7이면 7천만 원이라는 뜻)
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

# 데이터(X)와 정답(y) 준비
houses = np.array([
    [20, 0.5, 7],
    [20, 1.5, 6],
    [20, 2.5, 5],
    [30, 0.5, 9],
    [30, 1.5, 8],
    [30, 2.5, 7],
    [40, 0.5, 11],
    [40, 1.5, 10],
    [40, 2.5, 9],
], dtype=np.float32)

X = houses[:, :2]   # 행 무관, 2열 앞
y = houses[:, -1]   # 행 무관, 마지막 열
print("X의 모양", X.shape)
print("y의 모양", y.shape)


# [1] 모델 설계 (tf.keras.Sequential)
tf.keras.utils.set_random_seed(42)  # 시드 고정
model = tf.keras.Sequential([
    tf.keras.Input(shape=(2,)),     # 입력층   <----- layer 1
    tf.keras.layers.Dense(1),       # 출력층   <----- layer 2
])
model.summary()     # 요약 정보 확인

# [2] 모델의 학습 방법을 설정 (compile)
# - 어느 도구로 어느 지표를 최소화할 건지 결정
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.01),  # 최적화 도구 (어떤 걸 써야 할 지 모르겠으면 Adam)
    loss="mse",     # MSE(Mean Squared Error)를 최적으로 만들도록 지시
)

# [3] 반복 학습 (fit)
# - 내부적으로 순전파 → 손실 계산 → 역전파 → 경사 하강을 지정한 횟수만큼 반복
# - ML과는 다르게 학습할 때 학습 횟수를 지정
# - 과거 코드 : model.fit(X, y)
# <추가된 항목>
# - epochs : 학습 횟수 (중간 탈출 없이 끝까지 진행)
# - batch_size : 고치기 위해서 한 번에 확인할 정보의 개수
# - verbose : 학습 메세지 표시 여부 (0이면 숨김, 1이면 표시)

history = model.fit(
    X, y, epochs=2000, batch_size=9, verbose=0,
)
print("<학습 완료>")
print("─"*30)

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

# [4] 예측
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

# [5] 모델 저장
from pathlib import Path
model_folder = Path(__file__).resolve().parent / "models"
model_folder.mkdir(exist_ok=True)   # 위 폴더 없으면 만드는 명령어

model_path = model_folder / "02_house.keras"
model.save(model_path)
print("모델 저장 완료")



