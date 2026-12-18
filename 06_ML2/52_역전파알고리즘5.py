"""
모델을 사용하여 학습하면 자동으로 역전파 알고리즘을 이용해 가중치와 편향을 개선한다.
"""

import numpy as np
from sklearn.neural_network import MLPRegressor

stops = np.array([
    [1],
    [2],
    [3]
])
minutes = np.array([5, 8, 11])

# 모델 생성 및 학습 (MLPRegressor)
# (참고) MLP = 다중 퍼셉트론 (Multi-Layer Perceptron)
model = MLPRegressor(
    random_state=42,
    max_iter=1000,
    learning_rate_init=0.05,
    hidden_layer_sizes=(),
    activation="identity"
)
model.fit(stops, minutes)

# 결론적으로 조정된 가중치와 편향
weight = model.coefs_[0].item()    # model.coefs_[0][0][0]
bias = model.intercepts_[0][0]
print(f"학습된 가중치 = {weight}")
print(f"학습된 편향 = {bias}")



