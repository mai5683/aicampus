"""
# 머신러닝 실습 2 : 품종을 숨긴 펭귄 군집화 (K-means 비지도 학습)

파일명 : `39_펭귄분류실습.py`

17번에서 지도 학습(KNN)으로 풀었던 Seaborn `penguins` 데이터를
이번에는 **정답(`species`)을 숨기고** 4가지 신체 수치만으로 3개 그룹으로 묶어 보세요.

## [데이터]
- 특징(X) : bill_length_mm(부리 길이), bill_depth_mm(부리 깊이),
            flipper_length_mm(날개 길이), body_mass_g(몸무게)
- 제외    : species(품종 — 학습에 사용 금지, 사후 비교용), island, sex

## [요구사항]
1. `sns.load_dataset("penguins")`에서 4개 수치 특징의 결측치 행을 제거(`dropna`)하고 `X`를 준비하세요.
2. `Pipeline`으로 `StandardScaler()`와 `KMeans(n_clusters=3, random_state=42, n_init=10)`를 묶어 학습하세요.
3. 그룹별 4개 특징 평균과 원래 단위로 복원한 군집 중심(`inverse_transform`)을 출력하세요.
4. 숨겨두었던 실제 `species`와 모델이 나눈 `그룹`을 `pd.crosstab()`으로 비교 출력하세요.
5. 아래 `new_penguins` 2마리를 `pipe.predict()`로 예측해 어느 그룹에 배정되는지 출력하세요.
6. `bill_length_mm`(x축) vs `flipper_length_mm`(y축) 산점도에 그룹별 색상과 군집 중심(빨간 X)을 그리세요.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Seaborn 테마와 한글 폰트 설정
sns.set_theme(
    style="whitegrid",
    font="Malgun Gothic",
    rc={"axes.unicode_minus": False},
)

# 데이터 로드
df = sns.load_dataset("penguins")

feature_cols = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]


# 아래에 코드를 작성하세요.
# print("<데이터 출력>")
# print(df, "\n")

# 특징 추출
X = df[feature_cols]
print("<데이터 출력>")
print(df, "\n")

# 결측치 제거
# - how 옵션을 통해서 상황을 제시 (any / all)
# X = X.dropna(subset=feature_cols)             # feature_cols 항목 중에 결측치가 존재하면 제거
X = X.dropna(subset=feature_cols, how="all")    # feature_cols 항목 전부 다 결측치어야 제거

# 결측치 확인
print("<결측치 확인>")
print(X.isna().sum(), "\n")

# 학습 테스트 분리는 필요 없음 (비지도학습)

# 파이프라인 구성
# (1) 간단한 파이프라인 (ColumnsTransformer 없음)
# (2) 정석적인 파이프라인 (ColumnsTransformer 있음)

# (1-1) 결측치를 중앙값으로 대체하고 스케일링해서 KMeans 수행 (연속적인 데이터에 유리)
# pipe = Pipeline([
#     ("imputer", SimpleImputer(strategy="median")),                  # 결측치 처리
#     ("scaler", StandardScaler()),                                   # 스케일링 처리
#     ("model", KMeans(n_clusters=3, random_state=42, n_init=10)),    # 모델
# ])

# (1-2) 스케일링 먼저 하고 근접한 값으로 결측치를 대체해서 KMeans 수행 (군집화된 데이터에 유리)
# pipe = Pipeline([
#     ("scaler", StandardScaler()),               # 스케일링 처리 (결측치는 통과)
#     ("imputer", KNNImputer(n_neighbors=5)),     # 결측치를 근접 이웃 5명 값으로 대체
#     ("model", KMeans(n_clusters=3, random_state=42, n_init=10))     # 모델
# ])

# (2)
pipe = Pipeline([
    # 전처리
    ("prep", ColumnTransformer(
        transformers=[
            # 수치형 데이터 컬럼 처리
            ("num", Pipeline([
                # 스케일링 처리 (결측치는 통과)
                ("scaler", StandardScaler()),
                # 결측치를 근접 이웃 5명 값으로 대체
                ("imputer", KNNImputer(n_neighbors=5)),
            ]), feature_cols)
            # 범주형 데이터 컬럼 처리 (현재 없음)
        ],
        verbose_feature_names_out=False
    )),
    # 모델
    ("model", KMeans(random_state=42, n_clusters=3, n_init=10)),
])

# 학습
pipe.fit(X)

# 결과 분석
result = X.copy()      # 사본 생성
# result["그룹"] = pipe.labels_     # 안 나옴 (모델에서만 확인 가능)
# result["그룹"] = pipe.named_steps["model"].labels_
result["그룹"] = pipe["model"].labels_    # 사이킷런 버전 올라가면서 named_steps은 생략 가능

print("<군집화 학습 결과>")
print(result, "\n")

# 그룹별 평균과 중심점 역산값 출력
print("<그룹별 특징 평균>")
print(result.groupby("그룹")[feature_cols].mean().round(1))

print("<중심점 역산 결과>")

# centers = 스케일러.inverse_transform(모델.cluster_centers_)
# (1)의 경우
# centers = pipe["scaler"].inverse_transform(
#     pipe["model"].cluster_centers_
# )
# (2)의 경우
centers = pipe["prep"].named_transformers_["num"]["scaler"].inverse_transform(
    pipe["model"].cluster_centers_
)
df_centers = pd.DataFrame(centers, columns=feature_cols)

print(df_centers.round(1), "\n")

# 숨겨두었던 실제 `species`와 모델이 나눈 `그룹`을 `pd.crosstab()`으로 비교 출력하세요.
# 정답은 df에 있고... 결측치까지 같이 있음.
# 그룹 정보까지 추가된 데이터프레임은 result (정답이 없음)
y = df.copy()
y = y.dropna(subset=feature_cols, how="all")
result["species"] = y["species"]
print(result, "\n")

# 어느 품종에 0, 1, 2가 몇 개씩 있는지 확인
print("<품종별로 그룹이 어떻게 카운트 되었는지 확인>")
print(result.groupby(["species", "그룹"]).size().unstack(fill_value=0), "\n")
print()

print(pd.crosstab(result["species"], result["그룹"]))


# 새롭게 관찰된 펭귄 2마리 (품종 미상)
new_penguins = pd.DataFrame({
    "bill_length_mm":    [38.5, 48.0],
    "bill_depth_mm":     [18.5, 15.0],
    "flipper_length_mm": [190.0, 218.0],
    "body_mass_g":       [3600.0, 5200.0],
})

predictions = pipe.predict(new_penguins)
# print(predictions)
# print(type(predictions))

new_result = new_penguins.copy()
new_result["그룹"] = predictions
print("<신규 펭귄 예측 결과>")
print(new_result, "\n")

# 시각화
# - 특징 전체를 산점도로 표시할 수는 없다. (4차원)
# - 대표 특징 2개 `bill_length_mm`(x축) vs `flipper_length_mm`(y축) 출력
chart = sns.scatterplot(
    data=result,
    x="bill_length_mm",
    y="flipper_length_mm",
    hue="그룹",          # 그룹에 따라 다른 색상을 적용
    palette="Set1",
    style="species",    # species 컬럼에 따라 다른 디자인을 적용
    s=75,
    alpha=0.75,         # 75% 정도 표시하고 나머지는 뒤가 비치게 해라
)

sns.scatterplot(
    data=df_centers,
    x="bill_length_mm",
    y="flipper_length_mm",
    color="black",
    marker="X",
    s=200,
    label="군집 중심",
    ax=chart
)

chart.set_title("펭귄 K-means 군집화 결과", fontsize=20)
chart.set_xlabel("부리 길이 (mm)")
chart.set_ylabel("날개 길이 (mm)")

plt.tight_layout()
plt.show()




