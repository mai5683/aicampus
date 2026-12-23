"""
# 딥러닝 실습 4-2 : 저장된 유방암 모델 불러와 평가·시각화 및 예측 (Keras)

파일명 : `07_2_유방암분류예측.py`

`07_1_유방암분류학습.py`에서 저장한 모델(`models/07_breast_cancer.keras`),
데이터(`models/07_breast_cancer_data.csv`), 학습 기록(`models/07_breast_cancer_history.csv`)을 불러와
테스트 성능 평가, 학습 곡선 시각화, 환자 샘플 판정을 수행하세요.

[요구사항]
1. 저장된 모델과 두 CSV 파일(데이터, 학습 기록)을 불러오고 `model.summary()`를 출력하세요.
2. 데이터 CSV를 `07_1`과 같은 조건(`test_size=0.2`, `random_state=42`, 비율 유지)으로 분리해 `model.evaluate()`로 테스트 손실·정확도를 출력하고, 혼동행렬(`confusion_matrix`)과 분류 리포트(`classification_report`)를 출력하세요.
3. 테스트 데이터 앞 5명(`X_test[:5]`)에 대해 모델이 예측한 양성 확률(%)과 `0.5` 기준 판정 결과, 실제 정답을 `DataFrame` 표로 출력하세요.
4. 학습 기록 CSV로 학습·검증 손실과 정확도 곡선을 Seaborn 1행 2열 그래프로 그려 `outputs/07_breast_cancer_learning.png`로 저장하고 화면에 표시하세요.

[추가 질문]
1. 이 데이터는 `0=악성(암)`, `1=양성(정상)`입니다. 악성 환자를 정상으로 놓치지 않으려면 양성(1) 판정 임계값을 `0.5`보다 높이는 게 좋을까요, 낮추는 게 좋을까요?
2. 학습·검증 손실 곡선에서 에폭이 커질수록 `val_loss`가 다시 올라가는 구간이 보인다면 어떤 현상을 의미할까요?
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
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

# 저장 경로 설정
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
outputs_dir = base_dir / "outputs"
outputs_dir.mkdir(exist_ok=True)

# [요구사항]
# 1. 저장된 모델과 두 CSV 파일(데이터, 학습 기록)을 불러오고 `model.summary()`를 출력하세요.
model_path = models_dir / "07_breast_cancer.keras"
data_path = models_dir / "07_breast_cancer_data.csv"
history_path = models_dir / "07_breast_cancer_history.csv"

# 안전장치
if not model_path.is_file():
    raise SystemExit("모델이 없습니다. 학습 먼저 진행하세요")

model = tf.keras.models.load_model(model_path)
print("모델을 불러왔습니다")
df_data = pd.read_csv(data_path, encoding="utf-8-sig")
print("데이터를 불러왔습니다")
df_history = pd.read_csv(history_path, encoding="utf-8-sig")
print("학습 이력을 불러왔습니다")

print()
print("<모델 구조>")
model.summary()

# 2. 데이터 CSV를 `07_1`과 같은 조건(`test_size=0.2`, `random_state=42`, 비율 유지)으로 분리해
# `model.evaluate()`로 테스트 손실·정확도를 출력하고, 혼동행렬(`confusion_matrix`)과
# 분류 리포트(`classification_report`)를 출력하세요.
# → 앞에서 학습데이터를 먼저 저장하고 테스트 데이터를 나중에 저장했다면... train_test_split()을 쓰지 않음
# → 전체 데이터에서 use를 기준으로 train/test를 분리 (검증용 데이터가 추가되어도 문제가 없고 시드 변화에 대처 가능)
# condition = df_data["use"] == "train"
# df_data_train = df_data[condition] # 학습 데이터 추출
condition = df_data["use"] == "test"
df_data_test = df_data[condition] # 테스트 데이터 추출

# X_train = df_data_train.drop(columns=["target", "use"]).to_numpy(dtype=np.float32)
# y_train = df_data_train["target"].to_numpy(dtype=np.float32)
X_test = df_data_test.drop(columns=["target", "use"]).to_numpy(dtype=np.float32)
y_test = df_data_test["target"].to_numpy(dtype=np.float32)

test_loss, test_acc = model.evaluate(X_test, y_test, verbose=1)


# 나머지 지표를 찍기 위해 예측 수행
test_probs = model.predict(X_test, verbose=1).flatten()
test_preds = (test_probs >= 0.9).astype(int) # 암 판정의 기준을 더 확대한다 (암판정 재현율이 올라가며 정밀도가 떨어짐)
# test_preds = (test_probs >= 0.5).astype(int)
# test_preds = (test_probs >= 0.1).astype(int) # 정상의 기준을 더 확대한다 (암판정 재현율이 떨어지며 정밀도가 올라감)
y_test_int = y_test.astype(int)

print("<테스트 성능 평가>")

print(f"테스트 손실 = {test_loss:.4f}")
print(f"테스트 정확도 = {test_acc*100:.2f}%")

print("[혼동행렬]")
cm = confusion_matrix(y_test_int, test_preds)
df_cm = pd.DataFrame(cm, index=["실제악성", "실제양성"], columns=["예측악성", "예측양성"])
print(df_cm)

print("[분류 리포트]")
print(classification_report(
    y_test_int, test_preds,
    target_names=["악성(0)", "양성(1)"],
    digits=4,
    zero_division=0
))

# 3. 테스트 데이터 앞 5명(`X_test[:5]`)에 대해 모델이 예측한 양성 확률(%)과
# `0.5` 기준 판정 결과, 실제 정답을 `DataFrame` 표로 출력하세요.
df_sample = pd.DataFrame({
    "순서" : range(1, 6),
    "양성확률(%)" : test_probs[:5] * 100,
    "모델의판정" : np.where(test_preds[:5] == 1, "양성(1)", "악성(0)"),
    "실제결과" : np.where(y_test_int[:5] == 1, "양성(1)", "악성(0)"),
    "정답여부" : np.where(test_preds[:5] == y_test_int[:5], "O", "X")
})
print("<최초 5명 테스트 결과>")
print(df_sample.to_string(index=False, formatters={"양성확률(%)" : "{:.2f}".format}))

# 4. 학습 기록 CSV로 학습·검증 손실과 정확도 곡선을 Seaborn 1행 2열 그래프로 그려
# `outputs/07_breast_cancer_learning.png`로 저장하고 화면에 표시하세요.
import matplotlib.pyplot as plt
import seaborn as sns
np.set_printoptions(suppress=True) # 과학적 표기법 미사용 (e+01)

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae Taom",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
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
chart.set_title("유방암 판정 손실 변화")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("손실 (Loss)")

# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
chart.set_xscale("log")
chart.set_xticks([1, 10, 100, 200])
chart.xaxis.set_major_formatter(ScalarFormatter())

# 2
chart = sns.lineplot(
    data=df_history, x="epoch", y="accuracy", label="학습 정확도", color="blue", ax=axes[1]
)
sns.lineplot(
    data=df_history, x="epoch", y="val_accuracy", label="검증 정확도", color="red", ax=chart
)
chart.set_title("유방암 판정 정확도 변화")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("정확도 (Accuracy)")

# 초반의 차이를 강조해서 보여주고 싶다면 차트를 변형시켜야 한다 (로그 변환)
chart.set_xscale("log")
chart.set_xticks([1, 10, 100, 200])
chart.xaxis.set_major_formatter(ScalarFormatter())

# 저장
plot_path = outputs_dir / "07_breast_cancer_learning.png"
plt.savefig(plot_path)

# 차트 표시
plt.tight_layout()
plt.show()

# [추가 질문]
# 1. 이 데이터는 `0=악성(암)`, `1=양성(정상)`입니다. 악성 환자를 정상으로 놓치지 않으려면 양성(1) 판정 임계값을 `0.5`보다 높이는 게 좋을까요, 낮추는 게 좋을까요?
#   → 판정 임계값을 높일 수록 암 판정의 재현율은 올라가며, 정밀도는 떨어집니다.
# 2. 학습·검증 손실 곡선에서 에폭이 커질수록 `val_loss`가 다시 올라가는 구간이 보인다면 어떤 현상을 의미할까요?
#   → 과적합이 의심되는 구간입니다.
#   → 현재 지정된 횟수를 다 채워야 하기 때문에 이 구간이 나와도 학습을 멈출 수가 없습니다.
#   → 향후 EarlyStopping 설정으로 해결 가능

df_sample = pd.DataFrame({
    "순서" : range(1, len(y_test_int)+1),
    "양성확률(%)" : test_probs * 100,
    "모델의판정" : np.where(test_preds == 1, "양성(1)", "악성(0)"),
    "실제결과" : np.where(y_test_int == 1, "양성(1)", "악성(0)"),
    "정답여부" : np.where(test_preds == y_test_int, "O", "X")
})

print("<암을 놓친 케이스>")
condition = (df_sample["실제결과"] == "악성(0)") & (df_sample["정답여부"] == "X")
print(df_sample[condition])


