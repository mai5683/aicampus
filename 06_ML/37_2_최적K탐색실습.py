
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score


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
# 원형도 파생 특징 함수
# -------------------------------------------------------------------
def add_circularity(data):
    df = data.copy()    # df 복사본 생성
    df["circularity"] = (4 * np.pi * df["area"] / (df["perimeter"] ** 2))
    return df

X_test_circularity = add_circularity(X)
print(X_test_circularity.head())    # 함수 정상 작동 확인
print("─" * 60)


# -------------------------------------------------------------------
# 표준화 미적용 모델 교차검증 (K=5)
# -------------------------------------------------------------------
model = Pipeline([
    ("circularity", FunctionTransformer(add_circularity)),
    ("knn", KNeighborsClassifier(n_neighbors=5))
])

# 5겹 교차 검증
scores = cross_val_score(model, X, y, cv=5)

print(scores)
print(type(scores))

# 평균 정확도 및 표준편차
print(f"평균 = {np.mean(scores) * 100:.2f} %")
print(f"표준편차 = {np.std(scores) * 100:.2f} %")
print("─" * 60)


# -------------------------------------------------------------------
# 표준화 적용 및 최적 K 탐색
# -------------------------------------------------------------------
k_values = [1, 3, 5, 7, 9, 11, 13, 15]
mean_scores = []
std_scores = []

print("<표준화 적용 모델 교차검증 결과>")

for k in k_values:
    model_scaled = Pipeline([
        ("circularity", FunctionTransformer(add_circularity)),
        ("scaler", StandardScaler()),
        ("knn", KNeighborsClassifier(n_neighbors=k))
    ])

    scores_scaled = cross_val_score(model_scaled, X, y, cv=5)   # K값별 5겹 교차검증 정확도
    mean_scores.append(np.mean(scores_scaled))                  # K값별 평균 정확도
    std_scores.append(np.std(scores_scaled))                    # K값별 표준편차

    print(f"K = {k:2d} | "
          f"평균 정확도 = {np.mean(scores_scaled) * 100:.2f} % | "
          f"표준편차 = {np.std(scores_scaled) * 100:.2f} %")

print("─" * 60)

# 최적 K값
best_index = np.argmax(mean_scores)     # 평균 정확도가 가장 높은 값의 인덱스
best_k = k_values[best_index]           # 최적 이웃 개수
best_mean = mean_scores[best_index]     # 최고 평균 정확도
best_std = std_scores[best_index]       # 해당 K의 표준편차

print(f"최적 K값 : {best_k}")
print(f"평균 정확도 : {best_mean * 100:.2f} %")
print(f"표준편차 : {best_std * 100:.2f} %")
print("─" * 60)


# -------------------------------------------------------------------
# K값별 평균 정확도 시각화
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

# 평균 정확도를 백분율로 변환
mean_percent = np.array(mean_scores) * 100

# K값별 평균 정확도 꺾은선 그래프
sns.lineplot(
    x=k_values,
    y=mean_percent,
    marker="o",
    linewidth=2,
    color="black",
    label="5-Fold 평균 정확도"
)

# 최적 K값 강조
plt.scatter(
    best_k, best_mean * 100,
    color="red",
    marker="X",
    s=100,      # 점의 크기
    zorder=5,   # 최적 K값의 점을 그래프 선보다 앞에 표시
    label=f"최적 K={best_k}"
)

# 그래프 제목 및 축 설정
plt.title("K값에 따른 평균 정확도")
plt.xlabel("K (이웃 개수)")
plt.ylabel("평균 정확도 (%)")
plt.xticks(k_values)
plt.legend()
plt.show()


# -------------------------------------------------------------------
# 추가 질문 1
# -------------------------------------------------------------------
# StandardScaler() 적용 전과 후의 KNN 교차검증 정확도 차이
# : 적용 전 → 평균 정확도 36.88%
# : 적용 후 → 95.62%

# 그 이유는?
# : KNN은 데이터 사이의 거리를 계산하여 분류하는 모델인데,
#   면적이나 둘레는 원형도나 꼭짓점 개수에 비해 수치의 변동 폭이 크다.
#   표준화를 하지 않으면 이러한 특징들이 거리 계산에 더 많은 영향을 주기 때문에
#   도형 분류가 어려워 정확도가 낮았던 것 같다.
#   표준화를 통해 각 특징의 스케일 차이를 줄여주었기 때문에
#   정확도가 크게 향상되었다고 생각된다.

# -------------------------------------------------------------------
# 추가 질문 2
# -------------------------------------------------------------------
# StandardScaler()를 전체 X에 미리 적용하지 않고
# Pipeline에 묶어 cross_val_score()에 넣어야 하는 이유는 무엇인가?
# : 전체 데이터를 미리 표준화하면 
#   학습에 사용하지 않는 검증 데이터 정보까지 표준화 기준에 반영된다.
#   교차검증의 목적은 학습하지 않은 새로운 데이터도 모델이 잘 분류할 수 있는지 확인하는 것인데
#   검증 데이터의 정보가 미리 사용되면 교차검증의 목적에 맞지 않게 된다.
#   Pipeline 안에서 표준화하면 교차검증을 할 때마다
#   해당 회차의 학습 데이터만을 기준으로 삼아 평균과 표준편차를 구하고,
#   같은 기준으로 검증 데이터 변환이 가능하다.
#   따라서 모델이 새로운 데이터를 얼마나 정확하게 분류하는지
#   보다 객관적으로 평가할 수 있게 된다.


