"""
# 딥러닝 실습 6 : 컬러(RGB) 교통표지판 4종 CNN 분류 (Keras)

파일명 : `14_컬러표지판CNN분류.py`

`data/signs_rgb.npz`에 저장된 32×32 컬러(RGB) 교통표지판 1,200장(정지·금지·주의·안내)으로 CNN 다중 분류 모델을 학습하고, 저장한 모델을 다시 불러와 새 표지판 4장을 판정하세요.

[요구사항]
1. `X`, `y`를 학습 / 검증 / 테스트로 3분할하세요 (`random_state=42`, 비율 유지).
2. 컬러 표지판 4종을 분류하는 CNN 모델을 설계·학습하세요 (`EarlyStopping` 적용).
3. 테스트 정확도와 분류 리포트(`CLASS_NAMES` 적용)를 출력하고, 학습·검증 곡선(`outputs/14_sign_learning.png`)과 혼동행렬(`outputs/14_sign_confusion.png`)을 저장하세요.
4. 모델을 `models/14_sign_cnn.keras`로 저장한 뒤 다시 불러와 `new_X` 4장을 판정하고, 결과를 `outputs/14_sign_predict.png`로 저장해 화면에 표시하세요.
5. [도전 과제] 최고 확률이 80% 미만이면 `"판단 보류"`로 처리하고, `new_X`의 밝기를 35%로 낮춘 어두운 표지판에서 예측이 어떻게 달라지는지 확인하세요.

[추가 질문]
1. `11`번(손글씨 CNN)은 입력 채널이 `1`이었지만 이번 실습에서 `3`인 이유는 무엇인가요?
2. `정지`와 `금지` 표지판은 색이 비슷한데, CNN은 무엇을 보고 둘을 구분할까요?
3. 데이터를 `학습 / 검증 / 테스트` 3분할로 나누는 이유는 무엇인가요?
4. 어두운 표지판에서 확률이 떨어지거나 틀린다면, 어떻게 개선할 수 있을까요?
"""

# (중요) 경고 제거 설정 (반드시 import tensorflow보다 먼저)
import os
import platform
import logging

import pandas as pd

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# - TF_CPP_MIN_LOG_LEVEL : "0"=전부표시, "1"=정보 숨김, "2"=에러만 표시, "3"=전부 숨김
# - TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf

from pathlib import Path
import numpy as np
from sklearn.model_selection import train_test_split

CLASS_NAMES = ["정지", "금지", "주의", "안내"]

data_path = Path(__file__).resolve().parent / "data" / "signs_rgb.npz"
if not data_path.is_file():
    raise SystemExit("npz 파일을 먼저 추가하세요")

data = np.load(data_path)
X = data["X"].astype(np.float32)         # (1200, 32, 32, 3)
y = data["y"]                            # (1200,)
new_X = data["new_X"].astype(np.float32) # (4, 32, 32, 3)
new_y = data["new_y"]                    # (4,)

# 하이퍼 파라미터 설정
EPOCHS = 100
BATCH_SIZE = 64
LEARNING_RATE = 0.001

# [요구사항]
# 1. `X`, `y`를 학습 / 검증 / 테스트로 3분할하세요 (`random_state=42`, 비율 유지).
X_train_val, X_test, y_train_val, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
X_train, X_val, y_train, y_val = train_test_split(
    X_train_val, y_train_val, test_size=0.2, random_state=42, stratify=y_train_val
)

print("<데이터 분리 결과>")
print(f"학습 데이터 : {X_train.shape} | 클래스별 개수 : {np.bincount(y_train)}")
print(f"검증 데이터 : {X_val.shape} | 클래스별 개수 : {np.bincount(y_val)}")
print(f"테스트 데이터 : {X_test.shape} | 클래스별 개수 : {np.bincount(y_test)}")

