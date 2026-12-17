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

import math

def sigmoid(x):
    return 1 / (1 + math.exp(-x))


# 행렬 없이 수작업으로 계산
power = 0.8
angle = 0.6

# 심사위원의 판정 점수를 집계
# z_a = power * w11 + angle * w12 + b1
# z_b = power * w21 + angle * w22 + b2
# z_c = power * w31 + angle * w32 + b3
z_a = power * 1.2 + angle * 1.0 + -0.8
z_b = power * -0.8 + angle * 1.2 + -0.1
z_c = power * 1.0 + angle * -1.0 + -0.3
print(f"A 심사위원의 Z값 = {z_a:.4f}")
print(f"B 심사위원의 Z값 = {z_b:.4f}")
print(f"C 심사위원의 Z값 = {z_c:.4f}")
print()

score_a = sigmoid(z_a)
score_b = sigmoid(z_b)
score_c = sigmoid(z_c)
print(f"A 심사위원의 Z값 = {score_a:.4f}")
print(f"B 심사위원의 Z값 = {score_b:.4f}")
print(f"C 심사위원의 Z값 = {score_c:.4f}")
print()

# 최종 집계
z = score_a * 2.0 + score_b * 1.2 + score_c * -1.8 + -0.8
print(f"최종 Z값 = {z:.4f}")
score = sigmoid(z)
print(f"최종 점수 = {score:.3f}")

print(f"<결론 : {score*100:.0f}% 확률로 들어갑니다.>")





