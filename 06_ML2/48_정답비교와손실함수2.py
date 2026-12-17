"""
만약 일기예보가 일주일치라면... 어떻게 평가할까요?

MSE를 구한다. (Mean Squared Error, 평균 오차 제곱 = 평균 손실)
"""

import numpy as np
from sklearn.metrics import mean_squared_error

# ---------------------------------------------------------
# 일주일치 데이터
# ---------------------------------------------------------
pred = [0.8, 0.7, 0.2, 0.3, 0.9, 0.6, 0.1]  # 예측 확률
real = [1, 1, 0, 1, 1, 0, 0]                # 실제(1: 비 내림, 0: 비 안 내림)


# ---------------------------------------------------------
# 일주일치 오차, 평균 손실 계산
# ---------------------------------------------------------

# 직접 계산 - 처음부터 끝까지 내가 계산
total_loss = 0
for i in range(7):
    error = pred[i] - real[i]   # 오차 = 예측 - 실제
    loss = error ** 2           # 손실 = 오차²
    total_loss += loss          # 손실 누적시키기
mean_loss = total_loss / 7      # 평균 구하기
print(f"평균 손실 = {mean_loss:.4f}")


# 직접 계산 - NumPy 활용
np_loss = np.mean((np.array(pred) - np.array(real)) ** 2)
print(f"평균 손실 = {np_loss:.4f}")


# 사이킷런 MSE 함수로 계산 가능
loss = mean_squared_error(real, pred)
print(f"평균 손실 = {loss:.4f}")



