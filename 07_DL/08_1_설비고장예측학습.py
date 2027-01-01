"""
# 딥러닝 실습 5-1 : 실제 스마트공장 설비 고장 예측 모델 학습 및 저장 (AI4I 2020 + Keras)

파일명 : `08_1_설비고장예측학습.py`

UCI 공식 산업 설비 데이터셋 `AI4I 2020 Predictive Maintenance`(10,000건 × 센서 특징 5개, `0=정상`, `1=고장`, 고장 비율 약 3.4%)를 내려받아 Keras 이진 분류 모델을 학습하고 저장하세요.

[사전 준비]
- 최초 실행 전 터미널에서 `pip install ucimlrepo` 설치 (자동 다운로드 후 `data/ai4i2020.csv`에 캐시 저장)
- 네트워크 제한 시 https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset 에서 `ai4i2020.csv`를 받아 `data/ai4i2020.csv`에 두면 자동 인식

[요구사항]
1. `df`에서 센서 특징 5개(`FEATURE_COLS`)를 `X`로, `Machine failure`를 `y`로 분리하고 전체 정상/고장 비율을 출력하세요. (주의: `TWF`, `HDF`, `PWF`, `OSF`, `RNF`는 고장 유형 정답지이므로 입력 `X`에 넣지 마세요.)
2. `X`(10000, 5)와 `y`(10000,)를 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 분류 비율 유지).
3. `Normalization()` 레이어(`X_train` 기준 `adapt`)와 은닉층 2개(`Dense(32, relu)` -> `Dense(16, relu)`)를 포함한 이진 분류 모델을 설계(`summary()` 출력)·설정하고, `validation_data`를 넣어 학습한 뒤 `model.evaluate()`로 테스트 손실과 정확도를 출력하세요.
4. 학습된 모델은 `models/08_ai4i_failure.keras`, 에폭별 학습 기록(`history.history` + `epoch`)은 `models/08_ai4i_failure_history.csv`로 저장하세요.

[추가 질문]
1. `TWF`, `HDF`, `PWF`, `OSF`, `RNF` 컬럼을 입력 `X`에 실수로 포함하면 정확도가 99.9% 가까이 나오는데, 왜 이런 모델을 현장에 쓰면 안 될까요?
2. 고장 비율이 3.4%뿐인 데이터에서는 모든 설비를 무조건 `정상(0)`으로만 찍어도 정확도가 몇 %가 나올까요?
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
from sklearn.model_selection import train_test_split

tf.keras.utils.set_random_seed(42)

# 기본 학습 설정
EPOCHS = 30
BATCH_SIZE = 64
LEARNING_RATE = 0.001

# 폴더 준비
base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"
models_dir = base_dir / "models"
data_dir.mkdir(exist_ok=True)
models_dir.mkdir(exist_ok=True)

# AI4I 2020 데이터 다운로드(최초 1회) 및 불러오기
csv_path = data_dir / "ai4i2020.csv"
if not csv_path.is_file():
    from ucimlrepo import fetch_ucirepo

    print("UCI 공식 저장소(ID=601)에서 AI4I 2020 데이터를 다운로드합니다...")
    ai4i = fetch_ucirepo(id=601)
    ai4i.data.original.to_csv(csv_path, index=False)
    print("다운로드 완료:", csv_path)

df = pd.read_csv(csv_path)
df.columns = df.columns.str.replace(r"\s*\[.*\]", "", regex=True)

FEATURE_COLS = [
    "Air temperature",
    "Process temperature",
    "Rotational speed",
    "Torque",
    "Tool wear",
]
TARGET_COL = "Machine failure"


# --------------------------------------------------
# 1. 입력 X(센서 5개)와 정답 y 분리 및 클래스 비율 확인
# --------------------------------------------------
X = df[FEATURE_COLS].to_numpy(dtype=np.float32)  # (10000, 5)
y = df[TARGET_COL].to_numpy(dtype=np.float32)    # (10000,)

n_fail = int((y == 1).sum())
n_ok = int((y == 0).sum())
print("=== 1. 데이터 현황 확인 ===")
print(f"전체: {X.shape} | 정상(0): {n_ok}건 ({n_ok / len(y) * 100:.2f}%) | 고장(1): {n_fail}건 ({n_fail / len(y) * 100:.2f}%)")


# --------------------------------------------------
# 2. 학습(80%) / 테스트(20%) 분할 (불균형 데이터이므로 stratify=y 필수!)
# --------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)
print(f"학습: {X_train.shape} (고장 {int(y_train.sum())}건) | 테스트: {X_test.shape} (고장 {int(y_test.sum())}건)")


# --------------------------------------------------
# 3. Normalization(X_train 기준 adapt) + 은닉층 2개 모델 설계 · 학습
# --------------------------------------------------
# 회전속도(1168~2886 rpm)와 토크(3.8~76.6 Nm) 등 단위 차이가 크므로 Normalization 내장
norm = tf.keras.layers.Normalization()
norm.adapt(X_train)

model = tf.keras.Sequential([
    tf.keras.Input(shape=(len(FEATURE_COLS),)),
    norm,
    tf.keras.layers.Dense(32, activation="relu"),
    tf.keras.layers.Dense(16, activation="relu"),
    tf.keras.layers.Dense(1, activation="sigmoid"),
])

print("\n=== 2. 모델 구조 확인 ===")
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="binary_crossentropy",
    metrics=["accuracy"],
)

print(f"\n=== 3. 모델 학습 시작 ({EPOCHS} epoch) ===")
history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    verbose=1,
)

test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
print(f"\n최종 학습 손실={history.history['loss'][-1]:.4f}, 학습 정확도={history.history['accuracy'][-1] * 100:.2f}%")
print(f"테스트 손실  ={test_loss:.4f}, 테스트 정확도={test_acc * 100:.2f}%")


# --------------------------------------------------
# 4. 모델(.keras) 및 학습 기록(.csv) 저장
# --------------------------------------------------
model_path = models_dir / "08_ai4i_failure.keras"
history_path = models_dir / "08_ai4i_failure_history.csv"

model.save(model_path)

df_history = pd.DataFrame(history.history)
df_history["epoch"] = np.arange(1, len(df_history) + 1)
df_history.to_csv(history_path, encoding="utf-8-sig", index=False)

print("\n=== 4. 저장 완료 ===")
print("모델 저장     :", model_path)
print("학습 기록 저장:", history_path)
print("원본 데이터   :", csv_path)

# --------------------------------------------------
# [추가 질문 해설]
# 1. TWF·HDF·PWF·OSF·RNF는 고장이 발생한 뒤에 사후 분류한 '정답지 하위 컬럼'입니다.
#    이걸 입력에 넣으면 정답을 보고 맞히는 '데이터 누수(Data Leakage)'가 되어 테스트 점수는
#    99.9%가 나오지만, 미래의 고장을 미리 예측해야 하는 실제 현장에서는 아예 값이 없어 쓸 수 없습니다.
# 2. 고장 비율이 3.4%이므로 모든 설비를 무조건 정상(0)으로만 찍어도 정확도는 96.6%가 나옵니다.
#    이처럼 불균형 데이터에서는 정확도(Accuracy)만 보면 함정에 빠지므로,
#    다음 08_2에서 혼동행렬·재현율(Recall)·임계값 조정을 반드시 함께 확인해야 합니다!
# --------------------------------------------------