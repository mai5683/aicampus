"""
앞에서 저장한 모델과 csv를 불러 와서 예측 및 각종 차트 등을 출력

[분리하는 이유]
학습 시간이 점점 길어지기 때문에 같은 예제에 학습과 분석을 넣기 어렵다.

[Q] 학습된 모델을 불러 와서 또 학습시킬 수 있는가?
[A] 가능하다. fit()만 부르면 된다. TF+Keras는 모델의 가중치까지 전부 다 저장하기 때문에 이어서 학습이 가능하다.
"""

# (중요) 경고 제거 설정 (반드시 import tnesorflow보다 위에 써야 한다.)
import os
import platform
import logging

import numpy as np
from matplotlib.ticker import ScalarFormatter
from sklearn.metrics import confusion_matrix

np.set_printoptions(suppress=True)
import pandas as pd
from sklearn.model_selection import train_test_split

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# TF_CPP_MIN_LOG_LEVEL : "0"= 전부 표시, "1"= 정보 숨김, "2"= 에러만 표시, "3"= 전부 숨김
# TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf

import matplotlib.pyplot as plt
import seaborn as sns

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

# 모델과 csv를 불러 오는 코드
from pathlib import Path

model_folder = Path(__file__).resolve().parent / "models"

model_path = model_folder / "05_binary.keras"
data_path = model_folder / "05_binary_data.csv"
history_path = model_folder / "05_binary_history.csv"

# 안전장치
if not model_path.is_file():
    raise SystemExit("모델이 존재하지 않습니다.")

model = tf.keras.models.load_model(model_path)  # 모델 불러오기
df_data = pd.read_csv(data_path, encoding="utf-8-sig")  # CSV 불러오기
df_history = pd.read_csv(history_path, encoding="utf-8-sig")  # CSV 불러오기
print("모델과 CSV 데이터를 불러 왔습니다.")
print()

print("<불러온 모델 구조>")
model.summary()

# 테스트 데이터에 대한 평가 및 지표 확인
# - (주의) 호환성을 위해 DataFrame을 그대로 쓰지 않고 NumPy로 변경하여 사용
# - 숫자만 있으면 DataFrame으로도 가능
# - 표준화 도구인 Normalization도 DataFrame에서 오류가 발생하는 경우가 자주 있다. (index, dtype 등)
X = df_data[["온도", "시간"]].to_numpy(dtype=np.float32)
y = df_data["합격여부"].to_numpy(dtype=np.float32)

# 동일한 시드(42)로 테스트 데이터만 추출
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 지표 확인
test_loss, test_acc = model.evaluate(X_test, y_test)
print(f"테스트 손실 : {test_loss:.4f}")
print(f"테스트 정확도 : {test_acc*100:.2f}%")

# 혼동행렬이나 분류리포트 등은 예측을 한 다음에만 출력할 수 있다.
# predict와 predict_proba가 나뉘어져 있던 ML과 다르게 predict가 확률을 내놓음. (층을 그렇게 구성했기 때문)
test_probs = model.predict(X_test).flatten()
test_preds = (test_probs > 0.5).astype(int)     # 판정 결과를 0, 1로 변환 (False=0, True=1)

cm = confusion_matrix(y_test.astype(int), test_preds)   # 오차를 줄이기 위해 정수로 변환 (0 또는 1만 보이게)
df_cm = pd.DataFrame(cm, index=["실제불합격", "실제합격"], columns=["예측불합격", "예측합격"])
print(df_cm)

# 신규 데이터 예측
new_X = np.array([
    [190, 28],
    [145, 20],
    [235, 35],
    [190, 48]
], dtype=np.float32)
new_probs = model.predict(new_X, verbose=0)

# DataFrame으로 취합하여 출력
df_result = pd.DataFrame(new_X, columns=["온도", "시간"])
df_result["확률"] = np.round(new_probs * 100, 2)
df_result["판정"] = np.where(new_probs >= 0.5, "합격", "불합격")
print("<신규 데이터 예측 결과>")
print(df_result.to_string(index=False), "\n")

# 시각화 (혼동행렬 히트맵, 손실 감소 그래프, ...)

fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(10, 5))

# (좌) 손실 변화
chart = sns.lineplot(
    data=df_history,
    x="epoch", y="loss", label="학습 손실",
    color="blue",
    ax=axes[0]
)
sns.lineplot(
    data=df_history,
    x="epoch", y="val_loss", label="검증 손실",
    color="red", linestyle="--",
    ax=chart
)
chart.set_title("손실 변화 (Binary CrossEntropy)")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("손실 (Loss)")
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다. (로그 변환)
chart.set_xscale("log")     # X축에 로그 적용 (큰 값을 압축하도록)
chart.set_xticks([1, 10, 100, 1000])
chart.xaxis.set_major_formatter(ScalarFormatter())

# (우) 정확도 변화
chart = sns.lineplot(
    data=df_history,
    x="epoch", y="accuracy", label="학습 정확도",
    color="blue",
    ax=axes[1]
)
sns.lineplot(
    data=df_history,
    x="epoch", y="val_accuracy", label="검증 정확도",
    color="red", linestyle="--",
    ax=chart
)
chart.set_title("정확도 변화 (Accuracy)")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("정확도 (Accuracy)")
chart.set_xscale("log")     # X축에 로그 적용 (큰 값을 압축하도록)
chart.set_xticks([1, 10, 100, 1000])
chart.xaxis.set_major_formatter(ScalarFormatter())

# 차트 출력
plt.tight_layout()
plt.show()
