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

for i in range(len(feature_names)):
    print(f"{feature_names[i]:15}: {w[i]:10.4f}")

print(f"{"bias":14} : {b:10.4f}")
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
    print(f"{feature_names[i+1]}: {new_predictions[i]:.2f}")

# 10. 테스트 데이터의 실제 연비와 예측 연비를 산점도로 시각화하고 기준선(y = x)을 표시하세요.
# 11. 전처리가 완료된 학습 데이터를 DataFrame으로 구성하세요.
#   - 전처리 이후의 특징 이름을 컬럼명으로 사용하세요.
#   - 기존 학습 데이터의 인덱스를 유지하세요.
#   - 정답(mpg)을 컬럼으로 추가하세요.
# 12. 전체 특징과 정답에 대한 상관계수 행렬을 구하고 출력하세요.
#   - 피어슨 상관계수를 사용하세요.
#   - 소수점 넷째 자리까지 표시하세요.
# 13. 각 특징과 연비(mpg)의 상관관계를 분석하세요.
#   - 연비와의 상관계수만 추출하세요.
#   - 특징별 기울기와 상관계수를 하나의 DataFrame으로 구성하세요.
#   - 상관계수의 절댓값을 기준으로 내림차순 정렬하세요.
#   - 연비와 가장 강한 상관관계를 갖는 특징을 출력하세요.
#   - 연비와 가장 약한 상관관계를 갖는 특징을 출력하세요.
# 14. 전체 상관계수를 히트맵으로 시각화하세요.
#   - Seaborn을 사용하세요.
#   - 각 칸에 상관계수를 소수점 둘째 자리까지 표시하세요.
#   - 색상 범위는 -1부터 1까지 설정하세요.
#   - 양의 상관관계는 빨간색, 음의 상관관계는 파란색으로 표시하세요.
#   - X축 라벨은 45도 회전시키세요.
#   - 적절한 차트 제목을 설정하세요.
#
# [추가로 생각해볼 내용]
# 1. 특징과 정답의 결측치를 서로 다른 방식으로 처리한 이유를 설명하세요.
# 2. name을 학습 대상에서 제외한 이유를 설명하세요.
# 3. 수치형 데이터에 표준화를 적용한 모델을 추가로 학습시키세요.
# 4. 표준화 적용 전후 모델의 R²와 특징별 기울기 절댓값의 크기 순위를 비교하세요.
# 5. 표준화 적용 여부에 따라 기울기의 크기가 달라지는 이유를 설명하세요.
# 6. 상관관계 분석에 전체 데이터가 아닌 학습 데이터만 사용한 이유를 설명하세요.
# 7. 연비와 가장 강한 양의 상관관계를 갖는 특징과 가장 강한 음의 상관관계를 갖는 특징은 무엇인가요? 각각 자동차의 특성과 연관 지어 설명하세요.
# 8. 연비와의 상관관계뿐만 아니라 특징들 사이의 상관관계도 분석하세요. 절댓값이 0.8 이상인 특징의 조합을 찾아 어떤 관계가 있는지 설명하세요.
# 9. 원-핫 인코딩된 생산지(origin)의 상관계수가 양수 또는 음수라는 것은 무엇을 의미하는지 설명하세요.
# 10. 회귀계수의 절댓값이 가장 큰 특징과 상관계수의 절댓값이 가장 큰 특징은 동일한가요? 서로 다른 결과가 나올 수 있는 이유를 설명하세요.
# 11. 표준화 전후의 상관계수는 달라지는지 확인하고, 그 이유를 설명하세요.
# 12. 연비와의 상관계수가 0에 가까운 특징은 연비 예측에 불필요한 특징이라고 판단할 수 있을까요?
