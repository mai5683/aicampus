"""
# 딥러닝 실습 4-1 : 실제 유방암 데이터 이진 분류 모델 학습 및 저장 (Normalization + Keras)

파일명 : `07_1_유방암분류학습.py`

scikit-learn 내장 실제 의료 데이터 `load_breast_cancer()`(569명 × 특징 30개, `0=악성(암)`, `1=양성(정상)`)로 Keras 이진 분류 모델을 학습하고, 모델·데이터·학습 기록을 저장하세요.

[요구사항]
1. `X`(569, 30)와 `y`(569,)를 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 분류 비율 유지).
2. `Normalization()` 레이어(`X_train` 기준 `adapt`)와 은닉층 2개(`Dense(32, relu)` -> `Dense(16, relu)`)를 포함한 이진 분류 모델을 설계(`summary()` 출력)·설정하고, `validation_data`를 넣어 학습한 뒤 `model.evaluate()`로 테스트 손실과 정확도를 출력하세요.
3. 학습된 모델을 `models/07_breast_cancer.keras`로 저장하세요.
4. 원본 데이터(특징 30개 + `target`)는 `models/07_breast_cancer_data.csv`, 에폭별 학습 기록(`history.history` + `epoch`)은 `models/07_breast_cancer_history.csv`로 저장하세요.

[추가 질문]
1. 이 데이터에서 `Normalization()` 층을 주석 처리하고 학습시키면 테스트 정확도가 어떻게 달라지며, 왜 이런 차이가 생길까요?
2. `norm.adapt()`에 전체 `X`가 아니라 반드시 `X_train`만 넣어야 하는 이유는 무엇인가요?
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

# 기본 학습 설정 (하이퍼 파라미터)
EPOCHS = 200
BATCH_SIZE = 32
LEARNING_RATE = 0.001

# 저장 폴더 준비
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
models_dir.mkdir(exist_ok=True)

# 실제 위스콘신 유방암 데이터 불러오기 (569건 × 특징 30개, 결측치 없음)
# target: 0 = malignant(악성, 암), 1 = benign(양성, 정상)
cancer = load_breast_cancer()

# 특징과 정답 , 학습/테스트 분리
X = cancer.data.astype(np.float32)
y = cancer.target.astype(np.float32)
feature_names = list(cancer.feature_names)

print(f"특징 형태 = {X.shape}, 정답 형태 = {y.shape}")

# [요구사항]
# 1. `X`(569, 30)와 `y`(569,)를 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 분류 비율 유지).
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 2. `Normalization()` 레이어(`X_train` 기준 `adapt`)와
# 은닉층 2개(`Dense(32, relu)` -> `Dense(16, relu)`)를 포함한
# 이진 분류 모델을 설계(`summary()` 출력)·설정하고,
# `validation_data`를 넣어 학습한 뒤 `model.evaluate()`로 테스트 손실과 정확도를 출력하세요.
norm = tf.keras.layers.Normalization()
norm.adapt(X_train)

model = tf.keras.Sequential([
    tf.keras.Input(shape=(30,)),                             #입력층
    norm,                                                    #표준화 처리층
    tf.keras.layers.Dense(32, activation="relu"),       #은닉 1층 (32,)
    tf.keras.layers.Dense(16, activation="relu"),       #은닉 2층 (16,)
    tf.keras.layers.Dense(1, activation="sigmoid"),     #출력층
])
print("모델 생성 완료")
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="binary_crossentropy",
    metrics=["accuracy"]
)
print("학습 방법 지정 완료")

history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    verbose=1
)
print("학습 완료")

test_loss, test_acc = model.evaluate(X_test, y_test, verbose=1)
print(f"테스트 손실 = {test_loss:.4f}")
print(f"테스트 정확도 = {test_acc*100:.2f}%")
print(f"학습 손실 변화 = {history.history["loss"][0]:.4f} → {history.history["loss"][-1]:.4f}")
print(f"학습 정확도 변화 = {history.history["accuracy"][0]*100:.2f}% → {history.history["accuracy"][-1]*100:.2f}%")

# 3. 학습된 모델을 `models/07_breast_cancer.keras`로 저장하세요.
model_path = models_dir / "07_breast_cancer.keras"
model.save(model_path)
print("모델 저장 완료")

# 4. 원본 데이터(특징 30개 + `target`)는 `models/07_breast_cancer_data.csv`,
# 에폭별 학습 기록(`history.history` + `epoch`)은 `models/07_breast_cancer_history.csv`로 저장하세요.
data_path = models_dir / "07_breast_cancer_data.csv"
history_path = models_dir / "07_breast_cancer_history.csv"

df_data = pd.DataFrame(X, columns=feature_names)
df_data["target"] = y.astype(int)
df_data.to_csv(data_path, encoding="utf-8-sig", index=False)
print("데이터 저장 완료")

df_history = pd.DataFrame(history.history) # loss, val_loss, accuracy, val_accuracy
df_history["epoch"] = np.arange(1, len(df_history)+1)
df_history.to_csv(history_path, encoding="utf-8-sig", index=False)
print("학습 이력 저장 완료")

# [추가 질문]
# 1. 이 데이터에서 `Normalization()` 층을 주석 처리하고 학습시키면 테스트 정확도가 어떻게 달라지며, 왜 이런 차이가 생길까요?
#   → 학습이 불안정해지고 정확도가 떨어집니다.
#   → 특징마다 수치 범위 차이가 크기 때문에 이대로 학습을 하면 몇 개의 특징이 대부분의 학습에 영향을 미칩니다
# 2. `norm.adapt()`에 전체 `X`가 아니라 반드시 `X_train`만 넣어야 하는 이유는 무엇인가요?
#   → 표준화에 테스트 데이터가 들어가면 결과 지표를 믿을 수 없게 된다 (신뢰가 떨어짐)
#   → 이러한 현상을 데이터 누수(Data Leakage)라고 합니다






