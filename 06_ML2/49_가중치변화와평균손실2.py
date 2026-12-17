"""
48번에서의 평균 손실은 0.1486이었습니다.

더 나은 예보를 하려면 무엇을 얼마나 바꿔야 할까요?

비 올 확률 = 구름의 양 * 가중치 (편향은 없다고 가정)
"""

import numpy as np
from sklearn.metrics import mean_squared_error


def sigmoid(X):
    return 1 / (1 + np.exp(-X))

clouds = np.array([0.8, 0.4, 0.6])  # 구름의 양
rain = np.array([1, 0, 1])          # 실제 비가 왔는지 (1: 비 내림, 0: 비 안 내림)

# for weight in range(0.5, 2.0, 0.1):   안 됨
# for weight in np.arange(0.1, 3.0, 0.1):
weights = np.arange(0.1, 3.0, 0.1)
loss_history = []

for weight in weights:
    z = clouds * weight     # + bias는 없다고 가정
    scores = sigmoid(z)
    mean_loss = mean_squared_error(rain, scores)
    print(f"가중치 = {weight:.1f}, 평균 손실 = {mean_loss:.4f}")
    loss_history.append(mean_loss)


import seaborn as sns
import matplotlib.pyplot as plt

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

chart = sns.lineplot(
    x=weights,
    y=loss_history,
    color="red",
    marker="o"
)

chart.axvline(x=1.6, color="black", linestyle="--")

plt.tight_layout()
plt.show()



