"""
# 머신러닝 실습 : 제품 포장 완료 시간 예측

파일명 : `29_포장시간예측실습.py`

한 물류센터에서는 포장할 제품의 개수를 입력하면 전체 포장에 필요한 시간을 예측하는 시스템을 개발하려고 합니다.

과거 작업 기록을 조사하던 중 제품 230개를 포장한 날에는 기계 고장으로 인한 대기 시간까지 작업 시간에 포함되었다는 사실을 발견하였습니다.

담당자들은 다음 두 가지 의견을 제시하였습니다.

- 담당자 A : 실제로 발생한 기록이므로 학습에 포함해야 한다.
- 담당자 B : 정상적인 작업 기록이 아니므로 학습에서 제외해야 한다.

두 가지 방법으로 모델을 학습하고 평가하여 어떤 모델을 사용하는 것이 적절한지 판단하세요.


### [요구사항]

1. 데이터 분리
   - 학습 데이터 75%, 테스트 데이터 25%
   - random_state는 42로 설정
   - 전체, 학습, 테스트 데이터 개수 출력
   - 두 모델은 동일한 테스트 데이터 사용
2. 모델 A 학습
   - LinearRegression 사용
   - 학습 데이터 전체를 이용하여 학습
   - 가중치와 편향 출력
3. 모델 B 학습
   - LinearRegression 사용
   - 학습 데이터 중 제품 개수가 230개인 기록을 제외
   - 남은 데이터를 이용하여 학습
   - 학습에 사용한 데이터 개수 출력
   - 가중치와 편향 출력
4. 모델 평가
   - 동일한 테스트 데이터에 대해 두 모델의 예측 수행
   - 다음 항목을 비교하여 출력
```
     제품 개수
     실제 소요 시간
     모델 A의 예측값과 절대 오차
     모델 B의 예측값과 절대 오차
```
   - 두 모델의 MAE, MSE, RMSE, R² 비교 출력
   - 실수는 소수점 둘째 자리까지 표시
5. 오차 분석
   - 모델별 절대 오차가 가장 큰 데이터 출력
   - 모델 A가 더 정확하게 예측한 데이터 개수 출력
   - 모델 B가 더 정확하게 예측한 데이터 개수 출력
   - 두 모델의 절대 오차가 동일한 데이터 개수 출력
6. 새로운 데이터 예측
   - new_X에 대한 두 모델의 예측 결과 출력
   - 두 모델의 예측값 차이를 출력
   - 제품 개수가 증가함에 따라 예측값의 차이가
     어떻게 달라지는지 확인
7. 시각화
   - 학습 데이터를 검은색 산점도로 표시
   - 테스트 데이터를 초록색 산점도로 표시
   - 비정상 기록을 빨간색 산점도로 강조
   - 모델 A의 회귀 직선을 주황색으로 표시
   - 모델 B의 회귀 직선을 파란색으로 표시
   - 제목, 축 이름, 범례 설정
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, root_mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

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

# 특징 : 포장할 제품 개수(개)
X = np.array([
    [10], [20], [30], [40], [50], [60],
    [70], [80], [90], [100], [110], [120],
    [130], [140], [150], [160], [170], [180],
    [190], [200], [210], [220], [230], [240]
])

# 정답 : 전체 포장 소요 시간(분)
y = np.array([
     13,  17,  23,  26,  30,  37,
     40,  44,  50,  53,  58,  62,
     67,  71,  75,  80,  85,  89,
    106,  98, 102, 108, 185, 117
])

# 새로운 예측 대상 : 포장할 제품 개수(개)
new_X = np.array([
    [25],
    [75],
    [125],
    [175],
    [225],
    [250],
    [300]
])


# 1. 데이터 분리
#    - 학습 데이터 75%, 테스트 데이터 25%
#    - random_state는 42로 설정
#    - 전체, 학습, 테스트 데이터 개수 출력
#    - 두 모델은 동일한 테스트 데이터 사용
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)
print(f"전체 {len(X)}개 중")
print(f"   -> 학습데이터 {len(X_train)}개")
print(f"   -> 테스트데이터 {len(X_test)}개")

# (참고)
# 테스트 데이터에 있는 이상치는 제거할 필요가 없다 (회귀선에 영향을 미치지 않음)
# 학습과 테스트에서 결함에 의한 이상 데이터를 제거하는 경우는 있다(실무에서 필요하다면)

# 2. 모델 A 학습
#    - LinearRegression 사용
#    - 학습 데이터 전체를 이용하여 학습
#    - 가중치와 편향 출력
model_A = LinearRegression()
model_A.fit(X_train, y_train) # 데이터를 있는 그대로 학습

w_A = model_A.coef_[0]
b_A = model_A.intercept_
print("<모델 A 학습 정보>")
print(f"가중치 = {w_A:.4f}")
print(f"편향 = {b_A:.4f}")

# 3. 모델 B 학습
#    - LinearRegression 사용
#    - 학습 데이터 중 제품 개수가 230개인 기록을 제외
#    - 남은 데이터를 이용하여 학습
#    - 학습에 사용한 데이터 개수 출력
#    - 가중치와 편향 출력
condition = X_train[:, 0] != 230
X_train_B = X_train[condition] # B 담당자가 말한 이상치를 제거한 특징
y_train_B = y_train[condition] # B 담당자가 말한 이상치의 결과를 제거

model_B = LinearRegression()
model_B.fit(X_train_B, y_train_B) # 이상치 제거 데이터로 학습

w_B = model_B.coef_[0]
b_B = model_B.intercept_
print("<모델 B 학습 정보>")
print(f"가중치 = {w_B:.4f}")
print(f"편향 = {b_B:.4f}")

# 4. 모델 평가
#    - 동일한 테스트 데이터에 대해 두 모델의 예측 수행
#    - 다음 항목을 비교하여 출력
#       - 제품 개수
#       - 실제 소요 시간
#       - 모델 A의 예측값과 절대 오차
#       - 모델 B의 예측값과 절대 오차
#    - 두 모델의 MAE, MSE, RMSE, R² 비교 출력
#    - 실수는 소수점 둘째 자리까지 표시
predictions_A = model_A.predict(X_test)
predictions_B = model_B.predict(X_test)

# 모델별 절대 오차 구하기
error_A = np.abs(y_test - predictions_A)
error_B = np.abs(y_test - predictions_B)

for i in range(len(X_test)):
    count = X_test[i, 0] # 입력 특징 (제품 수)
    actual = y_test[i]   # 정답 (소요 시간)
    print(f"제품 : {count}개일 때...")
    print(f"  → 실제 소요시간 : {actual}분")
    print(f"  → 모델 A 예측 : {predictions_A[i]:.2f} 분 ( 오차 : {error_A[i]:.2f} )")
    print(f"  → 모델 B 예측 : {predictions_B[i]:.2f} 분 ( 오차 : {error_B[i]:.2f} )")

print("─"*30)
# 모델 A 평가지표
mae_A = mean_absolute_error(y_test, predictions_A)
mse_A = mean_squared_error(y_test, predictions_A)
rmse_A = root_mean_squared_error(y_test, predictions_A)
r2_A = r2_score(y_test, predictions_A)
print(f"A의 MAE = {mae_A:.2f}")
print(f"A의 MSE = {mse_A:.2f}")
print(f"A의 RMSE = {rmse_A:.2f}")
print(f"A의 R² = {r2_A:.2f}")
print("─"*30)
# 모델 B 평가지표
mae_B = mean_absolute_error(y_test, predictions_B)
mse_B = mean_squared_error(y_test, predictions_B)
rmse_B = root_mean_squared_error(y_test, predictions_B)
r2_B = r2_score(y_test, predictions_B)
print(f"B의 MAE = {mae_B:.2f}")
print(f"B의 MSE = {mse_B:.2f}")
print(f"B의 RMSE = {rmse_B:.2f}")
print(f"B의 R² = {r2_B:.2f}")
print("─"*30)

# 데이터프레임화 시키기
df_metrics = pd.DataFrame({
    "모델" : ["A모델", "B모델"],
    "MAE" : [mae_A, mae_B],
    "MSE" : [mse_A, mse_B],
    "RMSE" : [rmse_A, rmse_B],
    "R²" : [r2_A, r2_B]
})
print(df_metrics, "\n")

# 5. 오차 분석
#    - 모델별 절대 오차가 가장 큰 데이터 출력
#    - 모델 A가 더 정확하게 예측한 데이터 개수 출력
#    - 모델 B가 더 정확하게 예측한 데이터 개수 출력
#    - 두 모델의 절대 오차가 동일한 데이터 개수 출력
# argmax()를 써서 가장 큰값의 위치를 얻어낸 뒤 다 출력
# 자료형이 np.int가 나오므로 numpy에서는 인덱스 사용이 가능
max_index_A = np.argmax(error_A)
max_index_B = np.argmax(error_B)
print("─"*30)
print("<A의 가장 오차가 큰 사례>")
print(f"제품 수 : {X_test[max_index_A, 0]} 개")
print(f"실제 소요 시간 : {y_test[max_index_A]} 분")
print(f"예측 소요 시간 : {predictions_A[max_index_A]:.2f} 분")
print(f"절대 오차 : {error_A[max_index_A]:.2f} 분")
print("─"*30)
print("<B의 가장 오차가 큰 사례>")
print(f"제품 수 : {X_test[max_index_B, 0]} 개")
print(f"실제 소요 시간 : {y_test[max_index_B]} 분")
print(f"예측 소요 시간 : {predictions_B[max_index_B]:.2f} 분")
print(f"절대 오차 : {error_B[max_index_B]:.2f} 분")
print("─"*30)

# 6. 새로운 데이터 예측
#    - new_X에 대한 두 모델의 예측 결과 출력
#    - 두 모델의 예측값 차이를 출력
#    - 제품 개수가 증가함에 따라 예측값의 차이가 어떻게 달라지는지 확인
new_predictions_A = model_A.predict(new_X)
new_predictions_B = model_B.predict(new_X)

for i in range(len(new_X)):
    count = new_X[i, 0]
    diff = abs(new_predictions_A[i] - new_predictions_B[i])

    print(f"제품수 {count}개 일 때")
    print(f"   모델 A의 예측 : {new_predictions_A[i]:.2f} 분")
    print(f"   모델 B의 예측 : {new_predictions_B[i]:.2f} 분")
    print(f"   차이 : {diff:.2f} 분")

# 7. 시각화
#    - 학습 데이터를 검은색 산점도로 표시
#    - 테스트 데이터를 초록색 산점도로 표시
#    - 비정상 기록을 빨간색 산점도로 강조
#    - 모델 A의 회귀 직선을 주황색으로 표시
#    - 모델 B의 회귀 직선을 파란색으로 표시
#    - 제목, 축 이름, 범례 설정
chart = sns.scatterplot(
    x=X_train.flatten(),
    y=y_train,
    color="black",
    s=50,
    label="학습 데이터",
)
sns.scatterplot(
    x=X_test.flatten(),
    y=y_test,
    color="green",
    s=75,
    label="테스트 데이터",
    ax=chart
)

condition = X_train[:, 0] == 230
sns.scatterplot(
    x=X_train[condition].flatten(),
    y=y_train[condition],
    color="red",
    s=100,
    marker="X",
    label="비정상 기록",
    ax=chart
)

# 회귀선
chart.axline(
    xy1=(0, b_A), # 편향
    slope=w_A,    # 가중치
    color="orange",
    linewidth=2,
    label="모델A 회귀선"
)
chart.axline(
    xy1=(0, b_B), # 편향
    slope=w_B,    # 가중치
    color="blue",
    linewidth=2,
    label="모델B 회귀선"
)

chart.set_title("제품 수에 따른 포장 시간 예측", fontsize=30)
chart.set_xlabel("제품 개수(개)", fontsize=15)
chart.set_ylabel("포장 소요 시간(분)", fontsize=15)
chart.legend()

plt.tight_layout()
plt.show()


