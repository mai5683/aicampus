"""
# K-Fold 교차검증 실습

파일명 : `34_최적K찾기.py`

유방암 데이터셋 (breast_cancer)을 불러와서 KNN을 사용하여 분류를 위한 학습을 하려고 합니다.
하지만 KNN에서 n_neighbors를 얼마로 설정해야 할지 잘 모르는 상황입니다.
K-Fold 교차검증을 사용하여 n_neighbors에 따른 성능 지표를 비교하시고, 최적의 K값이 얼마인지 출력하세요

K가 변화함에 따라 달라지는 정확도를 라인차트로 그리시기 바랍니다
"""
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.datasets import load_breast_cancer, load_wine, load_iris
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier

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
for k in range(1, 30, 1): # 1~29
    model = KNeighborsClassifier(n_neighbors=k)
    scores = cross_val_score(model, X, y, cv=5)
    mean_list.append(np.mean(scores)) # 평균 추가
    std_list.append(np.std(scores)) # 표준편차 추가

# 가장 큰 평균은 어디에 있나?
# - 가장 큰 평균이 궁금하면 np.max()를 쓰면 된다
# - 가장 큰 평균의 위치가 궁금하면 np.argmax()를 쓰면 된다
best_index = int(np.argmax(mean_list))
beautiful_k = best_index + 1
beautiful_mean = mean_list[best_index]
print(f"최고 평균의 위치 = {best_index}")
print(f"최고 평균 정확도 = {beautiful_mean}")
print(f"최고 평균 표준편차 = {std_list[best_index]}")
print(f"최적의 K = {beautiful_k}")

# 차트로 시각화
chart = sns.lineplot(
    x=range(1, 30, 1),  #x축은 k의 변화
    y=mean_list,        #y축은 평균 정확도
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
chart.set_xticks(range(1, 30, 1))
chart.legend()

plt.tight_layout()
plt.show()



