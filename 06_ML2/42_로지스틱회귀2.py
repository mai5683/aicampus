"""
로지스틱 회귀(Logistic Regression)

이름에는 회귀가 들어가지만 실제 하는 일은 분류인 모델
(분류하려고 중간에 회귀를 사용한다.)

신경만 구조에서 뉴런(퍼셉트론) 1개의 작동 원리와 같다.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression, LogisticRegression

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.labelweight": "bold",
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

# 로지스틱 회귀 모델을 사용하여 학습을 시켜 보자.
model = LogisticRegression()
model.fit(X, y)    # 테스트 분리 없이 전체 학습

# 모델이 학습해 놓은 결과 (가중치 w와 편향 b)
# - 가중치는 특징의 개수와 동일 (여러 개 = 2차원 배열)
# - 편향은 정답의 개수와 동일 (여러 개 = 1차원 배열)
# (중요) 선형 회귀보다 로지스틱 회귀의 가중치와 편향의 차원이 하나 더 높다.
# (이유) 로지스틱 회귀는 정답 1개를 고르는 목적으로 설계되지 않았다.
w = model.coef_[0][0]
b = model.intercept_[0]
print(f"학습 가중치 = {w}")
print(f"학습 편향 = {b}")



