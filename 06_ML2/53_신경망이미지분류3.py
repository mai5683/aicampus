"""
ML 신경망 마지막 예제 (이미지 분류)

숫자가 손글씨 형태로 그려진 이미지를 분류하는 것이 목표

사이킷런에 존재하는 load_digits()로 데이터셋을 불러 온다.

- 이미지 크기를 (8x8)로 만든 소형 데이터이고 0부터 9 중 하나가 써 있다.
- 원래 픽셀은 0~255이지만 여기서는 0~16으로 구성되어 있다.
- 결국에는 이미지도 숫자 배열일 뿐이라는 사실이 중요!

MLPClassifier를 만들어서 값을 예측하도록 구현하는 것이 목표!
"""

import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

pd.set_option("display.max_rows", None) # 모든 행 출력
pd.set_option("display.max_columns", None) # 모든 열 출력
pd.set_option("display.max_colwidth", None) # 긴 문자열 중간 생략 방지
pd.set_option("display.width", None) # 출력 너비 자동 설정

# 데이터 불러오기
digits = load_digits()

# 이미지 정보 및 정답 확인
print("<첫 이미지 정보>")
print(digits.images[0].astype(int))
print(f"정답 = {digits.target[0]}")
print()

# 데이터 준비
# - digits.images에는 (8,8) 배열이 들어 있고
# - digits.data에는 (64,) 배열이 들어 있다.
X = digits.data
y = digits.target
# print(X.shape)

# 표준화는 어떻게?
# - 활성화 함수들은 대부분 작은 수(-1 ~ 1) 사이에 특화되어 있다.
# - 표준화를 하지 않으면 10이나 16이나 그냥 큰 수가 되어 버린다.
# - StandScaler를 쓰면 평균이 0이 되므로 기준이 명확하지 않다. (이미지마다 평균이 다르기 때문)
# - MinMaxScaler를 쓰면 이미지의 최소/최대값을 기준으로 정규화하므로 일정하지 않다.
# - 둘 다 기준이 모호하므로 전체 픽셀을 16으로 나눠서 0~1 사이로 맞춘다. (수작업)
X = X / 16

# 학습 및 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42,
    stratify=y  # 분류라서 적는다. (안 적으면 쏠림현상 생김)
)

# 모델 만들고 학습시키기 (이미 표준화 끝났기 떄문에 파이프라인은 구축하지 않음.)
model = MLPClassifier(
    random_state=42,
    max_iter=1000,
    learning_rate_init=0.01,
    activation="logistic",
    hidden_layer_sizes=(64,)
)
model.fit(X_train, y_train)

# 학습 결과 분석
print("<학습 결과 분석>")
print(f"반복 횟수 = {model.n_iter_}번")
print(f"학습 정확도 = {model.score(X_train, y_train) * 100:.2f}%")
print(f"테스트 정확도 = {model.score(X_test, y_test) * 100:.2f}%")

# 은닉층의 가중치랑 편향은 몇 개일까?
# - 1개 입력 데이터가 64개이고
# - 심사위원 64명이면...
# - 가중치는 64 x 64 = 4,096개
# - 편향은 심사위원수이므로 64개
# - 역전파로 자동 갱신되며 학습된다는 사실을 잊으면 안 된다.

# 전체 테스트 이미지를 주고 예측하도록 처리
preds = model.predict(X_test)           # 예측
probs = model.predict_proba(X_test)     # 확률

result = pd.DataFrame({
    "정답" : y_test,
    "예측" : preds,
    "판정" : np.where(y_test == preds, "일치", "불일치"),
    "확률" : (np.max(probs, axis=1) * 100).round(2),
})

print("<테스트 데이터 예측 결과>")
print(result)





