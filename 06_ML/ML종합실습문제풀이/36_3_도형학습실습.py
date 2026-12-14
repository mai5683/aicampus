"""
모델 학습 및 저장

문제 : https://gist.github.com/hiphop5782/83dc64c246cfbe91913e14c9cb445f8e
"""
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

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

# 커스텀 전처리 함수
def add_circularity(data):
    copy = data.copy()
    copy["circularity"] = (4 * np.pi * copy["area"]) / (copy["perimeter"] ** 2)
    return copy

# CSV 불러와서 특징(X)과 정답(y) 분리
root_folder = Path(__file__).resolve().parent #ML 폴더
csv_path = root_folder / "data" / "shape_features.csv"

# 안전장치 - 파일 없는 경우
if not csv_path.is_file(): # 반드시 파일이어야 함
    raise SystemExit("파일이 존재하지 않습니다")

# csv를 읽어와서 DataFrame으로 변환
df = pd.read_csv(csv_path, encoding="utf-8-sig")
# print(df, "\n")

# 컬럼 미리 지정
feature_names = ["area", "perimeter", "aspect_ratio", "vertexes"]

# 특징 및 정답 분리
X = df[feature_names]
y = df["label"]

# 최소한의 파이프라인
model_pipeline = Pipeline([
    ("add", FunctionTransformer(add_circularity)),     # 원형도 추가
    ("scaler", StandardScaler()),                      # 전체 스케일링
    ("model", KNeighborsClassifier(n_neighbors=2))     # 모델
])

# 학습 및 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 학습
model_pipeline.fit(X_train, y_train)

# 성능 평가
# 학습 정확도(%), 테스트 정확도(%), 혼동행렬(confusion_matrix), 분류 리포트(classification_report)를 출력
train_acc = model_pipeline.score(X_train, y_train) * 100
# test_acc = model_pipeline.score(X_test, y_test) * 100
predictions = model_pipeline.predict(X_test)
test_acc = accuracy_score(y_test, predictions) * 100
print(f"학습 정확도(%) = {train_acc:.2f}")
print(f"테스트 정확도(%) = {test_acc:.2f}")

# print(f"모델의 클래스 = {model_pipeline.classes_}")
shape_names = model_pipeline.classes_

cm = confusion_matrix(y_test, predictions, labels=shape_names)
df_cm = pd.DataFrame(cm, index=shape_names, columns=shape_names)
print(df_cm)

print()

print(classification_report(
    y_test, predictions,
    # labels=shape_names,
    digits=4
))

# 히트맵 시각화
chart = sns.heatmap(
    df_cm,
    annot=True, fmt="d",
    cmap="Blues",
    cbar=False,
    square=True
)

chart.set_title("도형 분류 혼동행렬 (K=2)", fontsize=25)
chart.set_xlabel("예측 도형")
chart.set_ylabel("실제 도형")

plt.tight_layout()
plt.show()

# 모델 저장
model_folder = root_folder / "models"
model_folder.mkdir(exist_ok=True) #없으면 폴더 생성
model_path = model_folder / "shape_knn.joblib"

# 배운대로
# joblib.dump(model_pipeline, model_path) # 파이프라인 + 경로

# 더 많은 정보를 묶어서
package = {
    "model":model_pipeline,
    "feature_names": ["area", "perimeter", "aspect_ratio", "vertexes", "circularity"],
    "class_names": shape_names,
    "best_k": 2
}
joblib.dump(package, model_path)

print("파이프라인 저장 완료")