# 2. 컬러 표지판 4종을 분류하는 CNN 모델을 설계·학습하세요 (`EarlyStopping` 적용).
model = tf.keras.Sequential([
    tf.keras.Input(shape=(32,32,3)), #입력

    # (추가) 정규화 하기 전에 다채로운 상황에 대비하여 변화를 준다 (→ 증강학습으로 확장)
    # (1) 랜덤 밝기 변화 (-60% ~ +20% 까지 변화를 주며 0~255 사이의 값으로 맞춰 변경)
    tf.keras.layers.RandomBrightness(factor=(-0.6, 0.2), value_range=(0, 255)),
    # (2) 랜덤 대비 변화 (60%감소 ~ 20%증가까지 변화를 주며 0~255 사이의 값으로 맞춰 변경)
    tf.keras.layers.RandomContrast(factor=(0.6, 0.2), value_range=(0, 255)),
    # (3) 각도, 크기, 위치, 거리 변화를 대응하기 위한 훈련
    tf.keras.layers.RandomFlip("horizontal"),   # 수평 반전 (좌우가 바뀌므로 좌회전/우회전이 있으면 금지)
    tf.keras.layers.RandomRotation(factor=0.05), # 5% 회전 (너무 많이하면 방향이 바뀜)
    tf.keras.layers.RandomTranslation(height_factor=0.1, width_factor=0.1), # 위치 변경 10%
    tf.keras.layers.RandomZoom(height_factor=0.1, width_factor=0.1), # 확대 비율 ±10%

    tf.keras.layers.Rescaling(1 / 255), # 정규화

    # CNN (Conv2D + MaxPooling2D)
    tf.keras.layers.Conv2D(16, 3, padding="same", activation="relu"),
    tf.keras.layers.MaxPooling2D(2),

    tf.keras.layers.Conv2D(32, 3, padding="same", activation="relu"),
    tf.keras.layers.MaxPooling2D(2),

    tf.keras.layers.Conv2D(64, 3, padding="same", activation="relu"),
    tf.keras.layers.MaxPooling2D(2),

    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(64, activation="relu"),

    tf.keras.layers.Dense(4, activation="softmax"), #출력
])
print("모델 생성 완료")
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

early_stop = tf.keras.callbacks.EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
)

history = model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    shuffle=True,
    callbacks=[early_stop],
    verbose=2
)
print("학습 완료")

# 모델 및 학습/검증/테스트 데이터, 학습이력 저장
root_folder = Path(__file__).resolve().parent
data_folder = root_folder / "data"
model_folder = root_folder / "models"

model_path = model_folder / "14_sign_learning.keras"
npz_path = data_folder / "14_sign_learning.npz"
history_path = model_folder / "14_sign_learning_history.csv"

model.save(model_path)
print("모델 저장 완료")

np.savez_compressed(
    npz_path,
    X_train=X_train, y_train=y_train,
    X_val=X_val, y_val=y_val,
    X_test=X_test, y_test=y_test
)
print("npz 생성 완료")

df_history = pd.DataFrame(history.history) # 이력 정보 (loss, val_loss, accuracy, val_accuracy)
df_history["epoch"] = np.arange(1, len(df_history)+1) # 에폭 번호
df_history.to_csv(history_path, index=False, encoding="utf-8-sig")
print("학습 이력 저장 완료")

# 3. 테스트 정확도와 분류 리포트(`CLASS_NAMES` 적용)를 출력하고, 학습·검증 곡선(`outputs/14_sign_learning.png`)과 혼동행렬(`outputs/14_sign_confusion.png`)을 저장하세요.
# 4. 모델을 `models/14_sign_cnn.keras`로 저장한 뒤 다시 불러와 `new_X` 4장을 판정하고, 결과를 `outputs/14_sign_predict.png`로 저장해 화면에 표시하세요.
# 5. [도전 과제] 최고 확률이 80% 미만이면 `"판단 보류"`로 처리하고, `new_X`의 밝기를 35%로 낮춘 어두운 표지판에서 예측이 어떻게 달라지는지 확인하세요.
#
# [추가 질문]
# 1. `11`번(손글씨 CNN)은 입력 채널이 `1`이었지만 이번 실습에서 `3`인 이유는 무엇인가요?
# 2. `정지`와 `금지` 표지판은 색이 비슷한데, CNN은 무엇을 보고 둘을 구분할까요?
# 3. 데이터를 `학습 / 검증 / 테스트` 3분할로 나누는 이유는 무엇인가요?
# 4. 어두운 표지판에서 확률이 떨어지거나 틀린다면, 어떻게 개선할 수 있을까요?