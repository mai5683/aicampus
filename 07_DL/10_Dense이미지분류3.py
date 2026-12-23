"""
Dense(완전연결) 신경망으로 8x8 숫자 분류하기

- `06_ML2/53_신경망이미지분류.py`의 딥러닝 버전
- Tensorflow + keras를 이용해 Dense 층을 만들어 분석
- 이미지를 한 번에 모두 보고 판단하는 형태

[모델 구조]
- 입력 : Input(8, 8)
- 표준화 : 1/16(16분의 1) 로 표준화하여 0~1로 변환
- 평탄화 : (8, 8) → (64,) 로 변환
- 은닉층 : Dense(64, activation="relu")
- 출력 : Dense(10, activation="softmax")
"""

# (중요) 경고 제거 설정 (반드시 import tnesorflow보다 위에 써야 한다.)
import os
import platform
import logging
import numpy as np
import pandas as pd
import tensorflow as tf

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
X_train, y_train = package["X_train"], package["y_train"]
X_val, y_val = package["X_val"], package["y_val"]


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
    tf.keras.Input(shape=(8,8)),                          # 입력
    tf.keras.layers.Rescaling(1 /16),                     # 표준화 : 1/16(16분의 1)
    tf.keras.layers.Flatten(),                            # 평탄화 : (8, 8) → (64,)
    tf.keras.layers.Dense(64, activation="relu"),    # 은닉층
    tf.keras.layers.Dense(10, activation="softmax")  # 출력
])
print("모델 생성 완료")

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
    shuffle=True,   # 매 에폭마다 학습 데이터의 순서를 섞음
    verbose=2,      # 2로 바꾸면 진행막대가 표시되지 않음 (메세지가 짧아짐)
    callbacks=[early_stop]
)
print("학습 완료")

# 모델 저장
model_folder = root_folder / "models"
model_path = model_folder / "10_dense.keras"
model.save(model_path)
print("모델 저장 완료")

# csv 저장
# - 이제 데이터는 npz에 있으니 history만 저장
history_path = model_folder / "10_dense_history.csv"
df_history = pd.DataFrame(history.history)
df_history["epoch"] = np.arange(1, len(df_history) + 1)
df_history.to_csv(history_path, encoding="utf-8-sig", index=False)
print("히스토리 저장 완료")


