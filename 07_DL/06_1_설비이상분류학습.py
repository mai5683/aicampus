"""
# 딥러닝 실습 3-1 : 설비 이상 이진 분류 모델 학습 및 저장 (Keras)

파일명 : `06_1_설비이상분류학습.py`

공장 설비의 [온도 단계(1~9), 진동 단계(1~9)] 30건 기록으로
설비 상태(0=정상, 1=점검 필요)를 판정하는 Keras 이진 분류 모델을 학습하고,
모델·데이터·학습 기록을 저장하세요.
"""

import logging
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
import tensorflow as tf

tf.keras.utils.set_random_seed(42)

# 기본 학습 설정
EPOCHS = 400
BATCH_SIZE = 12
LEARNING_RATE = 0.03

# 저장 폴더 준비
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
models_dir.mkdir(exist_ok=True)

# 설비 센서 기록 30건: [온도 단계(1~9), 진동 단계(1~9), 상태(0=정상, 1=점검 필요)]
records = np.array([
    [4.0, 2.0, 0], [5.0, 2.0, 0], [6.0, 2.0, 0],
    [4.0, 3.0, 0], [5.0, 3.0, 0], [6.0, 3.0, 0],
    [4.0, 4.0, 0], [5.0, 4.0, 0], [6.0, 4.0, 0],
    [4.5, 2.5, 0], [5.5, 2.5, 0], [4.5, 3.5, 0],
    [5.5, 3.5, 0], [4.8, 2.8, 0], [5.2, 3.2, 0],
    [1.0, 2.0, 1], [1.5, 3.0, 1], [2.0, 2.0, 1], [2.0, 4.0, 1], [1.0, 4.0, 1],
    [8.0, 2.0, 1], [8.5, 3.0, 1], [9.0, 2.0, 1], [8.0, 4.0, 1], [9.0, 4.0, 1],
    [4.0, 8.0, 1], [5.0, 8.0, 1], [6.0, 8.5, 1], [5.0, 9.0, 1], [6.0, 9.0, 1],
], dtype=np.float32)



# 1. `records`에서 입력 특징(`X`: 온도 단계, 진동 단계)과 정답(`y`: 상태)을 분리하고,
#    학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 분류 비율 유지).
X = records[:, :-1]
y = records[:, -1]
print(f"특징 = {X.shape}, 정답 = {y.shape}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"분할 결과 : 학습 = {len(X_train)}건, 테스트 = {len(X_test)}건")
print()

# 2. `Normalization()` 레이어(`X_train` 기준 `adapt`)와 은닉층이 포함된 이진 분류 모델을 설계(`summary()` 출력)·설정하고,
#    `validation_data`를 넣어 학습한 뒤 `model.evaluate()`로 테스트 손실과 정확도를 출력하세요.
# [Q] 분포의 범위가 같은데도 정규화를 해야 합니까?
# [A] 네. 해야 합니다. 1~9는 시그모이드 입장에서 너무 큰 값이기 때문입니다.
norm = tf.keras.layers.Normalization()
norm.adapt(X_train)

model = tf.keras.Sequential([
    tf.keras.Input(shape=(2,)),                          # 입력층(특징 2개)
    norm,                                                # 표준화
    tf.keras.layers.Dense(16, activation="relu"),   # 은닉층(뉴런 16개)
    # tf.keras.layers.Dense(8, activation="relu"),       # 은닉층(뉴런 8개)
    tf.keras.layers.Dense(1, activation="sigmoid")  # 출력층
])

print("<모델 구조 확인>")
model.summary()

# 옵티마이저 종류
# SGD :
#   - tf.keras.optimizers.SGD / 기본 경사하강법 / 구조가 단순하며 수렴 속도가 다소 느릴 수 있다.
#   - 옵션에 momentum=0.9와 같이 부여하여 관성 설정이 가능 / 이동 방향으로 동일하게 갈 경우 속도가 빨라진다.
#   - nesterov=True 옵션이 지나치게 관성이 강해지는 현상을 줄이는 데 도움이 된다.
# Adagrad (Adaptive Gradient) :
#   - 파라미터마다 서로 다른 학습률을 적용
#   - 학습이 오래 지속되면 학습률이 지나치게 작아질 수 있다.
# RMSprop (Root Mean Square Propagation)
#   - Adagrad의 개선 버전
#   - 오래된 기울기의 영향력을 감소시킨다.
#   - 기울기 제곱의 지수 이동 평균을 이용
# Adadelta (Adaptive Delta)
#   - Adagrad의 학습률 감소 문제를 개선
# Adam (Adaptive Moment Estimation)
#   - Momentum과 RMSprop을 결합한 버전
#   - 기울기의 이동 평균과 기울기 제곱의 이동 평균을 활용하여 처리한다.
#   - 파라미터별로 유효 학습률을 조정
#   - 딥러닝에서 가장 일반적으로 사용되는 옵티마이저
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="binary_crossentropy",
    metrics=["accuracy"]
)

history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    verbose=1,
)

print("<모델 학습 결과>")
test_loss, test_acc = model.evaluate(X_test, y_test)
print(f"테스트 손실 = {test_loss:.4f}")
print(f"테스트 정확도 = {test_acc*100:.2f}%")
print()

# 3. 학습된 모델을 `models/06_machine_check.keras`로 저장하세요.
model_path = models_dir / "06_machine_check.keras"
model.save(model_path)
print("모델 저장 완료")

# 4. 원본 데이터(`records`)는 `models/06_machine_check_data.csv`,
#    에폭별 학습 기록(`history.history` + `epoch`)은 `models/06_machine_check_history.csv`로 저장하세요.
data_path = models_dir / "06_machine_check_data.csv"
df_data = pd.DataFrame(
    records, columns=["온도단계", "진동단계", "상태"]
)
df_data.to_csv(data_path)

history_path = models_dir / "06_machine_check_history.csv"
df_history = pd.DataFrame(history.history)
df_history["epoch"] = np.arange(1, len(df_history)+1)
df_history.to_csv(history_path)

# ## [추가 질문]
# 1. 회귀(`02~04`번)와 비교했을 때 이진 분류 모델에서 달라진 점은 무엇인가요?
#   → 출력층에서의 활성화 함수가 추가됨. (sigmoid)
#   → 손실함수가 "mse"가 아니라 "binary_crossentropy"로 변경됨.
#   → 학습/테스트 분리 시 stratify=y 추가, 은닉층이 추가됨. (은닉층은 분류만의 특징은 아님.)
# 2. 은닉층을 제거하고 출력층만 남기면 학습 결과는 어떻게 달라지나요?
#   → 데이터 구분이 불확실해져서 손실은 커지고, 정확도는 낮아진다.


