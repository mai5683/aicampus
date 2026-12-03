"""
의사결정나무 vs 랜덤포레스트

사이킷런의 유방암 테스트 데이터는 특징이 30개라서 시각화하기 어려움 (30차원)
2개의 특징만 가지는 모의 노이즈 데이터(make_moons)를 사용해서
「과적합 경계」와 「다수결 확률 경계」의 차이를 비교해봅시다

make_moons는 직선 한개로는 도저히 나눌 수 없는 연습 데이터 생성 함수
"""
import pandas as pd
from fontTools.varLib.instancer import verticalMetricsKeptInSync
from scipy.stats import alpha
from sklearn.datasets import make_moons
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import DecisionBoundaryDisplay
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

import matplotlib.pyplot as plt
import seaborn as sns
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

# 노이즈 생성 (샘플 300개, 강도 30%, 시드고정)
X, y = make_moons(n_samples=300, noise=0.30, random_state=42)

# print(X) # 2차원 좌표
# print(y) # 반달의 모양 (0=위쪽 반달, 1=아래쪽 반달)

# 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 의사결정나무와 랜덤포레스트에 각 데이터를 학습시켜서 시각화한 뒤 차이를 보자!
model_tree = DecisionTreeClassifier(random_state=42)
model_forest = RandomForestClassifier(random_state=42, n_estimators=100)

model_tree.fit(X_train, y_train)
model_forest.fit(X_train, y_train)

# 정확도 비교
print("<정확도 비교>")
print(
    f"(1) "
    f"의사결정나무 = 학습({model_tree.score(X_train, y_train)*100:.1f}%) , "
    f"테스트({model_tree.score(X_test, y_test)*100:.1f}%)"
)
print(
    f"(2) "
    f"랜덤포레스트 = 학습({model_forest.score(X_train, y_train)*100:.1f}%) , "
    f"테스트({model_forest.score(X_test, y_test)*100:.1f}%)"
)

# 예측 및 차트 시각화용 데이터 준비
pred_tree = model_tree.predict(X_test) # 의사결정나무의 예측 데이터
pred_forest = model_forest.predict(X_test) # 랜덤포레스트의 예측 데이터

df = pd.DataFrame({
    "X1": X_test[:, 0],         #첫 번째 좌표만
    "X2": X_test[:, 1],         #두 번째 좌표만
    "target": y_test,           # 정답 데이터
    "pred_tree": pred_tree,     # 의사결정나무의 예측 데이터
    "pred_forest": pred_forest,  # 랜덤포레스트의 예측 데이터
})

# 정답과 오답 데이터 분리 (트리와 포레스트 각각)
condition = df["target"] == df["pred_tree"]
tree_correct = df[condition] #트리의 정답
tree_wrong = df[~condition] #트리의 오답

condition = df["target"] == df["pred_forest"]
forest_correct = df[condition] #포레스트의 정답
forest_wrong = df[~condition] #포레스트의 오답

# 경계를 그리고 색상을 칠해서 시각적으로 분류되는 정도를 구분
# Seaborn 산점도(Scatter) + 배경 확률 경계(DecisionBoundaryDisplay) 활용
# 왼쪽에 의사결정나무, 오른쪽에 랜덤포레스트가 위치하도록 서브플롯을 사용

# 서브플롯 생성
fig, axes = plt.subplots(
    1, 2,
    figsize=(14, 6),
    constrained_layout=True # 구성요소끼리 겹치지 않도록 위치 자동조정 옵션 ON
)

# 전체 제목 설정
fig.suptitle("의사결정나무(좌)와 랜덤포레스트(우)의 결정 경계 비교", fontsize=30)

#----------------------------------------------------------
# (좌) 의사결정나무 : 배경 → 경계 → 정답 → 오답
#----------------------------------------------------------

# 배경으로 예측 확률을 표시
DecisionBoundaryDisplay.from_estimator(
    model_tree, # 사용한 모델
    X, # 좌표 데이터
    response_method="predict_proba", #확률형 영역 표시
    plot_method="contourf", #내부가 채워진 경계 표시
    levels=20, #표시 강도의 단계
    vmin=0, #값의 최소치
    vmax=1, #값의 최대치
    cmap="RdBu", #색상패턴
    alpha=0.75, #불투명도
    ax=axes[0] #서브플롯 위치
)

# 경계
DecisionBoundaryDisplay.from_estimator(
    model_tree, # 사용한 모델
    X, # 좌표 데이터
    response_method="predict_proba", #확률형 영역 표시
    plot_method="contour", # 경계만 표시
    levels=[0.5], #표시 강도의 단계
    colors="black", #경계색상
    linewidths=1.5, #경계두께
    ax=axes[0] #서브플롯 위치
)

# 정답
sns.scatterplot(
    data=tree_correct, #정답 데이터
    x="X1",
    y="X2",
    hue="target",
    palette={0:"#e74c3c", 1:"#3498db"},
    s=25,
    marker="o",
    legend=False,
    ax=axes[0] #서브플롯 위치 지정
)

# 오답
sns.scatterplot(
    data=tree_wrong, #정답 데이터
    x="X1",
    y="X2",
    hue="target",
    palette={0:"#e74c3c", 1:"#3498db"},
    s=75,
    marker="X",
    legend=False,
    ax=axes[0] #서브플롯 위치 지정
)



#----------------------------------------------------------
# (우) 랜덤포레스트 : 배경 → 경계 → 정답 → 오답
#----------------------------------------------------------

# 배경으로 예측 확률을 표시
DecisionBoundaryDisplay.from_estimator(
    model_forest, # 사용한 모델
    X, # 좌표 데이터
    response_method="predict_proba", #확률형 영역 표시
    plot_method="contourf", #내부가 채워진 경계 표시
    levels=20, #표시 강도의 단계
    vmin=0, #값의 최소치
    vmax=1, #값의 최대치
    cmap="RdBu", #색상패턴
    alpha=0.75, #불투명도
    ax=axes[1] #서브플롯 위치
)

# 경계
DecisionBoundaryDisplay.from_estimator(
    model_forest, # 사용한 모델
    X, # 좌표 데이터
    response_method="predict_proba", #확률형 영역 표시
    plot_method="contour", # 경계만 표시
    levels=[0.5], #표시 강도의 단계
    colors="black", #경계색상
    linewidths=1.5, #경계두께
    ax=axes[1] #서브플롯 위치
)

# 정답
sns.scatterplot(
    data=forest_correct, #정답 데이터
    x="X1",
    y="X2",
    hue="target",
    palette={0:"#e74c3c", 1:"#3498db"},
    s=25,
    marker="o",
    legend=False,
    ax=axes[1] #서브플롯 위치 지정
)

# 오답
sns.scatterplot(
    data=forest_wrong, #정답 데이터
    x="X1",
    y="X2",
    hue="target",
    palette={0:"#e74c3c", 1:"#3498db"},
    s=75,
    marker="X",
    legend=False,
    ax=axes[1] #서브플롯 위치 지정
)

# 차트 표시
plt.show()

