"""
# 딥러닝 실습 2-1 : 공장 전력 사용량 회귀 모델 학습 및 저장 (분할 + 검증 + Keras)

파일명 : `04_1_Keras전력사용량학습.py`

공장의 가동시간(h), 실내온도(°C), 생산량(개) 기록 20일치 데이터로
일일 전력 사용량(kWh)을 예측하는 Keras 회귀 모델을 학습하고 저장하세요.
"""

import logging
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import tensorflow as tf
from sklearn.model_selection import train_test_split

tf.keras.utils.set_random_seed(42)

# 기본 학습 설정
EPOCHS = 500
BATCH_SIZE = 16
LEARNING_RATE = 0.05

# 저장 폴더 준비
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
outputs_dir = base_dir / "outputs"
models_dir.mkdir(exist_ok=True)
outputs_dir.mkdir(exist_ok=True)

# 공장 운영 데이터 20건: [가동시간(h), 실내온도(°C), 생산량(개), 전력사용량(kWh)]
factory = np.array([
    [ 2, 20, 120,  71], [ 3, 22, 180,  81], [ 4, 21, 220,  90], [ 5, 24, 260, 101],
    [ 6, 23, 310, 111], [ 7, 26, 350, 121], [ 8, 25, 420, 132], [ 8, 28, 390, 134],
    [ 9, 27, 460, 141], [10, 29, 510, 156], [10, 26, 560, 153], [11, 30, 580, 167],
    [12, 28, 620, 170], [12, 32, 650, 181], [13, 31, 700, 186], [14, 33, 740, 200],
    [14, 30, 780, 196], [15, 34, 810, 212], [16, 35, 850, 219], [16, 36, 880, 226],
], dtype=np.float32)

# ### [요구사항]
# 1. `factory`에서 입력 특징(`X`: 가동시간, 실내온도, 생산량)과 정답(`y`: 전력사용량)을 분리하세요.
X = factory[:, :-1]
y = factory[:, -1]
print(f"shape : X = {X.shape}, y = {y.shape}")

# 2. 학습 80% / 테스트 20%로 분리하세요 (`random_state=42`).
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
print(f"분리 결과 : X_train = {X_train.shape}, y_test = {y_test.shape}")

# 3. Keras 회귀 모델을 설계·설정(`loss="mse"`, `metrics=["mae"]`)하고 `validation_data`를 넣어 학습한 뒤,
#    주요 에폭별 학습·검증 손실을 출력하세요.
#    (참고: `loss`는 모델이 가중치를 고치는 기준, `metrics`는 가중치에 영향 없이 사람이 확인하기 위해 함께 기록하는 성적표입니다.)
#    Sequential → compile → fit
model = tf.keras.Sequential([
    tf.keras.Input(shape=(3,)),     # 특징 3개
    tf.keras.layers.Dense(1)        # 결과 1개 (활성화 함수 없음)
])
model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss="mse",
    # metrics=["mae"]     # <--- 지표 추가
    metrics=["mae", tf.keras.metrics.R2Score(name="r2")]    # 커스텀 옵션(R²)까지 같이 추가
)

history = model.fit(
    X_train,
    y_train,
    # (추가) 내부적으로 검증 수행 (매 에폭마다 검증하며 수정에 사용하지 않음)
    validation_data=(X_test, y_test),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    verbose=1
)

# loss와 metrics를 추출할 수 있다. (학습, 검증을 따로 구할 수 있다. accuracy도 동일)
loss_list = history.history["loss"]         # 학습데이터 손실
val_loss_list = history.history["val_loss"] # 검증데이터 손실
mae_list = history.history["mae"]           # 학습데이터 MAE
val_mae_list = history.history["val_mae"]   # 검증데이터 MAE

# 4. 학습된 모델을 `models/04_factory_power.keras`로 저장하세요.
model_path = models_dir / "04_factory_power.keras"
model.save(model_path)
print("모델 저장 완료")

# 5. 학습·검증 손실 곡선을 Seaborn으로 시각화하고 `outputs/04_factory_learning.png`로 저장하세요.
# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.labelweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.2,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.figsize": (7, 6),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# DataFrame 생성 (에폭별 학습 손실과 검증 손실)
df_loss = pd.DataFrame({
    "Epoch": range(1, EPOCHS + 1),
    "학습 손실" : loss_list,
    "검증 손실" : val_loss_list,
    "학습 MAE" : mae_list,
    "검증 MAE" : val_mae_list
})

# 시각화 (라인차트 2개)
chart = sns.lineplot(
    data=df_loss,
    x="Epoch",
    y="학습 손실",
    color="#d63031",
    linewidth=1.5,
    label="학습 손실(Train loss)"
)
sns.lineplot(
    data=df_loss,
    x="Epoch",
    y="검증 손실",
    color="#6c5ce7",
    linewidth=1.5,
    linestyle="--",
    label="검증 손실(Test loss)",
    ax=chart
)

chart.set_title("공장 전력 사용량 학습 곡선")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("평균 제곱 오차 (MSE)")

# 저장
plot_path = outputs_dir / "04_factory_learning.png"
plt.savefig(plot_path)
print("학습 곡선 저장 완료")

plt.tight_layout()
plt.show()


# ### [추가 질문]
# 1. `train_test_split`으로 데이터를 나누고 `fit()`에 `validation_data`를 전달하는 이유는 무엇인가요?
# → 과적합 현상이 생기는지 모니터링 하기 위해 에폭마다 검증을 추가
# → 학습 오차가 적고 검증 오차가 크면 과적합을 의심해야 한다.

# 2. `가동시간`(2~16)과 `생산량`(120~880)처럼 입력 값의 단위 차이가 크면, 더 복잡한 신경망에서 어떤 문제가 생길 수 있을까요?
# → 지금은 활성화 함수가 없어서 비교적 숫자 크기 차이가 영향이 적은 편이다.
# → 활성화 함수를 거치게 되면 표준화 처리가 필요
#       1. StandardScaler를 써서 직접 처리
#       2. Sequential에 Normalization을 추가

