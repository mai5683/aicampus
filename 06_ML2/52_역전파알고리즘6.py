"""
실제와 같은 많은 양의 데이터가 담긴 scv를 읽어 와서 처리

- DataFrame으로 읽어 와서 처리
- 학습/테스트 분리
- 기존과 같은 파이프라인 설계
"""

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

from pathlib import Path
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# CSV 불러오기
csv_path = Path(__file__).resolve().parent / "data" / "bus_duration.csv"
df = pd.read_csv(csv_path, encoding="utf-8-sig")

# 특징과 정답 분리
X = df[["정류장수", "신호등수", "승차인원"]]
y = df["소요시간"]
print(f"전체 데이터 개수 = {len(X)}")

# 학습과 테스트 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42,
    # stratify=y → 회귀이므로 사용하지 않음
)

# 모델 생성 → 파이프라인 구축
# 은닉층(hidden_layer) 설계 팁
# 1. 첫 번째 은닉층은 데이터 개수보다 적은 게 좋다.
# 2. 2의 제곱수가 좋다. (컴퓨터 구조 때문, 안 되는 경우도 존재)
# 3. 다음 은닉층은 이전 은닉층보다 크기가 작아야 한다.
# 4. 가급적 은닉층은 다섯 개를 넘기지 말아야 한다. (이후는 성능 향상이 미미함.)
# 5. 층 설계 시 반드시 활성화 함수를 어떤 걸 사용할 지 정해야 한다.

pipe = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("model", MLPRegressor(
        random_state=42,
        max_iter=1000,
        learning_rate_init=0.05,    # 초기 시작 학습률
        # learning_rate="constant",
        # 학습 도중 학습률을 어떻게 변화시킬지에 대한 전략
        # solver="sgd" 일 떄만 지정 가능하며 "invscaling" (서서히 감소), "adaptive" (1/5 감소)
        activation="identity",
        hidden_layer_sizes=(3,)
    ))
])
pipe.fit(X_train, y_train)    # 학습 데이터로 학습

# 모델 성능 평가
# - 분류 : 정확도, 정밀도, 재현율, F1스코어
# - 회귀 : MAE, MSE, RMSE, R²
preds = pipe.predict(X_test)
print(f"학습 횟수 = {pipe["model"].n_iter_}번")
print(f"MAE = {mean_absolute_error(y_test, preds)}")
print(f"RMSE = {root_mean_squared_error(y_test, preds)}")
print(f"R² = {r2_score(y_test, preds)}")

# 예측
new_X = pd.DataFrame({
    "정류장수" : [2, 6, 10],
    "신호등수" : [1, 4, 7],
    "승차인원" : [3, 5, 30],
})
new_preds = new_X.copy()
new_preds["예상시간"] = pipe.predict(new_X).round(2)
print("<신규 예측 결과>")
print(new_preds)



