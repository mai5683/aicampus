
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from shape_core import add_circularity


# -------------------------------------------------------------------
# 데이터 불러오기 및 특징과 정답 분리
# -------------------------------------------------------------------

base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"
csv_path = data_dir / "shape_features.csv"

if csv_path.is_file():
    print("[완료] 특징 데이터 CSV 파일을 확인했습니다.")
else:
    print("[오류] 특징 데이터 CSV 파일이 존재하지 않습니다.")
    print(f"확인 경로 : {csv_path}")
    exit()

print()

df = pd.read_csv(csv_path)

X = df[["area", "perimeter", "aspect_ratio", "vertexes"]]
y = df["label"]

print(df.head())
print("─" * 60)


# -------------------------------------------------------------------
# 데이터 분리
# -------------------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print("<데이터 분리>")
print(f"전체 데이터 : {len(X)}개")
print(f"학습 데이터 : {len(X_train)}개")
print(f"테스트 데이터 : {len(X_test)}개")
print("─" * 60)


# -------------------------------------------------------------------
# 최적 K값 설정 및 파이프라인 구성과 학습
# -------------------------------------------------------------------
BEST_K = 1
model_scaled = Pipeline([
    ("add", FunctionTransformer(add_circularity)),
    ("scaler", StandardScaler()),
    ("knn", KNeighborsClassifier(n_neighbors=BEST_K))
])

model_scaled.fit(X_train, y_train)


# -------------------------------------------------------------------
# 모델 성능 평가
# -------------------------------------------------------------------
train_pred = model_scaled.predict(X_train)
test_pred = model_scaled.predict(X_test)

train_acc = accuracy_score(y_train, train_pred)
test_acc = accuracy_score(y_test, test_pred)

print("<모델 성능 평가>")
print(f"학습 정확도 : {train_acc * 100:.2f} %")
print(f"테스트 정확도 : {test_acc * 100:.2f} %")
print("─" * 60)


# -------------------------------------------------------------------
# 혼동행렬 및 분류 리포트
# -------------------------------------------------------------------
labels = model_scaled.classes_
# print(labels)       # 도형 클래스 종류 및 순서 확인

cm = confusion_matrix(y_test, test_pred, labels=labels)
report = classification_report(y_test, test_pred, labels=labels, digits=4)

print("<혼동행렬>")
print(cm, "\n")
print("<분류 리포트>")
print(report)

print("─" * 60)


# -------------------------------------------------------------------
# 학습 모델 저장
# -------------------------------------------------------------------
models_dir = base_dir / "models"
models_dir.mkdir(parents=True, exist_ok=True)

model_path = models_dir / "shape_knn.joblib"

model_data = {
    "model": model_scaled,
    "raw_features": X.columns.tolist(),
    "best_k": BEST_K
}

joblib.dump(model_data, model_path)

print("<학습 모델 저장>")
if model_path.is_file():
    print("[완료] 학습 모델이 저장되었습니다.")
    print(f"저장 경로 : {model_path}")
else:
    print("[오류] 학습 모델이 저장되지 않았습니다.")
    print(f"저장 경로 : {model_path}")
    exit()


# -------------------------------------------------------------------
# 혼동행렬 시각화
# -------------------------------------------------------------------
# 공통 테마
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

# 히트맵으로 시각화
chart = sns.heatmap(
    data=cm,
    annot=True, fmt="d",
    cmap="Blues",
    square=True,
    linewidths=0.5,
    linecolor="white"
)

plt.title("혼동행렬", fontsize=22)
plt.xlabel("예측값", fontsize=14)
plt.ylabel("실제값", fontsize=14)

chart.set_xticklabels(labels, rotation=0)
chart.set_yticklabels(labels, rotation=45)

plt.show()


# -------------------------------------------------------------------
# 추가 질문
# -------------------------------------------------------------------
# add_circularity와 StandardScaler를 파이프라인에 함께 묶어 저장하면
# 예측 파일(37_4)에서 어떤 점이 안전하고 편해지나요?

# : 파이프라인으로 묶어서 저장하면 새로운 도형을 예측할 때
#   원형도를 계산하거나 표준화하는 코드를 다시 작성할 필요 없이
#   한 번에 전처리부터 예측까지 진행할 수 있다.

#   또한 KNN은 학습 데이터와 새로운 데이터의 표준화 기준이 같아야 하는데
#   파이프라인으로 묶어두면 이미 구해 놓은 평균과 표준편차를 그대로 사용하므로
#   새로운 도형도 같은 기준으로 표준화할 수 있다.

#   따라서 전처리 과정에서 일부 코드를 빠뜨린다거나
#   기준을 다르게 적용하는 등의 실수를 줄일 수 있고,
#   학습할 때와 동일한 방식으로 예측할 수 있다.


