"""
어느 정도의 힘과 스피드를 사용해야 고리가 기둥에 걸릴까?

이전(45번)에서는 입력도 한 종류였고, 가중치도 하나였다.

이번에는 입력 특징이 2개이다.
따라서 가중치가 2개씩이다.

<진행과정>
1. 심사위원들이 각자의 기준에 따라 점수를 매긴다.
2. 1번에서 매긴 점수를 0~1 까지로 바꾼다. (시그모이드 변환)
3. 심사위원들의 점수를 모은다.
4. 0.5 이상이면 성공으로 판정한다.

<용어>
순전파 : 입력 → (은닉) → 출력까지 쭉 계산하는 것 (지금 배움)
역전파 : 출력을 토대로 이전 층의 가중치를 조정하는 것 (지금 배우지 않음)
"""


# 모델 없이 직접 구현

import numpy as np

def sigmoid(X):
    return 1 / (1 + np.exp(-X))

# 초기 던지는 힘과 스피드 준비
power = 0.7     # 70%로 가정
speed = 0.4     # 40%로 가정

# 심사위원이 여러 명이라고 계산을 여러 번 하는 게 맞는 건가?
# 한 번에 하려면, 행렬연산이 필요
# numpy 사용, @ 연산기호 사용
X = np.array([[power, speed]])
W = np.array([
    [0.8, -0.4, 0.6],   # 힘에 대한 가중치들(A, B, C),
    [-0.5, 0.9, 0.5]    # 스피드에 대한 가중치들(A, B, C)
])
b = np.array([0.1, 0.0, -0.2])    # 기본 편향(A, B, C)

# print(X @ W + b)
Z = X @ W + b

# score = sigmoid(Z)
# score = 1 / (1 + np.exp(-Z))    # 함수 없으니 직접 계산
score = sigmoid(Z)

print(f"각 심사위원의 점수 = {score}")
print(score.shape)

# 최종 출력을 만들기 위하여 심사위원별 가중치 행렬 생성
# W2는 최종 출력인 (1,1)에 맞추기 위해 (3,1) 형태로 생성
# b2는 최종 출력에 더해져야 하기 때문에 (1,) 형태로 생성
W2 = np.array([[2.2], [-1.8], [1.0]])
# print(W2.shape)
b2 = np.array([-0.8])
# print(b2.shape)

# 최종 점수
Z2 = score @ W2 + b2
# print(Z2)
# print(Z2.shape)
# final_score = 1 / (1 + np.exp(-Z2))     # 시그모이드 변환
final_score = sigmoid(Z2)
print(f"최종 점수 = {final_score[0][0]}")
print(f"최종 점수 = {final_score[0, 0]}")
print(f"최종 점수 = {final_score.item()}")  # (1, 1) 한 방에 추출

if final_score.item() >= 0.5:
    print("될 것 같다")
else:
    print("안 될 것 같다")

