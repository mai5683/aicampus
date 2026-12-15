"""
로지스틱 회귀(Logistic Regression)

이름에는 회귀가 들어가지만 실제 하는일은 분류인 모델
(분류하려고 중간에 회귀를 사용한다!)

신경망 구조에서 뉴런(퍼셉트론) 1개의 작동 원리와 같습니다
"""

import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression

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


# X: 하루 공부 시간 (2차원 배열 형태 유지)
# y: 시험 결과 (0: 불합격, 1: 합격)
X = np.array([
    [1.0], [1.5], [2.0], [2.5], [3.0],
    [3.5], [4.0], [4.5], [5.0], [5.5],
    [6.0], [6.5], [7.0], [7.5], [8.0]
])

y = np.array([
    0, 0, 0, 0, 0,
    0, 0, 1, 0, 1,
    1, 1, 1, 1, 1
])

# 로지스틱 회귀 모델을 사용하여 학습을 시켜보자
model = LogisticRegression()
model.fit(X, y) # 테스트 분리 없이 전체 학습

# 모델이 학습해 놓은 결과 (가중치 w와 편향 b)
# - 가중치는 특징의 개수와 동일 (여러개 = 2차원 배열)
# - 편향은 정답의 개수와 동일 (여러개 = 1차원 배열)
# (중요) 선형회귀보다 로지스틱 회귀의 가중치와 편향이 차원이 하나 더 높다
# (이유) 로지스틱 회귀는 정답 1개를 고르는 목적으로 설계되지 않았다
w = model.coef_[0][0]
b = model.intercept_[0]
print(f"학습 가중치 = {w}")
print(f"학습 편향 = {b}")


# 모델을 만드는 궁극적인 목적은 "예측"을 하기 위해서이다
# 신규 학생의 합격(1) / 불합격(0)을 예측해보자

new_X = np.array([
    [2.0],
    [4.8], #애매~한 데이터
    [7.0],
])

# predict_proba() : [불합격확률, 합격확률]을 반환
probs = model.predict_proba(new_X)
# print(probs)

# predict() : 예측 결과를 반환
predictions = model.predict(new_X)
# print(predictions)

# 결과를 DataFrame으로 분석
result = pd.DataFrame(new_X, columns=["학습시간"])
result["판정"] = predictions
result["합격확률"] = probs[:, 1]

print(result)

# 시각화
# - 0시간부터 9시간까지 촘촘하게 데이터(X)를 준비
# - 예측시킨 결과와 함께 그래프를 그린다
# - np.linspace(시작, 종료, 개수)
# - 모델에 넣을 수 있는 N행 1열 특징으로 변환
x_line = np.linspace(0, 9, 200).reshape(-1, 1)
pred_line = model.predict_proba(x_line)

# 예상 확률 분포
chart = sns.lineplot(
    x=x_line.flatten(),
    y=pred_line[:, 1],
    color="black",
    linewidth=2
)

# 합격 판정선
chart.axhline(y=0.5, color="gray", linestyle="--")

sns.scatterplot(
    x=X.flatten(),
    y=y,
    #결과(y)에 따라 다른 그룹으로 분류
    # hue=y, [0, 1]
    # palette={0:"red", 1:"blue"},
    hue=np.where(y == 1, "합격", "불합격"),
    palette={"불합격":"red", "합격":"blue"},
    s=100,
    ax=chart
)
# 산점도 (학습데이터와 예측데이터)
sns.scatterplot(
    x=new_X.flatten(),
    y=probs[:, 1], #합격 확률
    color="purple",
    marker="X",
    s=200,
    label="신규 예측",
    ax=chart
)

chart.set_title("공부시간별 합격/불합격 분석")
chart.set_xlabel("공부시간(H)")
chart.set_ylabel("합격확률")

# loc="upper left" or "upper right" or "lower left" or "lower right"
chart.legend(loc="lower right")

plt.tight_layout()
plt.show()


