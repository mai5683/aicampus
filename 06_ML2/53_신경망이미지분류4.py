"""
ML 신경망 마지막 예제 (이미지 분류)

숫자가 손글씨 형태로 그려진 이미지를 분류하는 것이 목표

사이킷런에 존재하는 load_digits()로 데이터셋을 불러온다

- 이미지 크기를 (8x8)로 만든 소형 데이터이고 0부터 9 중 하나가 써있다
- 원래 픽셀은 0~255이지만 여기서는 0~15(16종류)으로 구성되어 있다
- 결국에는 이미지도 숫자 배열일 뿐이라는 사실이 중요!

우리는 MLPClassifier를 만들어서 값을 예측하도록 구현하는 것이 목표!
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
# print("<첫 이미지 정보>")
# print(digits.images[0].astype(int))
# print(f"정답 = {digits.target[0]}")
# print()

# 데이터 준비
# - digits.images에는 (8,8) 배열이 들어있고
# - digits.data에는 (64,) 배열이 들어있다
X = digits.data
y = digits.target
# print(X.shape)

# 표준화는 어떻게?
# - 활성화 함수들은 대부분 작은 수(-1 ~ 1) 사이에 특화되어 있다
# - 표준화를 하지 않으면 10이나 16이나 그냥 큰 수가 되어 버린다
# - StandScaler를 쓰면 평균이 0이 되므로 기준이 명확하지 않다 (이미지마다 평균이 다르기 때문)
# - MinMaxScaler를 쓰면 이미지의 최소/최대값을 기준으로 정규화하므로 일정하지 않다
# - 둘다 기준이 모호하므로 전체 픽셀을 16으로 나눠서 0~1사이로 맞춘다 (수작업)
# - 정답은 표준화 하지 않는다
X = X / 16

# 학습 및 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42,
    stratify=y # 분류라서 적는다 (안적으면 쏠림현상 생김)
)

# 모델 만들고 학습 시키기 (파이프라인 구축 안함)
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

# 은닉층의 가중치랑 편향은 몇개일까?
# - 1개 입력 데이터가 64개이고
# - 심사위원이 64명이면...
# - 가중치는 64 x 64 = 4,096개
# - 편향은 심사위원수이므로 64개
# - 역전파로 자동갱신되며 학습된다는 사실을 잊으면 안된다

# 목표 : 내가 만든 이미지(images/my.png)를 읽어와서 예측
# 필요한 전처리 : 학습 이미지와 동일한 형태가 되도록

import cv2
from pathlib import Path

image_path = Path(__file__).resolve().parent / "images" / "my.png"
image = cv2.imdecode(
    np.fromfile(image_path, dtype=np.uint8),
    cv2.IMREAD_GRAYSCALE # 애초에 흑백으로 읽도록 옵션 지정 (0~255)
)

# 1순위 : 흑백반전
# image = 255 - image # 직접 할 경우
image = cv2.bitwise_not(image) # 제공되는 명령 (반전)

# 2순위 : 크기조절
image = cv2.resize(image, (8,8), interpolation=cv2.INTER_AREA)

# 3순위 : 이미지 밝기 조정
# [1] 0~15로 맞추고 → 0~1로 맞출건지
# [2] 0~1로 맞출건지
image = image / 255 * 16
image = image.astype(int)

# 4순위 : 일자로 펼쳐야 한다
image_X = image.reshape(1, 64) # 2차원
# image_X = image.flatten() # 1차원
# print(image_X)

# image는 8x8 형태, image_X는 1x64 형태
np.set_printoptions(suppress=True)

# image_X에 대한 예측
pred = model.predict(image_X)[0]
probs = model.predict_proba(image_X)[0]

print(f"예측 = {pred}")
print("<확률>")
print(np.round(probs * 100, 2))

# image를 시각화
import matplotlib.pyplot as plt
import seaborn as sns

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

sns.heatmap(
    image, # 내가 그린 이미지
    cmap="gray",
    annot=True,
    fmt=".0f",
    square=True,
    cbar=False,
)

plt.tight_layout()
plt.show()
