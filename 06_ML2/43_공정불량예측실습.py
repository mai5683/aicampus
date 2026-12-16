"""
# 머신러닝 실습 : 공정 센서 데이터 불량 예측 (로지스틱 회귀 파이프라인)

파일명 : 43_공정불량예측실습.py

공장 기계의 `작업온도(°C)`와 `압력(bar)` 데이터로 불량여부(0=정상, 1=불량)를 분류하는
로지스틱 회귀 파이프라인을 구성하고, `new_sensors` 3건의 불량 확률(%)과 판정을 출력하세요.

[추가 질문]
1. 두 번째 샘플(온도 74°C, 압력 3.2bar)의 불량 확률은 몇 %로 나왔나요?
2. 불량품을 절대 놓치면 안 되는 정밀 부품 공장이라면, 불량 판정 기준 확률을 50%보다 낮춰야 할까요, 높여야 할까요?
"""

# 아래에 코드를 작성하세요.


import numpy as np
import pandas as pd
from sklearn.impute import KNNImputer

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

df = pd.DataFrame({
    "작업온도": [
        60, 62, 61, 63, 64, 65, 63, 66, 67, 65,
        68, 70, 69, 71, 72, 73, 74, 72, 75, 76,
        77, 78, 79, 80, 81, 82, 83, 84, 85, 86
    ],
    "압력": [
        2.0, 2.1, 2.0, 2.2, 2.3, 2.2, 2.4, 2.5, 2.4, 2.6,
        2.7, 2.8, 2.7, 2.9, 3.0, 3.1, 3.2, 3.0, 3.3, 3.4,
        3.5, 3.6, 3.7, 3.8, 3.9, 4.0, 4.1, 4.2, 4.3, 4.4
    ],
    "불량여부": [
        0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 1, 0, 1, 0, 1, 1,
        1, 1, 1, 1, 1, 1, 1, 1, 1, 1
    ]
})


# [요구사항]
# 1. 특징(`X`: 작업온도, 압력)과 정답(`y`: 불량여부)을 분리하고, 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 비율 유지).
X = df[["작업온도", "압력"]]
y = df["불량여부"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 2. `Pipeline`으로 표준화와 로지스틱 회귀 모델을 묶어 학습하고, 학습·테스트 정확도를 출력하세요. (최대한 간단한 파이프라인 구축, ColumnTransformer 제외)
pipe = Pipeline([
    ("scaler", StandardScaler()),
    # ("imputer", KNNImputer(n_neighbors=3)),
    ("model", LogisticRegression())
])
pipe.fit(X_train, y_train)

# 정확도를 구하여 출력
train_acc = pipe.score(X_train, y_train)    # 학습 정확도 구하기
test_acc = pipe.score(X_test, y_test)       # 테스트 정확도 구하기
print("<모델 정확도>")
print(f"학습 정확도 = {train_acc * 100:.2f}%")
print(f"테스트 정확도 = {test_acc * 100:.2f}%")

# 3. `new_sensors` 3건의 불량 확률(%)과 최종 판정(`정상`/`불량`)을 예측해 출력하세요.
new_sensors = pd.DataFrame({
    "작업온도": [62, 74, 85],
    "압력": [2.1, 3.2, 4.3]
})

probs = pipe.predict_proba(new_sensors)
print("<예측 확률>")
print(probs)

# 사실상 probs만 알면 예측은 probs >= 0.5로 구할 수 있다.
# (1) 확률로 직접 예측 (합격선 조절 가능)
print("<예측 결과>")
pred1 = probs[:, 1] >= 0.5
pred1 = pred1.astype(int)
print(pred1)

# (2) 함수를 사용하여 예측 (합격선 조절 어려움)
pred2 = pipe.predict(new_sensors)
print(pred2)

# 결과를 DataFrame 형태로 출력
result = new_sensors.copy()
result["불량확률"] = probs[:, 1] * 100
# result["판정"] = pred1
result["판정"] = np.where(pred1 == 1, "불량", "정상")

print("<예측 결과 확인>")
print(result)







