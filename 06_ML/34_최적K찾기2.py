"""
# K-Fold 교차검증 실습

파일명 : `34_최적K찾기.py`

유방암 데이터셋 (breast_cancer)을 불러와서 KNN을 사용하여 분류를 위한 학습을 하려고 합니다.
하지만 KNN에서 n_neighbors를 얼마로 설정해야 할지 잘 모르는 상황입니다.
K-Fold 교차검증을 사용하여 n_neighbors에 따른 성능 지표를 비교하시고, 최적의 K값이 얼마인지 출력하세요

K가 변화함에 따라 달라지는 정확도를 라인차트로 그리시기 바랍니다
"""

import seaborn as sns
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier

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

# 데이터셋 불러오기
dataset = load_breast_cancer()
X = dataset.data
y = dataset.target
print("특징 크기", X.shape)

# k명의 이웃으로 판정할 때의 KNN 코드+점수확인
for k in range(1, 20, 1): # 1~19
    model = KNeighborsClassifier(n_neighbors=k)
    scores = cross_val_score(model, X, y, cv=5)
    print(f"k = {k}일 때")
    print("→ 평균 정확도", np.mean(scores))
    print("→ 표준편차", np.std(scores))






