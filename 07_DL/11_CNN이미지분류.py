"""
합성곱 신경망(CNN)으로 8x8 손글씨 숫자 분류하기

CNN은 앞서 배운 Dense와 다르게 2차원을 유지하면서 패턴을 분석하는 방식
가로, 세로, 대각선 뿐만 아니라 곡선, 모서리와 같은 특징들도 스스로 학습한다.

[핵심 층 설명]
Conv2D(16, 3, padding='same', activation='relu')
- 3x3 크기의 필터 16개로 이미지를 훑어 특징맵 16가지를 만듦.
- padding="same"은 모서리 탐지 시 부족한 공간을 0으로 채워서 특징 분석

MaxPooling2D
- 2x2 구역마다 가장 큰 값으로 합쳐서 크기를 줄이는 방식
- 연산량을 줄이고 위치 변화에 덜 민감해지게 만듦.

EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True)
- 검증 손실(val_loss)이 4 epoch 연속으로 좋아지지 않으면 학습 중지
- 학습을 중지할 떄 가장 좋았던 가중치로 되돌려서 학습을 중지 (과적합 방지)
"""

# (중요) 경고 제거 설정 (반드시 import tnesorflow보다 위에 써야 한다.)
import os
import platform
import logging
import numpy as np
import pandas as pd
import tensorflow as tf
from keras.src.callbacks import early_stopping

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# TF_CPP_MIN_LOG_LEVEL : "0"= 전부 표시, "1"= 정보 숨김, "2"= 에러만 표시, "3"= 전부 숨김
# TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 시드 고정
tf.keras.utils.set_random_seed(42)

# npz 파일 불러오기
from pathlib import Path

root_folder = Path(__file__).resolve().parent
data_folder = root_folder / "data"
npz_path = data_folder / "digits.npz"

if not npz_path.exists():
    raise SystemExit("npz 파일을 먼저 생성해야 합니다.")

package = np.load(npz_path)

# 데이터 추출
# - (중요) Conv2D는 입력 모양으로 4차원을 요구한다. (이미지 수, 높이, 너비, 채널 수)
# - 흑백 이미지도 채널=1 을 추가해야 한다.
# - 현재 X의 shape은 (N, 8, 8)인데 이를 (N, 8, 8, 1)로 만들어야 한다.
X_train = package["X_train"].reshape(-1, 8, 8, 1)   # -1은 무관, 맨 뒤는 1로 막음
y_train = package["y_train"]

X_val = package["X_val"].reshape(-1, 8, 8, 1)
y_val = package["y_val"]


# -----------------------------------------------------------
# 하이퍼 파라미터 설정
# -----------------------------------------------------------
EPOCHS = 200
BATCH_SIZE = 32
LEARNING_RATE = 0.001


# -----------------------------------------------------------
# 신경망 설계
# -----------------------------------------------------------
model = tf.keras.Sequential([
    tf.keras.Input(shape=(8, 8, 1)),                        # 입력층에서 마지막 차원이 1이면 흑백, 3이면 컬러
    tf.keras.layers.Rescaling(1/ 16),                       # 값 리스케일링 (0~1)
    # Conv2D를 사용하여 이미지 특징 분석
    tf.keras.layers.Conv2D(16, 3, padding="same", activation="relu"),

    # MaxPooling2D를 사용하여 이미지 압축 (2x2)
    tf.keras.layers.MaxPool2D(2),
    # Conv2D를 사용하여 이미지 특징 분석
    tf.keras.layers.Conv2D(32, 3, padding="same", activation="relu"),

    # 분석이 완료된 상태에서 평탄화
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(32, activation="relu"),
    tf.keras.layers.Dense(10, activation="softmax"),   # 출력은 10개 중 하나로 선택
])

model.summary()


# -----------------------------------------------------------
# 학습 방법 설정 (이진 분류가 아니라 다중 분류)
# -----------------------------------------------------------
# - 정답이 원핫 벡터([0,0,0,1,0,0,0,0,0,0])면 categorical_crossentropy 사용
# - 정답이 라벨(0~9)이면 sparse_categorical_corssentropy 사용
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)


# -----------------------------------------------------------
# 학습 조기 종료(EarlyStopping) 설정 - 학습 과정에 연결
# -----------------------------------------------------------
early_stop = tf.keras.callbacks.EarlyStopping(
    monitor="val_loss",         # 검증 손실을 감시 대상으로 선정
    patience=4,                 # 개선이 없는 Epoch을 참는 횟수
    restore_best_weights=True,  # 종료 시 가장 좋았던 Epoch으로 회귀
)


# -----------------------------------------------------------
# 학습 진행
# -----------------------------------------------------------
history = model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    shuffle=True,
    verbose=2,
    callbacks=[early_stop],  # 매 Epoch 종료 시마다 실행할 별도의 기능이 담긴 도구들
)
print("학습 완료")


# 모델 저장
model_folder = root_folder / "models"
model_path = model_folder / "11_cnn.keras"
model.save(model_path)
print("모델 저장 완료")

# csv 저장
history_path = model_folder / "11_cnn_history.csv"
df_history = pd.DataFrame(history.history)
df_history["epoch"] = np.arange(1, len(df_history) + 1)
df_history.to_csv(history_path, encoding="utf-8-sig", index=False)
print("히스토리 저장 완료")


