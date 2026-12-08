"""
# 머신러닝 실습 : 공장 전력 사용량 예측

파일명 : `28_회귀분석지표실습.py`

공장에서 기계의 가동 시간과 전력 사용량을 수집하였습니다.
수집한 데이터를 이용하여 기계 가동 시간에 따른 전력 사용량을 예측하는 머신러닝 모델을 개발하세요.

### [요구사항]

1. 데이터 분리
   - 학습 데이터 75%, 테스트 데이터 25%
   - random_state는 42로 설정
   - 전체, 학습, 테스트 데이터의 개수 출력

2. 모델 학습
   - LinearRegression 모델 사용
   - 학습 데이터를 이용하여 모델 학습
   - 학습된 기울기와 절편 출력

3. 모델 평가
   - 테스트 데이터의 전력 사용량 예측
   - 가동 시간, 실제값, 예측값, 절대 오차 비교 출력
   - MAE, MSE, RMSE, R² 출력
   - 실수는 소수점 둘째 자리까지 표시

4. 새로운 데이터 예측
   - new_X에 대한 전력 사용량 예측
   - 가동 시간과 예측 전력 사용량 출력

5. 시각화
   - 학습 데이터를 산점도로 표시
   - 테스트 데이터를 다른 색상의 산점도로 표시
   - 학습된 회귀 직선 표시
   - 새로운 데이터의 예측 결과 표시
   - 제목, 축 이름, 범례 설정

### [추가 문제]

1. 학습 데이터와 테스트 데이터의 R²를 비교하세요.
2. 예측 오차가 가장 큰 테스트 데이터를 찾아 가동 시간, 실제값, 예측값, 절대 오차를 출력하세요.
3. 새로운 데이터 중 학습 데이터의 가동 시간 범위를 벗어난 데이터를 찾고, 예측 결과의 신뢰성을 생각해 보세요.
4. 전력 사용량이 150kWh가 되는 가동 시간을 구하세요.
"""

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    root_mean_squared_error,
    r2_score
)

import numpy as np
import pandas as pd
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

# 특징 : 기계 가동 시간 (시간)
X = [
    [1], [2], [3], [4], [5],
    [6], [7], [8], [9], [10],
    [11], [12], [13], [14], [15],
    [16], [17], [18], [19], [20]
]

# 정답 : 전력 사용량 (kWh)
y = [
    15, 21, 28, 34, 38,
    46, 51, 58, 63, 69,
    76, 80, 88, 94, 99,
    107, 112, 119, 125, 131
]

# 아래에 코드를 작성하세요.
# 1. 데이터 분리
#    - 학습 데이터 75%, 테스트 데이터 25%
#    - random_state는 42로 설정
#    - 전체, 학습, 테스트 데이터의 개수 출력
#    - 데이터를 일정한 구간으로 나눠서 처리할 경우(Binning)만 stratify 사용이 불가
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)
print("<데이터 개수>")
print(f"전체 = {len(X)}개 , 학습용 = {len(X_train)}개, 테스트용 = {len(X_test)}개")

# 2. 모델 학습
#    - LinearRegression 모델 사용
#    - 학습 데이터를 이용하여 모델 학습
#    - 학습된 기울기와 절편 출력
model = LinearRegression()
model.fit(X_train, y_train) # 학습용 데이터 사용

w = model.coef_[0] # 가중치
b = model.intercept_ # 편향
print("<학습 회귀선 정보>")
print(f"가중치 = {w:.2f} kWh/시간")
print(f"편향 = {b:.2f} kWh")

# 3. 모델 평가
#    - 테스트 데이터의 전력 사용량 예측
#    - 가동 시간, 실제값, 예측값, 절대 오차 비교 출력 → 반복문
#    - MAE, MSE, RMSE, R² 출력 → y_test, predictions
#    - 실수는 소수점 둘째 자리까지 표시
predictions = model.predict(X_test)

print("<실제와 예측 비교>")
for i in range(len(predictions)):
    hour = X_test[i][0] # 시간 정보
    actual = y_test[i] # 실제 사용량
    prediction = predictions[i] # 예측 사용량
    error = actual - prediction
    print(f"가동시간 ({hour}시간)")
    print(
        f" → 실제사용량 {actual} kWh , "
        f"예측 사용량 {prediction:.2f} kWh"
    )
    print(f"    오차 : {abs(error):.2f}")

# 오차만 일괄적으로 구하고 싶다면... numpy 기능 사용
# abs_errors = np.array(y_test) - predictions # 부호 유지
abs_errors = np.abs(np.array(y_test) - predictions) # 부호 제거
print(abs_errors)

# MAE, MSE, RMSE, R² 구하여 출력
mae = mean_absolute_error(y_test, predictions)
mse = mean_squared_error(y_test, predictions)
rmse = root_mean_squared_error(y_test, predictions)
r2 = r2_score(y_test, predictions)
print("<회귀 평가 지표>")
print(f"MAE : {mae:.2f} kWh")
print(f"MSE : {mse:.2f}")
print(f"RMSE : {rmse:.2f} kWh")
print(f"R² : {r2:.2f}")

