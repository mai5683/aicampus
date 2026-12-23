"""
저장된 모델과 기록을 조사하여 시각화
"""

# (중요) 경고 제거 설정 (반드시 import tnesorflow보다 위에 써야 한다.)
import os
import platform
import logging

from matplotlib.ticker import ScalarFormatter

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# TF_CPP_MIN_LOG_LEVEL : "0"= 전부 표시, "1"= 정보 숨김, "2"= 에러만 표시, "3"= 전부 숨김
# TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf
import pandas as pd
import numpy as np
from pathlib import Path

# 모델 불러오기
root_folder = Path(__file__).resolve().parent
model_folder = root_folder / "models"

model_path = model_folder / "10_dense.keras"
if not model_path.is_file():
    raise SystemExit("모델 생성을 먼저 하세요.")
model = tf.keras.models.load_model(model_path)
print("모델 불러오기 완료")

# 기록 불러오기
history_path = model_folder / "10_dense_history.csv"
if not history_path.is_file():
    raise SystemExit("기록 생성을 먼저 하세요.")
df_history = pd.read_csv(history_path, encoding="utf-8-sig")
print("기록 불러오기 완료")

# 시각화
import matplotlib.pyplot as plt
import seaborn as sns
np.set_printoptions(suppress=True) # 과학적 표기법 미사용 (e+01)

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

# 서브플롯 생성 후 (좌)손실변화, (우)정확도변화 출력
fig, axes = plt.subplots(1, 2, figsize=(11, 5))

# (좌)손실변화
loss_chart = sns.lineplot(
    data=df_history, x="epoch", y="loss",
    linewidth=1, color="blue",
    ax=axes[0]
)
sns.lineplot(
    data=df_history, x="epoch", y="val_loss",
    linewidth=1, color="red", linestyle="--",
    ax=loss_chart
)
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다. (로그 변환)
loss_chart.set_xscale("log")
loss_chart.set_xticks([1, 10, 100, 400])
loss_chart.xaxis.set_major_formatter(ScalarFormatter())

# (우)정확도변화
acc_chart = sns.lineplot(
    data=df_history, x="epoch", y="accuracy",
    linewidth=1, color="blue",
    ax=axes[1]
)
sns.lineplot(
    data=df_history, x="epoch", y="val_accuracy",
    linewidth=1, color="red", linestyle="--",
    ax=acc_chart
)
# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다. (로그 변환)
acc_chart.set_xscale("log")
acc_chart.set_xticks([1, 10, 100, 400])
acc_chart.xaxis.set_major_formatter(ScalarFormatter())

# 이미지 저장
output_folder = root_folder / "outputs"
plot_path = output_folder / "10_dense.png"
plt.savefig(plot_path)

fig.suptitle("Dense 신경망 모델 학습 변화")

# 출력
plt.tight_layout()
plt.show()


