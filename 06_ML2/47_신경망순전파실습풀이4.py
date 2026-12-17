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
import pandas as pd
from sklearn.neural_network import MLPClassifier

# 데이터 준비
X = [
    [0.8, 0.6],
    [0.2, 0.2],
    [0.9, 0.1],
]
y = [1, 0, 0]

# 모델 생성 및 학습
# - 콜드 스타트 (Cold Start) - 처음부터 새롭게 시작하는 방식
# - 웜 스타트 (Warm Start) - 이전 실행의 흔적을 살려 더 빠르게 실행하는 방식
# 문제 3-3번을 위해서는 웜 스타트 설정을 하고 진행해야 한다.

model = MLPClassifier(
    random_state=42,
    # learning_rate_init=0.01,   # 학습횟수가 1이라 의미 없음
    warm_start=True,             # 웜 스타트 설정
    max_iter=1,                  # 설정할 수 있는 가장 작은 횟수 (나중에 덮어 씌울 거니까)
    activation="logistic",
    hidden_layer_sizes=(3,)
)
model.fit(X, y)

# 모델의 가중치를 내가 설정한 값으로 덮어 씌우기
model.coefs_ = [
    # 은닉층 가중치
    np.array([
        [1.2, -0.8, 1.0],    # 힘
        [1.0, 1.2, -1.0]     # 각도
    ]),
    # 출력층 가중치
    np.array([
        [2.0],
        [1.2],
        [-1.8]
    ])
]
model.intercepts_ = [
    np.array([
        [-0.8, -0.1, -0.3]
    ]),
    np.array([-0.8])
]

# 결과 분석
print("<학습 결과>")
print("가중치")
# print(model.coefs_)
for weights in model.coefs_:
    print(weights)
print("편향")
# print(model.intercepts_)
for bias in model.intercepts_:
    print(bias)
print(f"반복 횟수 : {model.n_iter_}회")
print()

# 예측
new_X = np.array([
    [0.2, 0.7],
    [1.0, 0.6],
    [0.9, 0.4],
])
new_probs = model.predict_proba(new_X)[:, 1]
new_preds = model.predict(new_X)

# 데이터프레임화 시켜서 출력
result = pd.DataFrame(new_X)
result.columns = ["힘", "각도"]
result["확률"] = np.round(new_probs * 100, 2)
# result["판정"] = new_preds
result["판정"] = np.where(new_preds == 1, "성공", "실패")

print()
print(result)


