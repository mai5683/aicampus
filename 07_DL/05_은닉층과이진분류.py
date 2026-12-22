"""
은닉층을 사용한 분류(classification) 구현

[문제 상황]
빵집 오븐의 [온도(℃), 굽는시간(분)]을 보고 빵이 잘 구워졌는지 판정하는 문제
- 합격(1) , 불합격(0)

[신경써야할 점]
적정온도와 적정시간으로 구운경우만 합격(1)이어야 하므로 선 한개로는 구분이 어렵다.
선을 여러개 그어야 하며, 이를 위해서는 반드시 은닉층이 필요합니다.
"""

# (중요) 경고 제거 설정 (반드시 import tensorflow보다 먼저)
import os
import platform
import logging

from sklearn.model_selection import train_test_split

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# - TF_CPP_MIN_LOG_LEVEL : "0"=전부표시, "1"=정보 숨김, "2"=에러만 표시, "3"=전부 숨김
# - TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf
import numpy as np
import pandas as pd

# 시드 고정
tf.keras.utils.set_random_seed(42)

# 데이터 준비
baking = np.array([
    # 합격(1) 15건: 적정 온도(180~200°C) & 적정 시간(25~35분)
    [180, 25, 1], [190, 25, 1], [200, 25, 1],
    [180, 30, 1], [190, 30, 1], [200, 30, 1],
    [180, 35, 1], [190, 35, 1], [200, 35, 1],
    [185, 27, 1], [195, 27, 1], [185, 33, 1],
    [195, 33, 1], [188, 29, 1], [192, 31, 1],
    # 불합격(0) 15건: 덜 익음(저온·단시간) 또는 탐(고온·장시간)
    [135, 25, 0], [140, 30, 0], [145, 35, 0], [150, 20, 0],
    [180, 10, 0], [190, 12, 0], [200, 10, 0],
    [230, 25, 0], [235, 30, 0], [240, 35, 0], [245, 42, 0],
    [180, 48, 0], [190, 50, 0], [200, 52, 0], [195, 55, 0],
], dtype=np.float32)

X = baking[:, :-1]
y = baking[:, -1]
print(f"데이터 형태 : X={X.shape} , y={y.shape}")

# 학습 및 테스트 데이터 분리 (분류이므로 결과(y)를 균일하게 분포시켜야 한다.)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"데이터 {len(X)}개중 학습 {len(X_train)}개, 테스트 {len(X_test)}개로 분할됨")

# 파이프라인 구축 or 전처리 후 모델 학습 → Sequential에 표준화 도구(Normalization) 층 추가
norm = tf.keras.layers.Normalization()
norm.adapt(X_train) # 학습 데이터로만 스케일링 기준을 잡도록 지시 (데이터 누수 방지)

model = tf.keras.Sequential([
    tf.keras.Input(shape=(2,)),                          # 입력층 (2종류의 입력)
    norm,                                                # 표준화
    tf.keras.layers.Dense(16, activation="relu"),   # 은닉층
    tf.keras.layers.Dense(1, activation="sigmoid")  # 평평한 층 (1개로 통합)
])

model.summary() 

# 학습 방법 설정 (ML에서는 없던 과정)
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.01),
    # loss="mse"                # 회귀일 경우
    loss="binary_crossentropy", # 이진 분류일 경우 (로그를 사용해서 자신있게 틀린 경우를 강하게 감점)
    metrics=["accuracy"]        # 추가 기록할 정보를 설정
)

# 학습 및 테스트 평가
# model.fit(X_train, y_train)
history = model.fit(
    X_train, y_train,                   # 학습 데이터
    validation_data=(X_test, y_test),   # 에폭마다 검증을 수행할 데이터 전달
    epochs=1000,                        # 반복 횟수
    batch_size=12,                      # 한 번에 접근할 데이터 개수 (24개=100%, 12개=50%)
    verbose=1,                          # 학습 과정을 콘솔에 표시 (0=미표시, 1=표시)
)
print("학습 완료")

# 지표 분석 (정확도)
print("<모델 학습 결과>")
test_loss, test_acc = model.evaluate(X_test, y_test)    # compile에서 지정한 loss와 metrics 정보 확인
print(f"테스트 손실 = {test_loss:.4f}")
print(f"테스트 정확도 = {test_acc*100:.2f}%")
print()

# history를 분석해서 처음과 마지막만 출력
train_loss = history.history["loss"]        # 학습용 데이터의 loss
train_acc = history.history["accuracy"]     # 학습용 데이터의 정확도 (metrics에 설정한 값)
val_loss = history.history["val_loss"]      # 검증용 데이터에서의 loss (validation_data 때문에 생성)
val_acc = history.history["val_accuracy"]   # 검증용 데이터의 정확도 (validation_data 때문에 생성)
print(f"학습 손실 변화 : {train_loss[0]:.4f} → {train_loss[-1]:.4f}")
print(f"학습 정확도 변화 : {train_acc[0]*100:.2f}% → {train_acc[-1]*100:.2f}%")
print(f"테스트 손실 변화 : {val_loss[0]:.4f} → {val_loss[-1]:.4f}")
print(f"테스트 정확도 변화 : {val_acc[0]*100:.2f}% → {val_acc[-1]*100:.2f}%")

# 모델 저장
from pathlib import Path
model_folder = Path(__file__).resolve().parent / "models"
model_folder.mkdir(exist_ok=True)   # 폴더 없으면 만들기

model_path = model_folder / "05_binary.keras"
model.save(model_path)  # 저장
print("모델 저장 완료")


# 모델을 불러 오면 사용할 가능성이 높은 데이터들을 csv로 저장
# (1) 특징(X)과 정답(y)
# (2) 에폭별 손실과 정확도 변화

# (1)
df_data = pd.DataFrame(baking, columns=["온도", "시간", "합격여부"])
# print(df_data, "\n")

# (2)
# df_history = pd.DataFrame({
#     "train_loss": train_loss,
#     "train_acc": train_acc,
#     "val_loss": val_loss,
#     "val_acc": val_acc,
#     "epoch" : np.arange(1, (len(train_loss)) + 1)
# })
df_history = pd.DataFrame(history.history)
df_history["epoch"] = np.arange(1, len(df_history)+1)

# 저장
df_data.to_csv(
    model_folder / "05_binary_data.csv",
    encoding="utf-8-sig",
    index=False
)
df_history.to_csv(
    model_folder / "05_binary_history.csv",
    encoding="utf-8-sig",
    index=False
)

print("기록 저장 완료")

