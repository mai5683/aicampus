"""
# 딥러닝 실습 4-2 : 저장된 유방암 모델 불러와 평가·시각화 및 예측 (Keras)

파일명 : `07_2_유방암분류예측.py`

`07_1_유방암분류학습.py`에서 저장한 모델(`models/07_breast_cancer.keras`), 데이터(`models/07_breast_cancer_data.csv`), 학습 기록(`models/07_breast_cancer_history.csv`)을 불러와 테스트 성능 평가, 학습 곡선 시각화, 환자 샘플 판정을 수행하세요.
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

if not model_path.is_file():
    raise SystemExit("모델이 존재하지 않습니다. 학습을 먼저 수행하세요.")

model = tf.keras.models.load_model(model_path)
df_data = pd.read_csv(data_path)
df_history = pd.read_csv(history_path)
print("정보 불러오기 완료")

model.summary()

# 2. 데이터 CSV를 `07_1`과 같은 조건(`test_size=0.2`, `random_state=42`, 비율 유지)으로 분리해
#    `model.evaluate()`로 테스트 손실·정확도를 출력하고,
#    혼동행렬(`confusion_matrix`)과 분류 리포트(`classification_report`)를 출력하세요.
X = df_data.drop(columns=["target"]).to_numpy(dtype=np.float32)
y = df_data["target"]

_, X_test, _, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)

print()
print("<모델 평가>")
print(f"손실 평가 : {test_loss:.4f}")
print(f"정확도 평가 : {test_acc*100:.2f}%")
print()

test_probs = model.predict(X_test, verbose=0).flatten()
test_preds = (test_probs >= 0.5).astype(int)

cm = confusion_matrix(y_test, test_preds)
df_cm = pd.DataFrame(
    cm, index=["실제악성", "실제양성"], columns=["예측악성", "예측양성"]
)
print("<혼동행렬>")
print(df_cm, "\n")

report = classification_report(
    y_test, test_preds,
    target_names=["0=악성", "1=양성"]
)
print("<분류 리포트>")
print(report, "\n")

# 3. 테스트 데이터 앞 5명(`X_test[:5]`)에 대해 모델이 예측한 양성 확률(%)과
#    `0.5` 기준 판정 결과, 실제 정답을 `DataFrame` 표로 출력하세요.
sample_probs = test_probs[:5]   # 예측 확률
sample_preds = test_preds[:5]   # 예측 판정 (0, 1)
sample_y = y_test[:5]           # 실제 정답 (0, 1)

pred_labels = np.where(sample_preds == 1, "양성", "악성")
real_labels = np.where(sample_y == 1, "양성", "악성")

df_result = pd.DataFrame({
    "판정 결과" : pred_labels,
    "실제 정답" : real_labels,
    "양성 확률(%)" : sample_probs * 100
})

print("<테스트 데이터 5건 예측 결과>")
print(df_result.to_string(
    index=False, formatters={"양성 확률(%)":"{:.2f}".format}
))

# 4. 학습 기록 CSV로 학습·검증 손실과 정확도 곡선을 Seaborn 1행 2열 그래프로 그려
#    `outputs/07_breast_cancer_learning.png`로 저장하고 화면에 표시하세요.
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

fig, axes = plt.subplots(1, 2, figsize=(11, 5))

# (좌) 학습 및 검증 손실 변화
chart = sns.lineplot(
    data=df_history, x="epoch", y="loss", label="학습 손실", color="blue", ax=axes[0]
)
sns.lineplot(
    data=df_history, x="epoch", y="val_loss", label="검증 손실", color="red", ax=chart
)
chart.set_title("유방암 분류 손실 변화")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("손실 (Loss)")

# (우) 학습 및 검증 정확도 변화
chart = sns.lineplot(
    data=df_history, x="epoch", y="accuracy", label="학습 정확도", color="blue", ax=axes[1]
)
sns.lineplot(
    data=df_history, x="epoch", y="val_accuracy", label="검증 정확도", color="red", ax=chart
)
chart.set_title("유방암 분류 정확도 변화")
chart.set_xlabel("반복 횟수 (Epoch)")
chart.set_ylabel("정확도 (Accuracy)")

plt.tight_layout()
plot_path = outputs_dir / "07_breast_cancer_learning.png"
plt.savefig(plot_path)

plt.show()


# [추가 질문]
# 1. 이 데이터는 `0=악성(암)`, `1=양성(정상)`입니다.
#    악성 환자를 정상으로 놓치지 않으려면 양성(1) 판정 임계값을 `0.5`보다 높이는 게 좋을까요, 낮추는 게 좋을까요?
# 2. 학습·검증 손실 곡선에서 에폭이 커질수록 `val_loss`가 다시 올라가는 구간이 보인다면 어떤 현상을 의미할까요?