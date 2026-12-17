"""
48번에서의 평균 손실은 0.1486이었습니다.

더 나은 예보를 하려면 무엇을 얼마나 바꿔야 할까요?

비 올 확률 = 구름의 양 * 가중치 (편향은 없다고 가정)
"""

import numpy as np
from sklearn.metrics import mean_squared_error


def sigmoid(X):
    return 1 / (1 + np.exp(-X))

clouds = np.array([0.8, 0.4, 0.6])  # 구름의 양
rain = np.array([1, 0, 1])          # 실제 비가 왔는지 (1: 비 내림, 0: 비 안 내림)

# 심사위원은 한 명이라고 가정하고 무작위 가중치 하나를 설정
weight = 1.1    # <------ 이 가중치에 따라 오차가 어떻게 변하는지 알고 싶다!

z = clouds * weight     # + bias는 없다고 가정
scores = sigmoid(z)

errors = scores - rain
losses = errors ** 2
mean_loss = np.mean(losses)
print(f"평균 손실 = {mean_loss:.4f}")

mean_loss = mean_squared_error(scores, rain)
print(f"평균 손실 = {mean_loss:.4f}")


