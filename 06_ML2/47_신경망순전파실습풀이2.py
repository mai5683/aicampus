"""
# 신경망 실습 : 농구 자유투 성공 여부 예측
파일명 : `47_신경망순전파실습.py`

슛의 세기(power)와 각도(angle)를 이용하여
농구 자유투의 성공 여부를 예측하는 신경망을 구현하세요.

[신경망 구조]
- 입력층 : 2개 (power, angle)
- 은닉층 : 3개 (A, B, C)
- 출력층 : 1개 (성공 점수)
- 활성화 함수 : Sigmoid

[입력 데이터]
- power : 0.8
- angle : 0.6

[은닉층 가중치와 편향]
```
           power    angle    bias
    A       1.2      1.0     -0.8
    B      -0.8      1.2     -0.1
    C       1.0     -1.0     -0.3
```

[출력층 가중치와 편향]
```
             A        B        C      bias
    출력     2.0      1.2     -1.8     -0.8
```

[판정 기준]
- 최종 점수가 `0.5` 이상이면 성공
- 최종 점수가 `0.5` 미만이면 실패

[문제 1. 변수를 이용한 순전파]
1. sigmoid 함수를 구현하세요.
2. 은닉층의 각 뉴런 출력값을 구하세요.
3. 은닉층의 출력값을 이용하여 출력층의 최종 점수를 구하세요.
4. 최종 점수와 성공 여부를 출력하세요.

[문제 2. 행렬을 이용한 순전파]
1. NumPy를 이용하여 입력, 가중치, 편향을 배열로 구성하세요.
2. 행렬 곱을 이용하여 은닉층의 출력값을 구하세요.
3. 행렬 곱을 이용하여 출력층의 최종 점수를 구하세요.
4. 최종 점수와 성공 여부를 출력하세요.

[문제 3. MLP 모델을 이용한 순전파]
1. MLPClassifier를 이용하여 동일한 구조의 신경망을 생성하세요.
2. 은닉층의 활성화 함수를 logistic으로 설정하세요.
3. 모델을 초기화한 뒤 가중치(coefs_)와 편향(intercepts_)을
   주어진 값으로 설정하세요.
4. predict_proba()로 최종 점수를 구하세요.
5. predict()로 성공 여부를 구하세요.

[추가 문제]
다음 3개의 입력 데이터를 각각의 방법으로 예측하고
세 가지 방법의 결과가 일치하는지 확인하세요.
```
    power    angle
     0.8      0.6
     0.2      0.2
     0.9      0.1
```
[정답 확인]
power = `0.8`, angle =`0.6`인 경우

- 은닉층 출력 : `0.681`, `0.495`, `0.475`
- 출력층 출력 : `0.575`
- 판정 : 성공
"""

import numpy as np

def sigmoid(x):
    return 1 / (1 + np.exp(-x))


# 행렬을 만들어 여러 개를 일괄 처리
# 입력
X = np.array([
    [0.8, 0.6],
    [0.2, 0.2],
    [0.9, 0.1],
])
print(X.shape)

# z_a = power * 1.2 + angle * 1.0 + -0.8
# z_b = power * -0.8 + angle * 1.2 + -0.1
# z_c = power * 1.0 + angle * -1.0 + -0.3

# 가중치
W1 = np.array([
    [1.2, -0.8, 1.0],   # [W힘A, W힘B, W힘C],
    [1.0, 1.2, -1.0]    # [W각도A, W각도B, W각도C]
])
print("W", W1.shape)

b1 = np.array([-0.8, -0.1, -0.3])
print("b", b1.shape)

# 은닉층 계산 (심사위원 세 명 한 번에)
hidden_Z = X @ W1 + b1
hidden_score = sigmoid(hidden_Z)
print("<은닉층 Z값>")
print(np.round(hidden_Z, 4))
print("<은닉층 점수>")
print(np.round(hidden_score, 4))
print(hidden_score.shape)

# 출력층
W2 = np.array([
    [2.0],
    [1.2],
    [-1.8]
])
b2 = -0.8   # -----------> 왜 np.array로 안 해도 되지??

Z = hidden_score @ W2 + b2
score = sigmoid(Z)
print("<출력층 Z값>")
print(Z)
print("<출력층 Z값>")
print(score)

# .item() → 데이터가 1개 뿐일 때만 가능
# print(score[0][0])
# print(score[0, 0])
# print(score.item())

# success = "성공" if score >= 0.5 else "실패"
# success = "성공" if score.item() >= 0.5 else "실패"
# print(f"판정 : {success}")

# 데이터가 여러 개라면 np.where 등으로 치환
print(np.where(score >= 0.5, "성공", "실패"))
