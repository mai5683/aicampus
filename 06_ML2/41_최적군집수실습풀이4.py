"""
# 머신러닝 실습 : 쇼핑몰 고객의 최적 군집 수(K) 찾기
파일명 : `41_최적군집수실습.py`

쇼핑몰 고객 30명의 '월방문횟수'와 '월평균구매액' 데이터를 이용해 가장 적절한 그룹 개수(K)를 엘보우 기법으로 찾고 최종 군집화를 수행하세요.

## [데이터]
- 월방문횟수 : 한 달 평균 쇼핑몰 접속 횟수 (회)
- 월평균구매액 : 한 달 평균 결제 금액 (만 원)

## [요구사항]
1. `num_cols = ["월방문횟수", "월평균구매액"]`으로 수치형 열을 지정하고 `X = df[num_cols]`를 준비하세요.
2. K를 1부터 7까지(range(1, 8)) 바꿔 가며 `ColumnTransformer` + `StandardScaler` + `KMeans` 파이프라인을 학습하고, 각 K의 이너셔(`pipe.named_steps["kmeans"].inertia_`)를 리스트에 저장해 출력하세요.
3. K에 따른 이너셔 꺾은선 그래프(엘보우 그래프)를 Seaborn으로 그려 그래프가 급격히 꺾이는 최적의 K를 확인하세요.
4. 확인한 최적의 K로 파이프라인을 다시 학습하고, 그룹별 평균과 최종 군집 산점도(중심점 포함)를 출력·표시하세요.
5. 학습된 파이프라인의 `predict()`로 아래 신규 고객 3명이 어느 그룹에 속하는지 예측해 보세요.
   - `new_customers`: (방문 2회, 구매 3만 원), (방문 10회, 구매 18만 원), (방문 25회, 구매 60만 원)

[생각할 문제] (코드 맨 아래 주석으로 작성)
1. 이너셔 그래프에서 팔꿈치처럼 꺾이는 지점(최적의 K)은 몇 인가요?
2. `K=7`로 나누면 이너셔 값은 훨씬 작아지는데, 왜 `K=7`을 선택하지 않을까요?
3. 나뉜 그룹별 평균을 보고, 각 그룹에 어떤 마케팅 이름(예: VIP 고객 등)을 붙일 수 있을까요?

※ 연습용 가상 데이터입니다.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.impute import KNNImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import numpy as np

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

df = pd.DataFrame({
    "월방문횟수": [
        1, 2, 1, 3, 2, 1, 2, 3, 2, 1,
        8, 9, 10, 8, 11, 9, 10, 12, 9, 11,
        22, 25, 24, 21, 26, 23, 25, 27, 24, 22
    ],
    "월평균구매액": [
        2, 3, 1, 4, 2, 3, 2, 3, 4, 2,
        15, 18, 16, 14, 20, 17, 19, 21, 16, 18,
        55, 62, 58, 52, 65, 60, 63, 68, 59, 54
    ]
})

# 최적의 K 구하기

# 특징 분리
num_cols = ["월방문횟수", "월평균구매액"]
X = df[num_cols]

k_list = range(1, 8)
inertia_list = []

for k in k_list:
    pipe = Pipeline([
        ("prep", ColumnTransformer(
            transformers=[
                ("num", Pipeline([
                    ("scaler", StandardScaler()),
                    # ("imputer", KNNImputer(n_neighbors=5))
                ]), num_cols)
            ],
            verbose_feature_names_out=False
        )),
        ("model", KMeans(n_clusters=k, n_init=10, random_state=42))
    ])
    pipe.fit(X)
    # inertia = pipe.named_steps["model"].inertia_
    inertia = pipe["model"].inertia_ # 혹은 pipe[-1] 도 가능
    # print(f"k = {k} , inertia = {inertia:.2f}")
    inertia_list.append(inertia)

# inertia_list 확인
# print(inertia_list)

# (추가) 차분을 사용하여 추세를 제거하고 변화를 확인
# 명령 : np.diff()
# print(np.diff(inertia_list))
# print(np.diff(inertia_list, n=2))
best_k = np.argmax(np.diff(inertia_list, n=2)) + 2
print(f"k = {best_k}")

# 차트를 그려서 확인
df_elbow = pd.DataFrame({
    "K" : k_list,
    "Inertia" : inertia_list
})
print("<Inertia 리스트>")
print(df_elbow, "\n")

chart = sns.lineplot(
    data=df_elbow,
    x="K", y="Inertia",
    marker="o"
)

chart.axvline(
    x=best_k,
    color="red",
    linestyle="--",
    alpha=0.5,
    label="최적의 K"
)
chart.set_title("최적의 K찾기 결과")
chart.set_xlabel("군집 수(K)")
chart.set_ylabel("군집 내 제곱합(Inertia)")
chart.legend()

plt.tight_layout()
plt.show()

# 학습
pipe = Pipeline([
    ("prep", ColumnTransformer(
        transformers=[
            ("num", Pipeline([
                ("scaler", StandardScaler()),
                # ("imputer", KNNImputer(n_neighbors=5))
            ]), num_cols)
        ],
        verbose_feature_names_out=False
    )),
    ("model", KMeans(n_clusters=best_k, n_init=10, random_state=42))
])

# 분류결과와 결합
result = df.copy()
pipe.fit(X)
result["그룹"] = pipe.predict(X)
# result["그룹"] = pipe.fit_predict(X)

# 그룹별 평균을 구하거나 StandardScaler를 역산
print("<그룹별 평균>")
print(result.groupby("그룹")[num_cols].mean().round(1))
print()
print("<역산 결과>")
num_scaler = pipe["prep"].named_transformers_["num"]["scaler"]
centers = num_scaler.inverse_transform(
    pipe["model"].cluster_centers_
)
df_centers = pd.DataFrame(centers, columns=num_cols)
df_centers.index.name = "그룹"
print(df_centers.round(1))
print()

# 예측
# - `new_customers`:
#   (방문 2회, 구매 3만 원),
#   (방문 10회, 구매 18만 원),
#   (방문 25회, 구매 60만 원)
new_customers = pd.DataFrame({
    "월방문횟수" : [2, 10, 25],
    "월평균구매액" : [3, 18, 60]
})
new_predictions = pipe.predict(new_customers)

new_result = new_customers.copy()
new_result["그룹"] = new_predictions

print("<신규 고객 예측>")
print(new_result, "\n")

# 시각화
chart = sns.scatterplot(
    data=result,
    x="월방문횟수",
    y="월평균구매액",
    hue="그룹",
    s=75
)

sns.scatterplot(
    data=df_centers,
    x="월방문횟수",
    y="월평균구매액",
    color="red",
    marker="X",
    s=200,
    label="군집 중심"
)

chart.set_title("기존 고객 군집 분석 결과")
chart.set_xlabel("월 방문횟수")
chart.set_ylabel("월 평균구매액(만원)")
plt.tight_layout()
plt.show()








