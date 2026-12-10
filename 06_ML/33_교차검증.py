"""
교차 검증 (Cross Validation)

지금까지 사용한 train_test_split()은 데이터 "한 번"만 나누어 준다.
이걸로 학습해서 평가했을 때 "운(random_state)이 좋으면" 좋은 결과가 나올 수 있다.
반대로 얘기하면, 운이 나쁘면 안 좋은 점수가 나올 수 있다는 것이다.

모델의 상태에 따라 점수가 크게 출렁일 수 있으므로 이걸 막기 위한 절차를 추가

[K-Fold 교차 검증]
전체 데이터를 N등분 한 뒤 N번 번갈아가며 테스트셋을 바꾸어서 평가를 하고 평균을 구한다.

(예) N=5일 경우
- 1회차 : [테스트] [학습] [학습] [학습] [학습]
- 2회차 : [학습] [테스트] [학습] [학습] [학습]
- 3회차 : [학습] [학습] [테스트] [학습] [학습]
- 4회차 : [학습] [학습] [학습] [테스트] [학습]
- 5회차 : [학습] [학습] [학습] [학습] [테스트]
최종 신뢰 점수 = 1회차부터 5회차까지의 평균
"""
from sys import float_repr_style

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.datasets import load_wine
from sklearn.tree import DecisionTreeClassifier


# 최종 목표 : 의사결정나무와 랜덤포레스트의 전체 성능 비교

# 데이터셋 불러오기
dataset = load_wine()
X = dataset.data
y = dataset.target

# 고정된 데이터로 학습테스트 데이터 분리의 시드(seed)를 바꿔가며 정확도 차이를 확인
# for seed in [10, 20, 30, 40, 50]:
#     X_train, X_test, y_train, y_test = train_test_split(
#         X, y, test_size=0.2, random_state=42, stratify=y
#     )
    # model = DecisionTreeClassifier(random_state=42)
    # model.fit(X_train, y_train)
    # score = model.score(X_test, y_test)
    # print(f"테스트 정확도 : {score * 100:.2f} %")

# 5겹 교차 검증
model_tree = DecisionTreeClassifier(random_state=42)
# ndarray = cross_val_score(모델, 특징, 정답, cv=N)
tree_scores = cross_val_score(model_tree, X, y, cv=5)

print(tree_scores)
print(type(tree_scores))

# 성능을 결정짓는 지표는 "평균"과 "표준편차
# 평균 정확도는 높은 게 좋고, 표준편차는 0에 가까울수록 좋다.
print(f"평균 = {np.mean(tree_scores) * 100:.2f} %")
print(f"표준편차 = {np.std(tree_scores) * 100:.2f} %")
print("─" * 30)

# RF 모델도 동일하게 비교
model_forest = RandomForestClassifier(n_estimators=100, random_state=42)
forest_scores = cross_val_score(model_forest, X, y, cv=5)

print(f"평균 = {np.mean(forest_scores) * 100:.2f} %")
print(f"표준편차 = {np.std(forest_scores) * 100:.2f} %")

# 예상되는 문제점
# 1. 결측치가 있다면 실제로 모델을 사용하는 것과 동일한 파이프라인이 필요
# 2. 최적의 K는 어떻게 구하지?


