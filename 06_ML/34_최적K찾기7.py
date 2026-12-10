"""
# K-Fold 교차검증 실습

파생데이터 계산, 전처리 등 여러 작업들이 모델과 같이 실행되야 하는 경우
즉, 파이프라인을 사용하는 경우에도 K-Fold 교차검증은 가능합니다

원래 모델을 넣던 자리에 파이프라인을 넣으면 처리가 됩니다
"""
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_breast_cancer, load_wine, load_iris
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae Taom",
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
# dataset = load_wine()
# dataset = load_iris()
X = dataset.data
y = dataset.target
print("특징 크기", X.shape)

# 평균과 표준편차를 수집하여 집계 및 시각화
mean_list = []
std_list = []
boundary = range(1, 20, 1)
for k in boundary:
    # 현재 사용하고 있는 사이킷런 데이터셋은
    # 결측치도 없고 범주형 데이터도 없으니 간단하게 스케일링 처리만 합시다!
    model_pipeline = Pipeline([
        ("prep", ColumnTransformer(
            transformers=[
                ("num", Pipeline([
                    ("scaler", StandardScaler())
                ]), list(range(X.shape[1])))
            ],
            verbose_feature_names_out=False
        )),
        ("model", KNeighborsClassifier(n_neighbors=k))
    ])
    scores = cross_val_score(model_pipeline, X, y, cv=5)
    mean_list.append(np.mean(scores)) # 평균 추가
    std_list.append(np.std(scores)) # 표준편차 추가

# Big-O 방식에 입각한 정확도를 구하여 best_index를 찾자
# → 안좋을 때의 정확도를 구해야 한다
# → 평균 - 표준편차
# → numpy로 변환하여 계산
big_o_list = np.array(mean_list) - np.array(std_list)
best_index = np.argmax(big_o_list)
beautiful_k = best_index + 1
beautiful_mean = big_o_list[best_index]

# 차트로 시각화
chart = sns.lineplot(
    x=boundary,          #x축은 k의 변화
    y=big_o_list,        #y축은 Big-O 정확도
    marker="o",
    linewidth=2,
    color="black",
    # zorder=1, #1층으로 이동해 (기본값)
    label="5-Fold 정확도"
)
sns.scatterplot(
    x=[beautiful_k],
    y=[beautiful_mean],
    color="red",
    marker="X",
    s=100,
    label="최적 K값",
    zorder=2, #2층으로 이동해
    ax=chart
)

chart.set_title("KNN 이웃 수에 따른 5-Fold 정확도 변화", fontsize=25)
chart.set_xlabel("이웃 수(K)")
chart.set_ylabel("평균 정확도")
chart.set_xticks(boundary)
chart.legend()

plt.tight_layout()
plt.show()



