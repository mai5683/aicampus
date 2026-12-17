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

sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Malgun Gothic",
    rc={"axes.unicode_minus": False},
)

# 1단계: 수작업 경사하강법용 데이터 및 설정
stops = np.array([1, 2, 3])     # 정거장 수
minutes = np.array([3, 6, 9])   # 실제 걸린 시간 (분)

weight = 1.0           # 수작업 시작 가중치
learning_rate = 0.05   # 수작업 학습률
step = 0.01            # 수작업 기울기 계산용 이동 폭

# ---------------------------------------------------
# 10회
# ---------------------------------------------------

for count in range(1, 11):
    # 현재의 오차 구하기
    pred_now = stops * weight
    loss_now = mean_squared_error(minutes, pred_now)

    # 다음 단계에서의 오차 구하기
    pred_next = stops * (weight + step)
    loss_next = mean_squared_error(minutes, pred_next)

    # 차이를 이용한 경사(gradient) 계산
    gradient = (loss_next - loss_now) / step
    weight -= learning_rate * gradient
    print(f"{count}회차", "─"*30)
    print(f"현재 손실 = {loss_now:.4f}")
    print(f"기울기 = {gradient:.4f}")
    print(f"변경된 가중치 = {weight:.4f}")


