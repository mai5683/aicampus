"""
# 딥러닝 실습 5 : 실제 컬러 사진 4종 CNN 분류 (CIFAR-10)

파일명 : `13_사진CNN분류.py`

CIFAR-10 실제 컬러 사진(32×32 RGB, 4종류: 비행기·자동차·고양이·배)으로 CNN 다중 분류 모델을 학습하고 평가하세요.

[요구사항]
1. `X`, `y`에서 테스트 데이터 20%를 분리한 뒤, 남은 데이터에서 검증 데이터 20%를 추가 분리하세요 (`random_state=42`, 비율 유지).
2. 컬러 사진 4종을 분류하는 CNN 모델을 설계·학습하세요 (`EarlyStopping` 적용).
3. 학습된 모델을 `models/13_cifar_cnn.keras`로 저장하고, 테스트 정확도와 분류 리포트를 출력하세요.
4. 학습·검증 곡선(`outputs/13_cifar_learning.png`), 혼동행렬(`outputs/13_cifar_confusion.png`), 테스트 오답 사진 최대 8장(`outputs/13_cifar_errors.png`)을 저장하고 화면에 표시하세요.

[추가 질문]
1. `11`번(손글씨 CNN)은 입력 모양이 `(8, 8, 1)`이었지만, 이번 실습의 입력 모양이 `(32, 32, 3)`인 이유는 무엇인가요?
2. 혼동행렬과 오답 사진을 보고, 모델이 가장 자주 헷갈리는 조합과 그 이유를 추측해 보세요.
"""

import logging
import os

import pandas as pd
from keras.src.callbacks import early_stopping
from keras.src.layers.activations import activation
from sklearn.model_selection import train_test_split

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import numpy as np
import tensorflow as tf

# 데이터셋 순서 : 비행기=0, 자동차=1, 고양이=3, 배=8
CLASS_NAMES = ["비행기", "자동차", "고양이", "배"]

# CIFAR-10 데이터 불러오기 (4종 × 1,500장 = 6,000장 추출)
# 최초 1회만 `C:\Users\<사용자명>\.keras\datasets`에 저장되며 이후부터는 재사용
(X_all, y_all), _ = tf.keras.datasets.cifar10.load_data()
y_all = y_all.flatten()

X_list, y_list = [], []
for new_label, orig_id in enumerate([0, 1, 3, 8]):
    idx = np.where(y_all == orig_id)[0][:1500]
    X_list.append(X_all[idx])
    y_list.append(np.full(len(idx), new_label, dtype=np.int32))

X = np.concatenate(X_list, axis=0)  # (6000, 32, 32, 3)
y = np.concatenate(y_list, axis=0)  # (6000,)

print("<형태 확인>")
print(f"X = {X.shape} , y = {y.shape}")

# 학습, 검증, 테스트 데이터 분리
# (1) 기존처럼 데이터를 직접 분리 : (학습,검증) / 테스트 → 학습 / 검증 / 테스트
# (2) 인덱스만 계산해서 필터링

# 언제 쓰나?
# - (1)번은 데이터가 수천장 규모이며 추가 정보가 없을 때 (X, y만 있을 때)
# - (2)번은 엮인 데이터가 더 있거나 특정 상황에서의 원본 순서를 알아내야할 때 (X, y 외에 다른 항목이 엮여있을 때)
# - (2)번은 이미지를 중간 저장하는 캐시를 쓰지 않아서 메모리를 더 효율적으로 사용할 수 있다

# (1) X_train_val, y_train_val은 사용하지 않는데도 복사해야하는 문제가 있다
# X_train_val, X_test, y_train_val, y_test = train_test_split(
#     X, y, test_size=0.2, random_state=42, stratify=y
# )
# X_train, X_val, y_train, y_val = train_test_split(
#     X_train_val, y_train_val, test_size=0.2, random_state=42,
#     stratify=y_train_val
# )

