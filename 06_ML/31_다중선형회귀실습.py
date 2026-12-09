"""
# 머신러닝 실습 : 중고차 가격 예측하기 (다중 선형 회귀)

파일명 : `31_다중선형회귀실습.py`

중고차의 주행거리, 연식, 사고횟수, 연료종류를 이용하여
중고차 판매 가격을 예측하는 다중 선형 회귀 모델을 만드세요.

### [데이터]
- 주행거리 : 만km
- 연식     : 출고 후 경과 연수(년)
- 사고횟수 : 회
- 연료종류 : 가솔린, 디젤, 하이브리드
- 가격     : 만원

### [요구사항]
1. 특징(X)과 정답(y)을 분리하세요.
2. 학습 데이터와 테스트 데이터를 75:25 비율로 분리하세요. (random_state=42)
3. 데이터의 특징에 따라 적절한 전처리를 구성하세요. 단, 기울기의 해석을 위해 수치형 데이터는 스케일링하지 않습니다.
4. 전처리와 다중 선형 회귀 모델을 하나의 파이프라인으로 구성하고 학습시키세요.
5. 학습된 모델의 각 특징별 기울기와 절편을 출력하세요.
6. 테스트 데이터를 이용하여 다음 성능 평가 지표를 출력하세요.
   - MAE
   - RMSE
   - R²
7. 새로운 중고차 2대의 예상 판매 가격을 출력하세요.

### [추가 문제] 고민해봅시다
1. 주행거리, 연식, 사고횟수의 기울기가 갖는 의미를 설명하세요.
2. 다른 조건이 모두 동일할 때 사고횟수가 1회 증가하면 중고차 가격은 얼마나 변하는지 설명하세요.
3. 새로운 중고차 2대의 예측 가격이 서로 다른 이유를 설명하세요.
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# --------------------------------------------------
# 연습용 데이터 — 제공 코드
# --------------------------------------------------
df = pd.DataFrame({
    "주행거리": [
        2.0, 5.5, 3.0, 8.0, 6.5, 11.0, 10.0, 13.0,
        1.5, 6.0, 5.0, 11.5, 2.5, 7.5, 6.0, 12.5
    ],
    "연식": [
        1, 2, 4, 3, 6, 5, 7, 8,
        2, 1, 5, 6, 1, 4, 6, 8
    ],
    "사고횟수": [
        0, 0, 1, 0, 1, 2, 1, 2,
        0, 0, 1, 1, 0, 1, 0, 3
    ],
    "연료종류": [
        "가솔린", "가솔린", "가솔린",
        "가솔린", "가솔린", "가솔린",
        "디젤", "디젤", "디젤", "디젤", "디젤",
        "하이브리드", "하이브리드", "하이브리드",
        "하이브리드", "하이브리드"
    ],
    "가격": [
        2600, 2240, 2100, 1980, 1680, 1320, 1270, 800,
        2430, 2200, 1780, 1580, 2800, 2020, 2110, 1050
    ]
})

# 아래에 코드를 작성하세요.
# 1. 특징(X)과 정답(y)을 분리하세요.
X = df[ ["주행거리", "연식", "사고횟수", "연료종류"] ]
y = df["가격"]

# 데이터별 컬럼 정의
num_cols = ["주행거리", "연식", "사고횟수"] # 숫자 데이터
cat_cols = ["연료종류"] # 범주형 데이터

# 2. 학습 데이터와 테스트 데이터를 75:25 비율로 분리하세요. (random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# 3. 데이터의 특징에 따라 적절한 전처리를 구성하세요.
#    단, 기울기의 해석을 위해 수치형 데이터는 스케일링하지 않습니다.
# 4. 전처리와 다중 선형 회귀 모델을 하나의 파이프라인으로 구성하고 학습시키세요.
model_pipeline = Pipeline([
    #전처리
    ("prep", ColumnTransformer(
        transformers=[
            # 숫자 컬럼들에 대한 처리
            ("num", Pipeline([
                ("imputer", SimpleImputer(strategy="median")), #결측치는 중앙값으로 채움
            ]), num_cols),
            # 범주형 컬럼에 대한 처리
            ("cat", Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")), #결측치는 최빈값으로 채움
                ("encoder", OneHotEncoder(handle_unknown="ignore")) #원-핫 인코딩 처리
            ]), cat_cols)
        ],
        verbose_feature_names_out=False # 특징명 접두사 제거
    )),
    #모델
    ("model", LinearRegression())
])
model_pipeline.fit(X_train, y_train)

# 5. 학습된 모델의 각 특징별 기울기와 절편을 출력하세요.
feature_names = model_pipeline.named_steps["prep"].get_feature_names_out()
regression_model = model_pipeline.named_steps["model"]
weights = regression_model.coef_
bias = regression_model.intercept_

print("<특징별 가중치와 편향 출력>")
# for i in range(len(feature_names)):
# for i in range(len(weights)):

# feature_names와 weights를 합쳐서 추출할건데 각각 feature_name, weight라는 변수에 저장하세요!
for feature_name, weight in zip(feature_names, weights):
    print(f"- {feature_name} : {weight:.4f}")

print(f"편항(bias) : {bias:.4f}")

# 6. 테스트 데이터를 이용하여 다음 성능 평가 지표를 출력하세요.
#    - MAE, RMSE, R²
predictions = model_pipeline.predict(X_test)

MAE = mean_absolute_error(y_test, predictions)
RMSE = root_mean_squared_error(y_test, predictions)
R2 = r2_score(y_test, predictions)
print("<성능 평가>")
print(f"MAE = {MAE:.4f}")
print(f"RMSE = {RMSE:.4f}")
print(f"R² = {R2:.4f}")

# 7. 새로운 중고차 2대의 예상 판매 가격을 출력하세요.
new_cars = pd.DataFrame({
    "주행거리": [4.5, 4.5],
    "연식": [3, 3],
    "사고횟수": [0, 0],
    "연료종류": ["가솔린", "하이브리드"]
})

new_predictions = model_pipeline.predict(new_cars)

print("<중고차 예상 가격>")
for i in range(len(new_predictions)):
    print(
        f"연료종류 : {new_cars.loc[i, "연료종류"]} \n"
        # f"연료종류 : {new_cars.iloc[i]["연료종류"]} \n"
        f"주행거리 : {new_cars.loc[i, "주행거리"]} km \n"
        f"연식 : {new_cars.loc[i, "연식"]} \n"
        f"사고횟수 : {new_cars.loc[i, "사고횟수"]} 회 \n"
        f"   → 예상 가격 : {new_predictions[i]:.0f} 만원"
    )


# ### [추가 문제] 고민해봅시다
# 1. 주행거리, 연식, 사고횟수의 기울기가 갖는 의미를 설명하세요.
# 2. 다른 조건이 모두 동일할 때 사고횟수가 1회 증가하면 중고차 가격은 얼마나 변하는지 설명하세요.
# 3. 새로운 중고차 2대의 예측 가격이 서로 다른 이유를 설명하세요.






