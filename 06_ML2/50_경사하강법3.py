"""
안개 낀 산처럼 전체가 보이지 않는 상황일 때
가중치를 어느 쪽으로 이동시켜서 손실(loss)의 바닥을 찾을지 처리

이렇게 최소 손실을 찾아가는 방법들을 `경사하강법`이라고 한다.

<진행과정>
1. 기울기 확인 (발 밑이 어느 쪽으로 기울었는지 확인)
2. 가중치 수정 (내리막 쪽으로 조금 움직인다.)

1, 2번을 손실의 바닥에 닿을 떄까지 반복한다.
"""

import numpy as np
from sklearn.metrics import mean_squared_error


# 시그모이드 함수
def sigmoid(x):
    return 1 / (1 + np.exp(-x))

# 경사하강 10번 반복

# 초기 데이터 준비
clouds = np.array([0.8, 0.4, 0.6])  # 구름의 양
rain = np.array([1, 0, 1])          # 실제 비가 왔는지 (1: 비 내림, 0: 비 안 내림)

weight = 1.0            # 최초의 weight(무작위 설정)
learning_rate = 0.1     # 학습률 (10%씩 학습)
step = 0.01             # 앞으로 이동할 떄 살펴볼 거리 (1%씩 이동)


# ------------------------------------------------------------
# 3000회 계산
# ------------------------------------------------------------
for count in range(1, 3001):
    # - 현재의 loss 계산
    z_now = clouds * weight  # bias 생략
    scores_now = sigmoid(z_now)  # 활성화
    loss_now = mean_squared_error(rain, scores_now)  # 평균 손실(제곱 오차)

    # - 다음 스텝에서의 loss 계산
    z_next = clouds * (weight + step)
    scores_next = sigmoid(z_next)
    loss_next = mean_squared_error(rain, scores_next)

    # -loss의 차이를 계산 (가중치는 step 만큼 변했음.)
    loss_change = loss_next - loss_now  # 손실 변화 = 다음 단계 손실 - 현재 단계 손실
    gradient = loss_change / step  # 기울기 = 손실 변화량 / 가중치 변화량
    # 만약 가중치가 너무 작다면 더 진행하지 말고 탈출시키자. (절대적인 기준은 없음.)
    if abs(gradient) < 0.000001:
        break

    # - 가중치 변경
    weight -= learning_rate * gradient
    print(f"기울기 = {gradient:.6f}, 변경된 가중치 = {weight:.6f}")

print("학습 완료!")




