"""
입력이 여러 개일 때의 역전파 알고리즘 처리
"""

import numpy as np

# 버스를 세 번 타서 이동한 기록을 토대로 학습을 통해 가중치와 편향을 개선
# stops = np.array([[1], [2], [3]])
stops = np.array([1, 2, 3])
minutes = np.array([5, 8, 11])

weight = 1.0
bias = 0.0

# 횟수 반복
for count in range(1, 11):
    print(f"{count}회차 : ", end="")

    # [1] 순전파
    predictions = stops * weight + bias
    # print(predictions)

    # [2] 손실 계산 (MSE)
    errors = predictions - minutes
    # print(errors)

    # [3] 역전파
    gradient = 2 * errors  # 기울기 = 오차의 2배
    # print(gradient)
    gradient_weight = np.mean(gradient * stops)  # 가중치 갱신할 기울기
    gradient_bias = np.mean(gradient * 1)  # 편향 갱신할 기울기 (곱해지는 수가 없다. 편향은 1개이기 때문에.)
    # print(gradient_weight)
    # print(gradient_bias)

    # [4] 경사하강
    learning_rate = 0.05
    weight -= learning_rate * gradient_weight  # 가중치 변화
    bias -= learning_rate * gradient_bias  # 편향 변화
    print(f"개선된 가중치 = {weight:.4f}, 편향 = {bias:.4f}")




