"""
# 신경망 실습 : 버스 정거장당 소요 시간 찾기 (수작업 경사하강법 vs MLP 모델)

정거장 수와 실제 걸린 시간 데이터에 대해
1단계에서는 수작업 경사하강법으로, 2단계에서는 `MLPRegressor` 모델로 학습해 결과를 비교하세요.

### [요구사항]
# 1. [수작업] `weight = 1.0`의 평균 손실, `weight + step`의 평균 손실·기울기를 구하고 1회 갱신 결과를 출력하세요.
# 2. [수작업] 위 과정을 10회 반복하며 매 단계의 손실·기울기·갱신된 `weight`를 출력하세요.
# 3. [MLP 모델] `X`, `y`로 `MLPRegressor`를 학습하고, 반복 횟수·최종 가중치·편향을 출력하세요.
# 4. [예측·시각화] 학습된 MLP 모델로 `new_X`의 예상 소요 시간을 예측하고, `loss_curve_`를 Seaborn으로 시각화하세요.


### [추가 실험 및 질문]
1. 수작업에서 `weight = 5.0`, `learning_rate = 0.01`, `0.3`으로 바꿔 실행하고 결과를 비교해 보세요.
2. 반복할수록 수작업 `weight`의 이동 폭이 점점 작아지는 이유는 무엇인가요?
3. 수작업과 `MLPRegressor`가 찾아낸 가중치를 비교해 보세요.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import mean_squared_error
from sklearn.neural_network import MLPRegressor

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

# 2단계: MLPRegressor 학습·예측용 입력(X)과 정답(y)
X = np.array([[1], [2], [3]])   # 입력: 정거장 수 (2차원)
y = np.array([3, 6, 9])         # 정답: 실제 걸린 시간 (분)
# new_X = np.array([[5], [10]])   # 예측 대상: 5정거장, 10정거장

# 모델 생성
model = MLPRegressor(
    random_state=42,
    max_iter=1000,
    learning_rate_init=0.05,
    hidden_layer_sizes=(),
    activation="identity",  # 활성화 함수가 없다. (안 적으면 "relu")
)
model.fit(X, y)
# ---> 학습, 테스트 분리 필요하지만 데이터가 적어서 안 한 것임. (회귀니까 stratify는 불필요)

# 가중치와 편향 등 모델의 정보 조사
print("<모델의 학습 결과>")
print(f"학습 반복 횟수 : {model.n_iter_}회")

loss_list = model.loss_curve_
print(f"손실변화 : {loss_list[0]:.4f} → {loss_list[-1]:.4f}")

# weights = model.coefs_[0][0][0]
# weight = model.coefs_[0][0, 0]
weight = model.coefs_[0].item()
print(f"가중치 : {weight:.4f}")

bias = model.intercepts_[0][0]
print(f"편향 : {bias:.4f}")

# 예측
new_X = np.array([[5], [10]])   # 예측 대상: 5정거장, 10정거장
new_preds = model.predict(new_X)
for i in range(len(new_preds)):
    stops = new_X[i, 0]
    minutes = new_preds[i]
    print(f"{stops}정거장을 이동하는 데 {minutes:.2f}분이 걸릴 것으로 예상됩니다.")


# 시각화 (loss_curve_)
chart = sns.lineplot(
    x=range(1, len(loss_list) + 1),
    y=loss_list,
    color="red",
    linewidth=2,
)

chart.set_title("MLPRegressor 손실 변화")
chart.set_xlabel("반복 횟수")
chart.set_ylabel("손실(loss)")
plt.tight_layout()
plt.show()


