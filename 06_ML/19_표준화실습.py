"""
# 머신러닝 실습 : KNN과 데이터 스케일링

와인 데이터셋(load_wine)을 이용하여 스케일링 적용 여부에 따른
KNN 모델의 분류 성능을 비교하시오.

##  [주의사항]
- 학습 데이터는 fit_transform()을 사용한다.
- 테스트 데이터와 새로운 데이터는 transform()을 사용한다.
"""

import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split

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

# 새로운 와인 데이터 (13개 특징)
new_wine = np.array([[
    13.7, 2.0, 2.45, 17.0, 106.0, 2.84, 2.98,
    0.29, 1.90, 5.5, 1.06, 3.16, 1115.0
]])

## [요구사항]

# 1. 와인 데이터셋을 불러오고 특징별 최솟값과 최댓값을 출력하시오.
dataset = load_wine()

df = pd.DataFrame(dataset.data,
                  columns=dataset.feature_names)

# print(df.min())
# print(df.max())
print(df.agg([min, max]))

# 2. 학습 데이터 80%, 테스트 데이터 20%로 분리하시오.
#     - random_state=42, stratify=y
X = df
y = dataset.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"학습데이터 = {len(X_train)}개, 테스트데이터 = {len(X_test)}개")

# 3. 다음 세 가지 방식으로 KNN 모델을 학습시키시오.
#    - 원본 데이터
#    - 표준화(StandardScaler)
#    - 정규화(MinMaxScaler)
#    - 모든 모델의 n_neighbors=5

# 4. 각 모델의 테스트 정확도를 백분율로 출력하시오.

# 5. 세 모델의 테스트 정확도를 막대그래프로 비교하시오.

# 6. 아래 제공된 와인 데이터를 표준화한 후 품종을 예측하시오.
#    - StandardScaler를 적용한 KNN 모델 사용
