# # 신경망 실습 : Fashion-MNIST 의류 10종 분류 (MLPClassifier)
#
# 파일명 : 55_패션이미지분류실습.py
#
# OpenML의 `Fashion-MNIST` 의류 이미지(28x28 흑백, 밝기 0~255, 10종류) 중 앞 6,000장을 사용해 `MLPClassifier`로 의류 종류를 분류하고 결과를 분석하세요.
#
# [요구사항]
# 1. `X_raw`(밝기 0~255)를 `0.0~1.0` 범위로 정규화하고, 학습 80% / 테스트 20%로 분할하세요  (`random_state=42`, 비율 유지).
# 2. `MLPClassifier` 모델을 학습하고 반복 횟수(`n_iter_`), 학습·테스트 정확도, 분류 리포트(`CLASS_NAMES` 적용)를 출력하세요.
# 3. 테스트 데이터의 혼동행렬을 Seaborn 히트맵으로 시각화하세요.
#
# [추가 질문]
# 1. `54`번(얼굴)과 달리 이번 실습에서 `X_raw / 255.0` 정규화가 필요한 이유는 무엇인가요?
# 2. 혼동행렬을 보고 모델이 가장 자주 헷갈리는 의류 조합은 무엇인지 찾아보세요.
# 3. 테스트 오답 의류 이미지 최대 8장을 실제 의류명·예측 의류명·확률(%)과 함께 시각화하세요.


import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.datasets import fetch_openml
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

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
        "axes.labelweight": "bold",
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

CLASS_NAMES = [
    "티셔츠", "바지", "스웨터", "드레스", "코트",
    "샌들", "셔츠", "스니커즈", "가방", "앵클부츠",
]

# 데이터 불러오기 (최초 실행 시 약 30MB 자동 다운로드 후 캐시 저장)
# CPU 빠른 실습을 위해 앞 6,000장만 추출하고, 문자열 정답을 정수로 변환합니다.
fashion = fetch_openml("Fashion-MNIST", version=1, as_frame=False, parser="liac-arff")
X_raw = fashion.data[:6000].astype(np.float32)  # (6000, 784), 밝기 0~255
y = fashion.target[:6000].astype(int)           # (6000,), 정수 0~9

X = X_raw / 255

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = MLPClassifier(
    random_state=42,
    max_iter=1000,
    learning_rate_init=0.01,
    activation="logistic",
    hidden_layer_sizes=(64,)
)
model.fit(X_train, y_train)

train_acc = model.score(X_train, y_train) * 100
test_acc = model.score(X_test, y_test) * 100
predictions = model.predict(X_test)
report = classification_report(y_test, predictions, target_names=CLASS_NAMES)

print("<학습 결과 분석>")
print(f"반복 횟수 = {model.n_iter_}번")
print(f"학습 정확도 = {train_acc:.2f}%")
print(f"테스트 정확도 = {test_acc:.2f}%")
print()
print("<분류 리포트>")
print(report)


cm = confusion_matrix(y_test, predictions)
# print(cm)

chart = sns.heatmap(
    cm,
    cmap="Blues",
    annot=True,
    fmt="d",
    square=True,
    cbar=False, xticklabels=CLASS_NAMES, yticklabels=CLASS_NAMES,
)

chart.set_title("혼동행렬")
chart.set_xlabel("예측")
chart.set_ylabel("실제")

plt.tight_layout()
plt.show()


# --------------------------------------------------------
# 추가질문
# --------------------------------------------------------
# 추가질문 1
#

# 추가질문 2
# 셔츠 → 스웨터 : 실제로는 셔츠이지만 스웨터로 잘못 예측한 게 37개

# 추가질문3

wrong_idx = np.where(y_test != predictions)[0][:8]

probs = model.predict_proba(X_test)
# print(probs.shape)

for idx in wrong_idx:
    # real_num = y_test[idx]
    # real_name = CLASS_NAMES[real_num]
    real_name = CLASS_NAMES[y_test[idx]]
    # pred_num = predictions[idx]
    # pred_name = CLASS_NAMES[pred_num]
    pred_name = CLASS_NAMES[predictions[idx]]
    prob = np.max(probs[idx]) * 100

    print(real_name, pred_name, prob)


