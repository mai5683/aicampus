"""
다중선형회귀

여러 개의 특징으로 발현되는 결과를 예측하는 기법

- 단순 선형 회귀 : y = w * x + b
- 다중 선형 회귀 : y = w1 * x1 + w2 * x2 + ... + b
"""

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# 가동시간(시간), 실내온도(도), 설비연식(년), 설비등급(신형/구형)으로 전력 사용량(kWh) 예측
df = pd.DataFrame({
    "가동시간": [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18],
    "실내온도": [20, 22, 21, 25, 24, 28, 27, 30, 29, 32, 31, 34, 33, 35, 36, 38],
    "설비연식": [1, 2, 1, 3, 2, 4, 3, 5, 4, 6, 5, 7, 6, 8, 7, 9],
    "설비등급": [
        "신형", "신형", "신형", "신형", "신형", "신형", "신형", "신형",
        "구형", "구형", "구형", "구형", "구형", "구형", "구형", "구형"
    ],
    "전력사용량": [
        25, 34, 38, 49, 53, 64, 68, 79,
        92, 103, 107, 118, 122, 133, 138, 154
    ]
})

# 특징 및 정답 분리
X = df[ ["가동시간", "실내온도", "설비연식", "설비등급"] ]
y = df["전력사용량"]

X_encoded = pd.get_dummies(X, columns=["설비등급"], dtype=int)
# print(X_encoded.head())

# 학습 및 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X_encoded, y, test_size=0.2, random_state=42
)

# 모델 생성 및 학습
model = LinearRegression()
model.fit(X_train, y_train)

# 특징별 가중치와 편향 확인
# - 가중치는 4개 (특징이 4개니까)
# - 편향은 1개 (결과가 1개니까)
print("<특징별 가중치 및 편향>")
w = model.coef_
b = model.intercept_
# print(f"w = {w}")
print(f"특징 : {X_encoded.columns[0]} , 가중치 : {w[0]:.2f}")
print(f"특징 : {X_encoded.columns[1]} , 가중치 : {w[1]:.2f}")
print(f"특징 : {X_encoded.columns[2]} , 가중치 : {w[2]:.2f}")
print(f"특징 : {X_encoded.columns[3]} , 가중치 : {w[3]:.2f}")
print(f"특징 : {X_encoded.columns[4]} , 가중치 : {w[4]:.2f}")
print(f"편향 = {b:.2f}")

# 테스트 데이터를 이용하여 지표 확인
predictions = model.predict(X_test)

MAE = mean_absolute_error(y_test, predictions)
RMSE = root_mean_squared_error(y_test, predictions)
R2 = r2_score(y_test, predictions)

print("<테스트 데이터 지표>")
print(f"MAE = {MAE:.2f}")
print(f"RMSE = {RMSE:.2f}")
print(f"R² = {R2:.2f}")

# 신규 데이터 예측
new_X = pd.DataFrame({
    "가동시간" : [10, 10],
    "실내온도" : [28, 28],
    "설비연식" : [3, 3],
    "설비등급" : ["신형", "구형"]
})

# 마찬가지로 범주형 데이터에 대해 처리 필요
# 향후 Pipeline과 ColumnTransformer로 해결!
new_X_encoded = pd.get_dummies(new_X, columns=["설비등급"], dtype=int)
new_X_encoded = new_X_encoded.reindex(columns=X_encoded.columns, fill_value=0) # 범주 항목 통일

new_predictions = model.predict(new_X_encoded) # 예측

for i in range(len(new_predictions)):
    print(
        f"설비등급 : {new_X.loc[i, "설비등급"]} \n"
        f"가동시간 : {new_X.loc[i, "가동시간"]} \n"
        f"실내온도 : {new_X.loc[i, "실내온도"]} \n"
        f"설비연식 : {new_X.loc[i, "설비연식"]} \n"
        f" → 예측 : {new_predictions[i]:.2f} kWh"
    )