# (2)
indices = np.arange(len(y)) # 정답 개수만큼 인덱스 생성
index_train_val, index_test = train_test_split( # 테스트용 인덱스 먼저 분리 (전체에서 균등분배)
    indices, test_size=0.2, random_state=42, stratify=y
)
index_train, index_val = train_test_split( # 검증용 인덱스를 분리 (테스트 빼고 균등분배)
    index_train_val, test_size=0.2, random_state=42, stratify=y[index_train_val]
)

X_train, y_train = X[index_train], y[index_train]   # 학습용 데이터
X_val, y_val = X[index_val], y[index_val]           # 검증용 데이터
X_test, y_test = X[index_test], y[index_test]       # 테스트용 데이터

# TF가 좋아하는 형태의 데이터로 변환
X_train = X_train.astype(np.float32)
X_val = X_val.astype(np.float32)
X_test = X_test.astype(np.float32)

print("<데이터 분리 결과>")
print(f"학습 = {len(X_train)}개 , 검증 = {len(X_val)}개, 테스트 = {len(X_test)}개")

# 학습 모델 설계 및 방법 설정, 학습
model = tf.keras.Sequential([
    tf.keras.Input(shape=(32, 32, 3)), # 입력
    tf.keras.layers.Rescaling(1 / 255), # 리스케일링

    # CNN 처리 로직 ([16특징 → 압축] → [32특징 → 압축] → [64특징 → 압축] → [128특징 → 압축])
    tf.keras.layers.Conv2D(16, 3, padding="same", activation="relu"),
    tf.keras.layers.MaxPooling2D(2),

    tf.keras.layers.Conv2D(32, 3, padding="same", activation="relu"),
    tf.keras.layers.MaxPooling2D(2),

    tf.keras.layers.Conv2D(64, 3, padding="same", activation="relu"),
    tf.keras.layers.MaxPooling2D(2),

    # tf.keras.layers.Conv2D(128, 3, padding="same", activation="relu"),
    # tf.keras.layers.MaxPooling2D(2),

    # Dense 평탄화
    tf.keras.layers.Flatten(), # 펼치고
    tf.keras.layers.Dense(64, activation="relu"), # 받고

    tf.keras.layers.Dense(len(CLASS_NAMES), activation="softmax") # 다중분류 출력
])

print("모델 생성 완료")
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss="sparse_categorical_crossentropy", # 라벨형 정답지일 경우
    # loss="categorical_crossentropy", # 원핫 벡터가 정답지일 경우
    metrics=["accuracy"]
)

early_stopping = tf.keras.callbacks.EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True,
)

history = model.fit(
    X_train, y_train, # 학습 데이터
    validation_data=(X_val, y_val), # 검증 데이터
    epochs=100,
    batch_size=64,
    shuffle=True,
    callbacks=[early_stopping],
    verbose=2
)
print("학습 완료")

# 모델 저장
from pathlib import Path
root_folder = Path(__file__).resolve().parent
model_folder = root_folder / "models"
model_path = model_folder / "13_cifar_cnn.keras"

model.save(model_path)
print("모델 저장이 완료되었습니다")

# 데이터 저장 (npz)
data_folder = root_folder / "data"
npz_path = data_folder / "13_cifar_cnn.npz"

np.savez_compressed(
    npz_path,
    X_train=X_train, y_train=y_train,
    X_val=X_val, y_val=y_val,
    X_test=X_test, y_test=y_test,
    index_train=index_train,
    index_val=index_val,
    index_test=index_test
)
print("데이터 압축 저장 완료")

# 이력 저장 (csv)
history_path = model_folder / "13_cifar_cnn_history.csv"
df_history = pd.DataFrame(history.history)
df_history["epoch"] = np.arange(1, len(df_history)+1)

df_history.to_csv(history_path, encoding="utf-8-sig", index=False)
print("이력 저장 완료")