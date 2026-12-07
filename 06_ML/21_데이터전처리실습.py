"""
# # 머신러닝 실습 : 배송 지연 예측하기 (결측치 처리와 원-핫 인코딩)

# 배송 거리(km), 택배 무게(kg), 배송 지역(서울, 경기, 지방) 데이터를 이용해 배송이 `정시도착`할지 `지연`될지 분류하는 모델을 만드세요.

# [데이터]
# - 배송지역
# - 거리
# - 무게
# - 배송결과 : 모델이 예측해야 할 정답 ("정시도착", "지연")
"""


import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# --------------------------------------------------
# 연습용 데이터 — 제공 코드
# --------------------------------------------------
df = pd.DataFrame({
    "배송지역": [
        "서울", "서울", "경기", "경기", "지방", "지방",
        "서울", "서울", "경기", "경기", "지방", "지방",
        "서울", "경기", "지방", "지방"
    ],
    "거리": [
        10.0, np.nan, 35.0, 40.0, 120.0, 150.0,
        15.0, 20.0, np.nan, 45.0, 250.0, 300.0,
        50.0, 90.0, 280.0, 320.0
    ],
    "무게": [
        2, 3, 5, 4, 3, 5,
        15, 18, 20, 22, 12, 16,
        25, 28, 18, 24
    ],
    "배송결과": [
        "정시도착", "정시도착", "정시도착", "정시도착", "정시도착", "정시도착",
        "정시도착", "정시도착", "지연", "지연", "지연", "지연",
        "지연", "지연", "지연", "지연"
    ]
})



X = df[["배송지역", "거리", "무게"]].copy()
y = df[["배송결과"]]

X_encoded = pd.get_dummies(X, columns=["배송지역"], dtype=int)

# [요구사항]
# - train_test_split()으로 학습용 75%, 테스트용 25%로 분리하세요. (조건: random_state=42, stratify=y 적용)
X_train, X_test, y_train, y_test = train_test_split(
    X_encoded, y, test_size=0.25, random_state=42, stratify=y
)
print(X_encoded)

# - 결측치는 평균값으로 대체하세요.
mean_temp = X_train["거리"].mean()

X_train["거리"] = X_train["거리"].fillna(mean_temp)
X_test["거리"] = X_test["거리"].fillna(mean_temp)

# - 모델은 의사결정나무를 쓰세요 (random_state=42)
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

# - 학습 정확도와 테스트 정확도를 출력하세요.
print("<정확도 확인>")
print(f"학습 : {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 : {model.score(X_test, y_test) * 100:.2f} %")

# - 아래 새로운 배송 데이터 2건의 결과를 예측하세요.

# 예측할 새로운 데이터 ('서울' 데이터가 없는 상태)
new_delivery = pd.DataFrame({
    "배송지역": ["경기", "지방"],
    "거리": [30.0, 290.0],
    "무게": [4, 20]
})

# 아래에 작성하세요.
new_X_encoded = pd.get_dummies(new_delivery, columns=["배송지역"], dtype=int)

new_X_encoded = new_X_encoded.reindex(columns=X_encoded.columns, fill_value=0)

predictions = model.predict(new_X_encoded)
print("<예측 결과>")
for i in range(len(predictions)):
    print(
        f"[입력] "
        f"{new_delivery.loc[i, "배송지역"]}, "
        f"{new_delivery.loc[i, "거리"]}, "
        f"{new_delivery.loc[i, "무게"]} → "
        f"예측 : {predictions[i]}"
    )






