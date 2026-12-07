"""
데이터 전처리
- 결측치 처리
- 원-핫 인코딩 (One-Hot Encoding)

여태까지 우리가 학습하고 테스트하며 예측한 데이터들의 특징은 전부 다 "숫자"였다.
특징 데이터 중에 문자열이 존재할 수 있다.
(동전 문제에서의 정산기(A, B, C), 설비라인, 분류, ...)

사이킷런에서 제공하는 ML 모델은 특징(X)에 문자열이 있으면 에러가 난다.

그렇다고 A, B, C에 순차적인 번호를 부여할 수도 없다.
(ML 모델이 오해해서 평균, 표준편차, 최대, 최소 등을 구하려고 한다.)

[잘못된 변환]
A라인 = 1, B라인 = 2, C라인 = 3 과 같이 바꾸면
C가 A보다 3배 크다는 말도 안 되는 규칙이 생길 수 있다.

[올바른 변환 - 원-핫 인코딩]
라인별로 항목을 만들고 0, 1 로 표기
A라인 = [1, 0, 0]
B라인 = [0, 1, 0]
C라인 = [0, 0, 1]

결측치도 처리하지 않으면 학습에서 에러가 난다.
- 분리 전에 제거할 지
- 분리 후에 제거할 지
- 제거한다면 어떻게 채울 건지...

"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier

df = pd.DataFrame({
    "설비라인": [
        "A라인", "A라인", "B라인", "B라인", "C라인", "C라인",
        "A라인", "A라인", "B라인", "B라인", "C라인", "C라인"
    ],
    "가동시간": [
        10, 12, 15, 14, 20, 22,
        45, 50, 48, 52, 60, 65
    ],
    "온도": [
        42.0, np.nan, 45.0, 44.0, 48.0, 47.0,   # 두 번째 행에 결측치(NaN) 존재
        80.0, 85.0, np.nan, 82.0, 90.0, 92.0    # 아홉 번째 행에 결측치(NaN) 존재
    ],
    "상태": [
        "정상", "정상", "정상", "정상", "정상", "정상",
        "이상", "이상", "이상", "이상", "이상", "이상"
    ]
})

print("<원본 데이터 확인>")
print(df, "\n")
print("<결측치 개수>")
print(df.isna().sum())

# 특징과 정답 분리
X = df[["설비라인", "가동시간", "온도"]].copy()
y = df[["상태"]]


# --------------------------------------------------------
# 범주형 데이터에 대해 원-핫 인코딩 처리
# --------------------------------------------------------
# 명령 : pd.get_dummies()
X_encoded = pd.get_dummies(X, columns=["설비라인"], dtype=int)
print("<원-핫 인코딩>")
print(X_encoded, "\n")

# 학습/테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X_encoded, y, test_size=0.2, random_state=42, stratify=y
)


# --------------------------------------------------------
# 결측치 처리 (데이터 분리 후)
# --------------------------------------------------------
# (중요) 결측치는 "학습용 데이터"로 계산하여 채운다. (테스트 데이터를 사용하지 않는다.)
mean_temp = X_train["온도"].mean()
print(f"학습용 데이터의 평균 온도 = {mean_temp}")

X_train["온도"] = X_train["온도"].fillna(mean_temp)
X_test["온도"] = X_test["온도"].fillna(mean_temp)

# 처리 완료된 데이터로 모델 학습 후 평가
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

print("<정확도 확인>")
print(f"학습 정확도 = {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 = {model.score(X_test, y_test) * 100:.2f} %")
print()


# --------------------------------------------------------
# 만들어진 모델로 새로운 데이터를 예측
# --------------------------------------------------------
# (중요) 예측에 사용할 데이터도 원-핫 인코딩 처리가 되어야 한다.

new_X = pd.DataFrame({
    "설비라인" : ["B라인", "C라인"],
    "가동시간" : [13, 58],
    "온도" : [43.0, 88.0],
})

new_X_encoded = pd.get_dummies(new_X, columns=["설비라인"], dtype=int)
print("<에측에 사용할 특징 범주화 결과>")
print(new_X_encoded, "\n")

# 문제는 학습데이터의 특징과 예측데이터 특징의 범주가 다를 수 있다는 것
# 학습 = A라인, B라인, C라인
# 예측 = B라인, C라인
new_X_encoded = new_X_encoded.reindex(columns=X_encoded.columns, fill_value=0)
                                              # fill_value 넣지 않으면 None 으로 표기됨
print("<인덱스 재설정 결과>")
print(new_X_encoded, "\n")

# 예측부터는 동일
predictions = model.predict(new_X_encoded)
print("<예측 결과>")
for i in range(len(predictions)):
    print(
        f"[입력] "
        f"{new_X.loc[i, "설비라인"]}, "
        f"{new_X.loc[i, "가동시간"]}h, "
        f"{new_X.loc[i, "온도"]}도 → "
        f"예측 : {predictions[i]}"
    )




