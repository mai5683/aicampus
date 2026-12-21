"""
# 딥러닝 실습 2-2 : 저장된 전력 사용량 모델 불러와 분석 및 예측 (Keras)

파일명 : `04_2_Keras전력사용량예측.py`

`04_1_Keras전력사용량학습.py`에서 저장한 모델(`models/04_factory_power.keras`)을 불러와 테스트 성능을 평가하고
새 작업 조건의 전력 사용량을 예측하세요.
"""

import logging
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error, root_mean_squared_error
from sklearn.model_selection import train_test_split

# 저장된 모델 경로
base_dir = Path(__file__).resolve().parent
model_path = base_dir / "models" / "04_factory_power.keras"

# 테스트 평가용 공장 운영 데이터 20건: [가동시간(h), 실내온도(°C), 생산량(개), 전력사용량(kWh)]
factory = np.array([
    [ 2, 20, 120,  71], [ 3, 22, 180,  81], [ 4, 21, 220,  90], [ 5, 24, 260, 101],
    [ 6, 23, 310, 111], [ 7, 26, 350, 121], [ 8, 25, 420, 132], [ 8, 28, 390, 134],
    [ 9, 27, 460, 141], [10, 29, 510, 156], [10, 26, 560, 153], [11, 30, 580, 167],
    [12, 28, 620, 170], [12, 32, 650, 181], [13, 31, 700, 186], [14, 33, 740, 200],
    [14, 30, 780, 196], [15, 34, 810, 212], [16, 35, 850, 219], [16, 36, 880, 226],
], dtype=np.float32)


# ### [요구사항]
# 1. `models/04_factory_power.keras` 모델을 불러오고 `model.summary()`로 구조를 확인하세요.
model = tf.keras.models.load_model(model_path)
print("모델 불러오기 완료")
model.summary()
print()

# 2. `factory`를 `04_1`과 같은 조건(`test_size=0.2`, `random_state=42`)으로 분리해 테스트 데이터를 준비하세요.
X = factory[:, :-1]
y = factory[:, -1]
print(f"shape : X = {X.shape}, y = {y.shape}")

_, X_test, _, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)   # --> 테스트데이터만 필요하니 train은 _ 처리해도 됨

# 3. `model.evaluate()`로 테스트 손실(MSE)과 MAE를 출력하고, 테스트 `R²` 점수 및 실제·예측 비교 표(`DataFrame`)를 출력하세요.
y_preds = model.predict(X_test).flatten()
# MAE = mean_absolute_error(y_test, y_preds)
# MSE = mean_squared_error(y_test, y_preds)
# MSE, MAE = model.evaluate(X_test, y_test, verbose=0)
# R2 = r2_score(y_test, y_preds)

# 만약 학습 단계에서 R²까지 metric에 추가해놨다면 세 개를 evaluate()로 한 번에 꺼낼 수 있다.
# - metrics = ["mae", tf.keras.metrics.R2Score(name="r2")]  # 커스텀 옵션(R²)까지 같이 추가
MSE, MAE, R2 = model.evaluate(X_test, y_test, verbose=0)

print("<모델 테스트 지표>")
print(f"MAE = {MAE:.4f}")
print(f"MSE = {MSE:.4f}")
# print(f"RMSE = {RMSE:.4f}")
print(f"R² = {R2:.4f}")

# 4. `new_X` 2건의 예상 전력 사용량을 예측해 출력하세요.
# 예측 대상 2건: [가동시간(h), 실내온도(°C), 생산량(개)]
new_X = np.array([
    [ 6, 25, 300],
    [13, 32, 720],
], dtype=np.float32)

new_preds = model.predict(new_X, verbose=0).flatten()

df_result = pd.DataFrame(new_X)
df_result.columns = ["가동시간", "실내온도", "생산량"]
df_result["예측 전력"] = new_preds

print()
print("<신규 에측 결과>")
# print(df_result)
print(df_result.to_string(index=False), "\n")


# ### [추가 질문]
# 1. `model.evaluate()`에서 `MSE`와 `MAE` 두 값이 모두 나오는 이유는 무엇인가요?
# → MSE는 기본적으로 확인 가능한 지표, 추가 요청한 Metric 정보들이 같이 나옴.
# → 조금 더 노력하면 R²까지도 볼 수 있다. (단, 문자열로는 "mae"와 "accuracy"만 가능)

# 2. 테스트 데이터의 `R²` 점수가 1에 가까울수록 어떤 의미인가요?
# → 실제 데이터를 잘 설명한다는 뜻


