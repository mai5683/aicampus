"""
회귀 모델의 성능 평가 지표

회귀 모델은 정답을 맞혔느냐로 성능을 평가하지 않는다.
회귀의 목표는 수치 예측이기 때문에 얼마나 비슷하게 예측했는가로 성능을 측정한다.

주요 평가 지표
- MAE : 예측 오차의 절대값 평균 (0에 가까울수록 좋음)
- MSE : 예측 오차의 제곱의 평균 (큰 오차에 더 강한 패널티 부여. 0에 가까울수록 좋음)
- RMSE : MSE에 루트를 씌운 값 (단위를 MAE와 같게 만듦. 0에 가까울수록 좋음)
- R² : 결정 계수 (모델의 설명력. 1에 가까울수록 좋음. 비율)
"""


import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# X : 기계 가동시간 (시간)
# y : 생산비용 (원)

X = np.array([[1], [2], [3], [4], [5],
              [6], [7], [8], [9], [10]])

y = np.array([25000, 31000, 34000, 41000, 45000,
              49000, 56000, 59000, 66000, 70000])

model = LinearRegression()
model.fit(X, y)

w = model.coef_[0]       # 가중치
b = model.intercept_    # 편향

print(f"가중치 = {w:.2f} , 편향 = {b:.2f} ")

# 예측 수행 후 그에 대한 평가지표를 출력
# new_X = np.array([[2.5], [4.2], [8.7]])
predictions = model.predict(X)

print("<예측에 대한 평가지표>")
mae = mean_absolute_error(y, predictions)
print(f"MAE (평균 절대 오차) = {mae:.2f}원")
mse = mean_squared_error(y, predictions)
print(f"MSE (평균 제곱 오차) = {mse:.2f}")
rmse = np.sqrt(mse)
print(f"RMSE (평균 제곱근 오차) = {rmse:.2f}원")
r2 = r2_score(y, predictions)
print(f"R² (결정계수) = {r2:.4f}")


