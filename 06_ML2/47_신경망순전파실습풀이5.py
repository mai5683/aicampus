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
model = MLPClassifier(
    random_state=42,
    learning_rate_init=0.01,
    max_iter=1000,
    activation="logistic",
    hidden_layer_sizes=(3,)
)
# 과정을 보고싶다면 fit() 대신 partial_fit() 사용
# model.fit(X, y)
weight_history = []
bias_history = []
hidden_history = []
loss_history = []
for epoch in range(1000):
    # 부분 학습
    model.partial_fit(X, y, classes=np.unique(y))
    print(f"{epoch+1}회 학습 중")

    # 은닉층 정보
    print("<은닉층 가중치>")
    print(model.coefs_[0])
    print("<은닉층 편향>")
    print(model.intercepts_[0])

    # 은닉층 가중합
    Z = X @ model.coefs_[0] + model.intercepts_[0]
    H = 1 / (1 + np.exp(-Z))
    print("<은닉층 가중합>")
    print(H)

    weight_history.append(model.coefs_[0].copy())
    bias_history.append(model.intercepts_[0].copy())
    hidden_history.append(H.copy())
    loss_history.append(model.loss_)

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

# 예측
new_X = np.array([
    [0.2, 0.7],
    [1.0, 0.6],
    [0.9, 0.4]
])
new_probs = model.predict_proba(new_X)[:, 1]
new_preds = model.predict(new_X)

# 데이터프레임화 시켜서 출력
result = pd.DataFrame(new_X)
result.columns = ["힘", "각도"]
result["성공확률"] = np.round(new_probs * 100, 2)
# result["판정"] = new_preds
result["판정"] = np.where(new_preds == 1, "성공", "실패")

print()
print(result)

import matplotlib.pyplot as plt
import seaborn as sns

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae Taom",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.2,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.figsize": (7, 6),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# 은닉층의 변화를 시각화
# NumPy 배열로 변환
weight_history = np.array(weight_history)
bias_history = np.array(bias_history)
hidden_history = np.array(hidden_history)
loss_history = np.array(loss_history)

# 데이터프레임으로 만들기
epochs = np.arange(1, 1001)

df_weights = pd.DataFrame({
    "힘(A)" : weight_history[:, 0, 0],
    "힘(B)" : weight_history[:, 0, 1],
    "힘(C)" : weight_history[:, 0, 2],
    "각도(A)" : weight_history[:, 1, 0],
    "각도(B)" : weight_history[:, 1, 1],
    "각도(C)" : weight_history[:, 1, 2],
}, index=epochs)
df_bias = pd.DataFrame(
    bias_history,
    columns=["편향(A)", "편향(B)", "편향(C)"],
    index=epochs
)
df_tracker = pd.concat([df_weights, df_bias], axis=1)

print("─"*30)
print("<가중치, 편향 변화>")
print(df_tracker.round(4))

# 차트

# fig, axes = plt.subplots(2, 2, figsize=(10, 8))

# 은닉층 가중치 변화
# chart = sns.lineplot(
#     x = epochs,
#     y = weight_history
# )
#
# plt.tight_layout()
# plt.show()








