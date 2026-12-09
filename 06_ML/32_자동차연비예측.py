"""
# 머신러닝 실습 2 : 자동차 연비 예측하기 (다중 선형 회귀)

파일명 : `32_다중선형회귀실습2.py`

제공되는 파일(`car_mpg.csv`)을 data 폴더에 넣고 이를 불러오세요.
불러온 자동차 398대의 정보를 이용하여 자동차의 연비(mpg)를 예측하는 다중 선형 회귀 모델을 만드세요.
(데이터에는 특징과 정답 모두 결측치가 포함되어 있습니다)

[데이터]
- cylinders    : 기통 수
- displacement : 배기량
- horsepower   : 마력
- weight       : 무게
- acceleration : 가속 성능
- model_year   : 모델 연도
- origin       : 생산지(usa, japan, europe)
- name         : 차량 모델명
- mpg          : 연비(정답)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score


df = pd.read_csv("./data/car_mpg.csv")

# [요구사항]
# 1. 데이터의 크기와 열별 결측치 개수를 출력하세요.
print("<데이터 크기>")
print(f"행 개수 : {df.shape[0]}개")
print(f"열 개수 : {df.shape[1]}개", "\n")

print("<열별 결측치 개수>")
print(df.isna().sum())
print("─" * 40)

# 2. 정답에 결측치가 있는 데이터는 제거하세요.
df = df.dropna(subset=["mpg"])
print(len(df))  # 결측치 제거 후 데이터 개수

# 3. name을 제외하고 특징(X)과 정답(y)을 분리하세요.
X = df.drop(columns=["name", "mpg"])
y = df["mpg"]
print(type(X))  # <class 'pandas.DataFrame'>
print(type(y))  # <class 'pandas.Series'>
print("─" * 40)

# 4. 학습 데이터와 테스트 데이터를 80:20 비율로 분리하세요. (random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)

# 5. 다음 조건에 맞게 전처리를 구성하세요.
#  - 수치형 데이터의 결측치는 중앙값으로 처리합니다.
#  - 범주형 데이터의 결측치는 최빈값으로 처리합니다.
#  - 범주형 데이터는 원-핫 인코딩을 적용합니다.
#  - 학습하지 않은 범주가 입력되어도 예측할 수 있어야 합니다.
# 수치형 특징과 범주형 특징 구분
num_features = [
    "cylinders", "displacement", "horsepower",
    "weight", "acceleration", "model_year"
]
cat_features = ["origin"]

# 수치형 전처리
num_transformer = SimpleImputer(strategy="median")

# 범주형 전처리
cat_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

prep = ColumnTransformer([
    ("num", num_transformer, num_features),
    ("cat", cat_transformer, cat_features)
], verbose_feature_names_out=False)

# 6. 전처리와 다중 선형 회귀 모델을 하나의 파이프라인으로 구성하고 학습시키세요.
model_pipeline = Pipeline([
    ("prep", prep),
    ("model", LinearRegression())
])

model_pipeline.fit(X_train, y_train)

# 7. 학습된 모델의 특징별 기울기와 절편 출력
model = model_pipeline.named_steps["model"]
feature_names = model_pipeline.named_steps["prep"].get_feature_names_out()

w = model.coef_
b = model.intercept_

print("<특징별 기울기 (Weight)>")
for i in range(len(feature_names)):
    print(f"{feature_names[i]:15}: {w[i]:10.4f}")

print()
print("<절편 (Bias)>")
print(f"{"bias":15}: {b:10.4f}")
print("─" * 40)

# 8. 테스트 데이터를 이용하여 MAE, RMSE, R²를 출력하세요.
predictions = model_pipeline.predict(X_test)

MAE = mean_absolute_error(y_test, predictions)
RMSE = root_mean_squared_error(y_test, predictions)
R2 = r2_score(y_test, predictions)
print("<성능 평가>")
print(f"MAE = {MAE:.4f}")
print(f"RMSE = {RMSE:.4f}")
print(f"R² = {R2:.4f}")
print("─" * 40)

# 9. 새로운 자동차 3대의 예상 연비를 출력하세요.
# 예측할 새로운 자동차 데이터
new_cars = pd.DataFrame({
    "cylinders":    [4,      8,      4],
    "displacement": [110.0,  350.0,  140.0],
    "horsepower":   [85.0,   np.nan, 110.0],
    "weight":       [2200,   4200,   2600],
    "acceleration": [16.5,   12.0,   15.0],
    "model_year":   [82,     75,     81],
    "origin":       [np.nan, "usa",  "korea"],
})

new_predictions = model_pipeline.predict(new_cars)

print("<새로운 자동차 예상 연비>")
for i in range(len(new_predictions)):
    print(f"자동차 {i+1} : {new_predictions[i]:.2f} mpg")
print("─" * 40)

# 10. 테스트 데이터의 실제 연비와 예측 연비를 산점도로 시각화하고 기준선(y = x)을 표시하세요.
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

chart = sns.scatterplot(
    x=y_test,
    y=predictions,
    color="skyblue",
    s=50,
    label="테스트 데이터"
)

# 실제 연비의 최솟값, 최댓값
min_mpg = y_test.min()
max_mpg = y_test.max()

# 예측 연비의 최솟값, 최댓값
min_pred = predictions.min()
max_pred = predictions.max()

# 전체 최솟값, 최댓값
min_value = min(min_mpg, min_pred)
max_value = max(max_mpg, max_pred)

# 기준선 그리기
sns.lineplot(
    x=[min_value, max_value],
    y=[min_value, max_value],
    color="darkblue",
    linestyle="--",
    label="기준선 (y = x)",
    ax=chart
)

# 그래프 설정
plt.title("실제 연비와 예측 연비 비교")
plt.xlabel("실제 연비 (mpg)")
plt.ylabel("예측 연비 (mpg)")
plt.legend()

plt.tight_layout()
plt.show()

# 11. 전처리가 완료된 학습 데이터를 DataFrame으로 구성하세요.
#   - 전처리 이후의 특징 이름을 컬럼명으로 사용하세요.
#   - 기존 학습 데이터의 인덱스를 유지하세요.
#   - 정답(mpg)을 컬럼으로 추가하세요.
X_train_prep = model_pipeline.named_steps["prep"].transform(X_train)

df_train = pd.DataFrame(
    X_train_prep,
    columns=feature_names,
    index=X_train.index
)

# 실제 연비 데이터 추가
df_train["mpg"] = y_train

print("<전처리된 학습 데이터>")
print(df_train)
print("─" * 40)

# 12. 전체 특징과 정답에 대한 상관계수 행렬을 구하고 출력하세요.
#   - 피어슨 상관계수를 사용하세요.
#   - 소수점 넷째 자리까지 표시하세요.
corr = df_train.corr(method="pearson")

print("<피어슨 상관계수>")
print(corr.to_string(float_format="{:.4f}".format))
print("─" * 40)


# 13. 각 특징과 연비(mpg)의 상관관계를 분석하세요.
# 연비와의 상관계수만 추출하세요.
mpg_corr = corr["mpg"].drop("mpg")

# 특징별 기울기와 상관계수를 하나의 DataFrame으로 구성하세요.
df_result = pd.DataFrame({
    "특징": feature_names,
    "기울기": w,
    "상관계수": mpg_corr.values
})

# 상관계수의 절댓값을 기준으로 내림차순 정렬하세요.
df_result["상관계수 절댓값"] = df_result["상관계수"].abs()

df_result = df_result.sort_values(
    by="상관계수 절댓값",
    ascending=False
)

print("<특징별 기울기와 상관계수 비교>")
print(df_result.to_string(
    index=False,
    float_format="{:.4f}".format,
    justify="center",
    col_space=12))
print("─" * 40)

# 연비와 가장 강한 상관관계를 갖는 특징을 출력하세요.
print("<상관관계가 가장 강한 특징>")
print(f"특징    : {df_result.iloc[0]['특징']}")
print(f"기울기  : {df_result.iloc[0]['기울기']:.4f}")
print(f"상관계수 : {df_result.iloc[0]['상관계수']:.4f}")
print()

# 연비와 가장 약한 상관관계를 갖는 특징을 출력하세요.
print("<상관관계가 가장 약한 특징>")
print(f"특징    : {df_result.iloc[-1]['특징']}")
print(f"기울기  : {df_result.iloc[-1]['기울기']:.4f}")
print(f"상관계수 : {df_result.iloc[-1]['상관계수']:.4f}")
print("─" * 40)

# 14. 전체 상관계수를 히트맵으로 시각화하세요.
#   - Seaborn을 사용하세요.
#   - 각 칸에 상관계수를 소수점 둘째 자리까지 표시하세요.
#   - 색상 범위는 -1부터 1까지 설정하세요.
#   - 양의 상관관계는 빨간색, 음의 상관관계는 파란색으로 표시하세요.
#   - X축 라벨은 45도 회전시키세요.
#   - 적절한 차트 제목을 설정하세요.
plt.figure(figsize=(12, 10))

sns.heatmap(
    data=corr,
    annot=True, fmt=".2f",
    vmin=-1, vmax=1, center=0,
    cmap="RdBu_r",
    square=True,
    linewidths=0.5,
    linecolor="white"
)

plt.title("특징별 피어슨 상관계수")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


