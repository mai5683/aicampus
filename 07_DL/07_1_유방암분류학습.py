"""
# 딥러닝 실습 4-1 : 실제 유방암 데이터 이진 분류 모델 학습 및 저장 (Normalization + Keras)

파일명 : `07_1_유방암분류학습.py`

scikit-learn 내장 실제 의료 데이터 `load_breast_cancer()`(569명 × 특징 30개, `0=악성(암)`,
`1=양성(정상)`)로 Keras 이진 분류 모델을 학습하고, 모델·데이터·학습 기록을 저장하세요.
"""


import logging
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

tf.keras.utils.set_random_seed(42)

# 기본 학습 설정
EPOCHS = 100
BATCH_SIZE = 32
LEARNING_RATE = 0.001

# 저장 폴더 준비
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
models_dir.mkdir(exist_ok=True)

# 실제 위스콘신 유방암 데이터 불러오기 (569건 × 특징 30개, 결측치 없음)
# target: 0 = malignant(악성, 암), 1 = benign(양성, 정상)
cancer = load_breast_cancer()


# 1. `X`(569, 30)와 `y`(569,)를 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 분류 비율 유지).
X = cancer.data
y = cancer.target
# print(f"특징 = {X.shape}, 정답 = {y.shape}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
# print(f"분할 결과 : 학습 = {len(X_train)}건, 테스트 = {len(X_test)}건")

# 2. `Normalization()` 레이어(`X_train` 기준 `adapt`)와 은닉층 2개(`Dense(32, relu)`
#    -> `Dense(16, relu)`)를 포함한 이진 분류 모델을 설계(`summary()` 출력)·설정하고,
#    `validation_data`를 넣어 학습한 뒤 `model.evaluate()`로 테스트 손실과 정확도를 출력하세요.
norm = tf.keras.layers.Normalization()
norm.adapt(X_train)

model = tf.keras.Sequential([
    # tf.keras.Input(shape=(30,)),
    tf.keras.Input(shape=(X_train.shape[1],)),
    norm,
    tf.keras.layers.Dense(32, activation="relu"),
    tf.keras.layers.Dense(16, activation="relu"),
    tf.keras.layers.Dense(1, activation="sigmoid")
])

print("<모델 구조 확인>")
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="binary_crossentropy",
    metrics=["accuracy"])

history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    verbose=0
)

print("<모델 학습 결과>")
test_loss, test_acc = model.evaluate(X_test, y_test)
print(f"테스트 손실 = {test_loss:.4f}")
print(f"테스트 정확도 = {test_acc*100:.2f}%")
print()

# 3. 학습된 모델을 `models/07_breast_cancer.keras`로 저장하세요.
model_path = models_dir / "07_breast_cancer.keras"
model.save(model_path)
print("모델 저장 완료")

# 4. 원본 데이터(특징 30개 + `target`)는 `models/07_breast_cancer_data.csv`,
#    에폭별 학습 기록(`history.history` + `epoch`)은 `models/07_breast_cancer_history.csv`로 저장하세요.
# print(cancer.feature_names)
df_data = pd.DataFrame(X, columns=cancer.feature_names)
df_data["target"] = y

data_path = models_dir / "07_breast_cancer_data.csv"
df_data.to_csv(data_path, index=False, encoding="utf-8-sig")

history_path = models_dir / "07_breast_cancer_history.csv"
df_history = pd.DataFrame(history.history)
df_history["epoch"] = np.arange(1, len(df_history)+1)
df_history.to_csv(history_path, index=False, encoding="utf-8-sig")

# [추가 질문]
# 1. 이 데이터에서 `Normalization()` 층을 주석 처리하고 학습시키면 테스트 정확도가 어떻게 달라지며, 왜 이런 차이가 생길까요?
# 2. `norm.adapt()`에 전체 `X`가 아니라 반드시 `X_train`만 넣어야 하는 이유는 무엇인가요?