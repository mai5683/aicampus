"""
# 딥러닝 실습 3-2 : 저장된 설비 이상 모델 불러와 시각화 및 예측 (Keras)

파일명 : `06_2_설비이상분류예측.py`

`06_1_설비이상분류학습.py`에서 저장한 모델(`models/06_machine_check.keras`),
데이터(`models/06_machine_check_data.csv`),
학습 기록(`models/06_machine_check_history.csv`)을 불러와
테스트 평가, 학습 곡선 시각화, 신규 설비 상태 판정을 수행하세요.
"""

import logging
import os
from pathlib import Path

from matplotlib.ticker import ScalarFormatter

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
import tensorflow as tf

# 저장 경로 설정
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
outputs_dir = base_dir / "outputs"
outputs_dir.mkdir(exist_ok=True)


# 1. 저장된 모델과 두 CSV 파일(데이터, 학습 기록)을 불러오고 `model.summary()`를 출력하세요.
model_path = models_dir / "06_machine_check.keras"
data_path = models_dir / "06_machine_check_data.csv"
history_path = models_dir / "06_machine_check_history.csv"

# 안전장치
if not model_path.is_file():
    raise SystemExit("모델이 존재하지 않습니다. 학습을 먼저 수행하세요.")

model = tf.keras.models.load_model(model_path)  # 모델 불러오기
df_data = pd.read_csv(data_path)
df_history = pd.read_csv(history_path)
print("정보 불러오기 완료")

model.summary()

# 2. 데이터 CSV를 `06_1`과 같은 조건(`test_size=0.2`, `random_state=42`, 비율 유지)으로 분리해
#    테스트 손실·정확도(`evaluate`)와 혼동행렬(`confusion_matrix`)을 출력하세요.
X = df_data[["온도단계", "진동단계"]].to_numpy(dtype=np.float32)
y = df_data["상태"].to_numpy(dtype=np.float32)

_, X_test, _, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)

print("<모델 평가>")
print(f"테스트 손실 : {test_loss:.4f}")
print(f"테스트 정확도 : {test_acc*100:.2f}%")

# 혼동행렬은 예측과 실제가 모두 있어야 가능
test_probs = model.predict(X_test, verbose=0).flatten()
test_preds = (test_probs >= 0.5).astype(int)

cm = confusion_matrix(y_test, test_preds)
df_cm = pd.DataFrame(cm, index=["실제정상", "실제점검필요"], columns=["예측정상", "예측점검필요"])
print("<혼동행렬>")
print(df_cm, "\n")

# 3. `new_X` 4건의 점검 확률을 예측하고, 확률 `0.5` 기준으로 `점검 필요(1)` / `정상(0)`을 판정해 `DataFrame`으로 출력하세요.
# 판정 대상 4건: [온도 단계, 진동 단계]
new_X = np.array([
    [5.0, 2.5],
    [1.5, 2.5],
    [8.5, 2.5],
    [5.5, 8.5],
], dtype=np.float32)

new_probs = model.predict(new_X, verbose=0).flatten()
# new_preds = (new_probs >= 0.5).astype(int)  # 0, 1로 변환
new_preds = np.where(new_probs >= 0.5, "점검 필요", "정상")   # 원하는 값으로 설정

df_result = pd.DataFrame(new_X, columns=["온도단계", "진동단계"])
df_result["확률"] = new_probs * 100
df_result["판정"] = new_preds

print("<새로운 설비의 상태 예측>")
print(df_result.to_string(index=False, formatters={"확률":"{:.2f}".format}))
print()

# 4. 학습 기록 CSV로 학습·검증 손실과 정확도 곡선을 Seaborn 1행 2열 그래프로 그려
#    outputs/06_machine_learning.png`로 저장하고 화면에 표시하세요.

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

# 서브플롯 생성
# 1
fig, axes = plt.subplots(1, 2, figsize=(11, 5))

chart = sns.lineplot(
    data=df_history, x="epoch", y="loss", label="학습 손실", color="blue", ax=axes[0]
)
sns.lineplot(
    data=df_history, x="epoch", y="val_loss", label="검증 손실", color="red", ax=chart
)
chart.set_title("설비 분류 손실 변화")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("손실 (Loss)")

# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
chart.set_xscale("log")
chart.set_xticks([1, 10, 100, 400])
chart.xaxis.set_major_formatter(ScalarFormatter())

# 2
chart = sns.lineplot(
    data=df_history, x="epoch", y="accuracy", label="학습 정확도", color="blue", ax=axes[1]
)
sns.lineplot(
    data=df_history, x="epoch", y="val_accuracy", label="검증 정확도", color="red", ax=chart
)
chart.set_title("설비 분류 정확도 변화")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("정확도 (Accuracy)")

# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다. (로그 변환)
chart.set_xscale("log")
chart.set_xticks([1, 10, 100, 400])
chart.xaxis.set_major_formatter(ScalarFormatter())

# 저장
plot_path = outputs_dir / "06_machine_learning.png"
plt.savefig(plot_path)

# 차트 표시
plt.tight_layout()
plt.show()

