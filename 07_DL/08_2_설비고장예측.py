"""
# 딥러닝 실습 5-2 : 저장된 설비 고장 모델 불러와 불균형 평가·임계값 비교 및 예측 (Keras)

파일명 : `08_2_설비고장예측.py`

`08_1_설비고장예측학습.py`에서 저장한 모델(`models/08_ai4i_failure.keras`), 원본 데이터(`data/ai4i2020.csv`), 학습 기록(`models/08_ai4i_failure_history.csv`)을 불러와 불균형 데이터의 혼동행렬·임계값 차이를 분석하고 신규 운전 조건을 판정하세요.

[요구사항]
1. 저장된 모델과 두 CSV 파일(`data/ai4i2020.csv`, `models/08_ai4i_failure_history.csv`)을 불러오고 `model.summary()`를 출력하세요.
2. `08_1`과 같은 조건(`test_size=0.2`, `random_state=42`, 비율 유지)으로 테스트 데이터(2,000건)를 분리해 `model.evaluate()`로 테스트 손실·정확도를 출력하세요.
3. 테스트 데이터에 대해 판정 임계값 `0.5`와 `0.2` 각각의 혼동행렬(`confusion_matrix`)과 분류 리포트(`classification_report`)를 출력해 고장 재현율(Recall) 차이를 비교하세요.
4. 아래 `new_X` 3건의 고장 확률(%)과 임계값 `0.2` 기준 판정 결과를 `DataFrame`으로 출력하세요.
5. 학습 기록 CSV로 학습·검증 손실과 정확도 곡선을 Seaborn 1행 2열 그래프로 그려 `outputs/08_ai4i_learning.png`로 저장하고 화면에 표시하세요.

[추가 질문]
1. 임계값을 `0.5`에서 `0.2`로 낮추면 고장 클래스(`1`)의 재현율(Recall)과 정밀도(Precision)는 각각 어떻게 변하나요?
2. 고장 발생 시 공장 라인 정지 피해가 매우 크다면, 임계값 `0.5`와 `0.2` 중 어느 쪽이 실무적으로 더 유리할까요?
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

# 경로 설정
base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"
models_dir = base_dir / "models"
outputs_dir = base_dir / "outputs"
outputs_dir.mkdir(exist_ok=True)

FEATURE_COLS = [
    "Air temperature",
    "Process temperature",
    "Rotational speed",
    "Torque",
    "Tool wear",
]
TARGET_COL = "Machine failure"

# 신규 설비 운전 조건 3건: [공기온도(K), 공정온도(K), 회전속도(rpm), 토크(Nm), 공구마모(min)]
new_X = np.array([
    [300.0, 310.0, 1550.0, 38.0,  60.0],   # 정상 운전 범위
    [303.5, 311.5, 1320.0, 62.0, 215.0],   # 과부하 + 고마모 위험
    [304.0, 312.0, 1280.0, 58.0, 180.0],   # 저속 + 온도차 축소(방열 불량 위험)
], dtype=np.float32)


# --------------------------------------------------
# 1. 저장된 모델(.keras)과 CSV 파일 불러오기
# --------------------------------------------------
model_path = models_dir / "08_ai4i_failure.keras"
csv_path = data_dir / "ai4i2020.csv"
history_path = models_dir / "08_ai4i_failure_history.csv"

if not model_path.is_file() or not csv_path.is_file():
    raise SystemExit("먼저 08_1_설비고장예측학습풀이.py를 실행해 데이터와 모델을 준비하세요.")

model = tf.keras.models.load_model(model_path)
df = pd.read_csv(csv_path)
df.columns = df.columns.str.replace(r"\s*\[.*\]", "", regex=True)
df_history = pd.read_csv(history_path)

print("=== 1. 불러온 모델 구조 ===")
model.summary()


# --------------------------------------------------
# 2. 테스트 데이터 분리 및 기본 평가
# --------------------------------------------------
X = df[FEATURE_COLS].to_numpy(dtype=np.float32)
y = df[TARGET_COL].to_numpy(dtype=np.float32)

_, X_test, _, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
test_probs = model.predict(X_test, verbose=0).flatten()
y_test_int = y_test.astype(int)

print("\n=== 2. 테스트 기본 평가 (2,000건) ===")
print(f"테스트 손실(Loss) : {test_loss:.4f}")
print(f"테스트 정확도(Acc): {test_acc * 100:.2f}%")


# --------------------------------------------------
# 3. 임계값 0.5 vs 0.2 혼동행렬 및 분류 리포트 비교
# --------------------------------------------------
for threshold in [0.5, 0.2]:
    preds = (test_probs >= threshold).astype(int)
    print(f"\n=== 3. 임계값 {threshold:.1f} 기준 평가 ===")
    print("혼동행렬 (행=실제 [정상(0), 고장(1)], 열=예측 [정상(0), 고장(1)]):")
    print(confusion_matrix(y_test_int, preds))
    print(classification_report(y_test_int, preds, target_names=["정상(0)", "고장(1)"], zero_division=0))


# --------------------------------------------------
# 4. 신규 설비 운전 조건 3건 판정 (임계값 0.2 적용)
# --------------------------------------------------
new_probs = model.predict(new_X, verbose=0).flatten()

df_result = pd.DataFrame(new_X, columns=["공기온도(K)", "공정온도(K)", "회전속도(rpm)", "토크(Nm)", "공구마모(min)"])
df_result["고장확률(%)"] = np.round(new_probs * 100, 2)
df_result["판정(0.2기준)"] = np.where(new_probs >= 0.2, "고장 위험(1)", "정상(0)")

print("=== 4. 신규 설비 운전 조건 판정 ===")
print(df_result.to_string(index=False))


# --------------------------------------------------
# 5. 학습·검증 손실 및 정확도 곡선 시각화 (Seaborn)
# --------------------------------------------------
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Malgun Gothic",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 15,
        "axes.titleweight": "bold",
        "axes.titlepad": 12,
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.15,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.autolayout": True,
        "savefig.dpi": 150,
    },
)

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

sns.lineplot(data=df_history, x="epoch", y="loss", label="학습 손실", color="#d63031", linewidth=1.8, ax=axes[0])
sns.lineplot(data=df_history, x="epoch", y="val_loss", label="검증 손실", color="#6c5ce7", linewidth=1.8, linestyle="--", ax=axes[0])
axes[0].set_title("AI4I 설비 고장 분류 손실 변화")
axes[0].set(xlabel="반복 횟수 (Epoch)", ylabel="손실 (Binary Crossentropy)")

sns.lineplot(data=df_history, x="epoch", y="accuracy", label="학습 정확도", color="#00b894", linewidth=1.8, ax=axes[1])
sns.lineplot(data=df_history, x="epoch", y="val_accuracy", label="검증 정확도", color="#fdcb6e", linewidth=1.8, linestyle="--", ax=axes[1])
axes[1].set_title("AI4I 설비 고장 분류 정확도 변화")
axes[1].set(xlabel="반복 횟수 (Epoch)", ylabel="정확도 (Accuracy)")
axes[1].set_ylim(0.92, 1.005)

plot_path = outputs_dir / "08_ai4i_learning.png"
plt.savefig(plot_path)
print("\n학습 곡선 저장:", plot_path)
plt.show()

# --------------------------------------------------
# [추가 질문 해설]
# 1. 임계값을 0.5 -> 0.2로 낮추면 고장 의심 판정이 늘어나 실제 고장을 놓치는 오류(FN)가 줄어
#    재현율(Recall)은 올라가고, 정상을 고장으로 오인하는 경보(FP)가 늘어 정밀도(Precision)는 내려갑니다.
# 2. 설비 돌발 고장으로 인한 라인 정지 피해가 예방 점검 비용보다 훨씬 크다면,
#    임계값을 0.2처럼 낮춰 고장 재현율(Recall)을 확보하는 쪽이 실무적으로 훨씬 유리합니다.
# --------------------------------------------------

# 아래에 코드를 작성하세요.