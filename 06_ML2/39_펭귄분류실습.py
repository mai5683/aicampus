"""
# 머신러닝 실습 2 : 품종을 숨긴 펭귄 군집화 (K-means 비지도 학습)

파일명 : `39_비지도학습실습2.py`

17번에서 지도 학습(KNN)으로 풀었던 Seaborn `penguins` 데이터를
이번에는 **정답(`species`)을 숨기고** 4가지 신체 수치만으로 3개 그룹으로 묶어 보세요.

## [데이터]
- 특징(X) : bill_length_mm(부리 길이), bill_depth_mm(부리 깊이),
            flipper_length_mm(날개 길이), body_mass_g(몸무게)
- 제외    : species(품종 — 학습에 사용 금지, 사후 비교용), island, sex
"""


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.cluster import KMeans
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

# 새롭게 관찰된 펭귄 2마리 (품종 미상)
new_penguins = pd.DataFrame({
    "bill_length_mm":    [38.5, 48.0],
    "bill_depth_mm":     [18.5, 15.0],
    "flipper_length_mm": [190.0, 218.0],
    "body_mass_g":       [3600.0, 5200.0],
})

# 아래에 코드를 작성하세요.

## [요구사항]
# 1. `sns.load_dataset("penguins")`에서 4개 수치 특징의 결측치 행을 제거(`dropna`)하고 `X`를 준비하세요.
df = df.dropna(subset=feature_cols)
X = df[feature_cols]

# 2. `Pipeline`으로 `StandardScaler()`와 `KMeans(n_clusters=3, random_state=42, n_init=10)`를 묶어 학습하세요.
pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("kmeans", KMeans(n_clusters=3, random_state=42, n_init=10))
])
pipe.fit(X)

# 3. 그룹별 4개 특징 평균과 원래 단위로 복원한 군집 중심(`inverse_transform`)을 출력하세요.
result = df.copy()
result["그룹"] = pipe.named_steps["kmeans"].labels_

print("<그룹별 특징 평균>")
print(result.groupby("그룹")[feature_cols].mean(), "\n")

centers = pipe.named_steps["scaler"].inverse_transform(
    pipe.named_steps["kmeans"].cluster_centers_
)
# print(centers, "\n")
print(pd.DataFrame(centers, columns=feature_cols).round(2), "\n")

# 4. 숨겨두었던 실제 `species`와 모델이 나눈 `그룹`을 `pd.crosstab()`으로 비교 출력하세요.
pd.crosstab(df["species"], df["그룹"])

# 5. 아래 `new_penguins` 2마리를 `pipe.predict()`로 예측해 어느 그룹에 배정되는지 출력하세요.
# 6. `bill_length_mm`(x축) vs `flipper_length_mm`(y축) 산점도에 그룹별 색상과 군집 중심(빨간 X)을 그리세요.