# 4. 새로운 데이터 예측
#    - new_X에 대한 전력 사용량 예측
#    - 가동 시간과 예측 전력 사용량 출력
# 새로운 예측 대상 : 기계 가동 시간 (시간)
new_X = [
    [2.5],
    [7.5],
    [12.5],
    [17.5],
    [22.0],
    [25.0],
    [30.0]
]
new_predictions = model.predict(new_X)
print("<신규 예측 결과>")
for i in range(len(new_predictions)):
    print(
        f"가동시간 : {new_X[i][0]}시간 → "
        f"예상 전력 사용량 : {new_predictions[i]:.2f} kWh"
    )

# 5. 시각화
#    - 학습 데이터를 산점도로 표시
#    - 테스트 데이터를 다른 색상의 산점도로 표시
#    - 학습된 회귀 직선 표시
#      (regplot은 seaborn라이브러리가 예측한 정보이지 실제 모델이 아님)
#    - 새로운 데이터의 예측 결과 표시
#    - 제목, 축 이름, 범례 설정
np_X_train = np.array(X_train)
chart = sns.scatterplot(
    # x=np_X_train[:, 0],
    # x=np_X_train.ravel(),
    x=np_X_train.flatten(),
    y=y_train,
    color="black",
    s=50,
    label="학습 데이터 실제값"
)
sns.scatterplot(
    x=np.array(X_test).flatten(),
    y=y_test,
    color="blue",
    s=50,
    label="테스트 데이터 실제값",
    ax=chart
)
# seaborn 차트 축에다가 직접 축 선(axline)을 그려보자!
chart.axline(
    xy1=(0, b),     # x가 0일 때의 y값 = y절편(편향)
    slope=w,        # x가 1증가할 때 y의 증가량(가중치)
    color="red",
    linestyle="-",
    label="학습된 회귀선"
)
# 예측 데이터
sns.scatterplot(
    x=np.array(new_X).flatten(),
    y=new_predictions,
    color="red",
    s=75,
    label="예측 결과",
    ax=chart
)


chart.set_title("회귀 시각화", fontsize=30)
chart.set_xlabel("가동시간(H)", fontsize=20)
chart.set_ylabel("전력사용량(kWh)", fontsize=20)

plt.tight_layout()
plt.show()

### [추가 문제]
# 1. 학습 데이터와 테스트 데이터의 R²를 비교하세요.
# → 예측을 수행해야 R²을 구할 수 있다
train_predictions = model.predict(X_train)
train_r2 = r2_score(y_train, train_predictions)

print("<학습용 R²과 테스트용 R² 비교>")
print(f"학습용 = {train_r2}")
print(f"테스트 = {r2}")

# 2. 예측 오차가 가장 큰 테스트 데이터를 찾아 가동 시간, 실제값, 예측값, 절대 오차를 출력하세요.
# → 앞서 구한 abs_errors를 활용
max_index = int(np.argmax(abs_errors))
max_error = np.max(abs_errors)
print(f"가장 큰 오차의 위치 = {max_index}, {type(max_index)}")
# print(f"가장 큰 오차값 = {max_error}")
print(f"→ 가동 시간 : {X_test[max_index][0]} 시간")
print(f"→ 실제 : {y_test[max_index]} kWh")
print(f"→ 예측 : {predictions[max_index]} kWh")
print(f"→ 절대오차 : {max_error} kWh")
print(f"→ 절대오차 : {abs_errors[max_index]} kWh")

# 3. 새로운 데이터 중 학습 데이터의 가동 시간 범위를 벗어난 데이터를 찾고,
#    예측 결과의 신뢰성을 생각해 보세요.
min_train_hour = np_X_train.min()
max_train_hour = np_X_train.max()
print(f"학습 데이터의 범위 : {min_train_hour} 시간 ~ {max_train_hour} 시간")

# (참고) 학습에 한번도 등장하지 않은 구간(외삽, Extrapolation)은 신뢰성을 의심해야 한다
np_new_X = np.array(new_X).flatten()
# print(np_new_X.shape)

condition = (np_new_X < min_train_hour) | (np_new_X > max_train_hour)
out_of_range = np_new_X[condition]
print(f"범위를 벗어난 데이터 = {out_of_range}")

# 4. 전력 사용량이 150kWh가 되는 가동 시간을 구하세요.
# 미리 계산한 바에 의하면...
# y = wX + b이고
# y = 6.07X + 8.93이다.. (대략)
# 즉, 질문은 150 = wX + b 일 때 X가 얼마에요? 라고 묻는것
# X = (150 - b) / w

target_y = 150
answer = (target_y - b) / w

print(f"150kWh가 되는 가동시간 : {answer:.2f} 시간")

# 모델에 answer를 넣어서 결과를 다시 검토
check_y = model.predict([ [answer] ])
print(f"{answer}로 다시 예측한 결과 : {check_y[0]}")










