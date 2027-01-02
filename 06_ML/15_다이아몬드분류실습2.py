"""
# ML 실습 : 다이아몬드 세공 등급 분류하기

### 파일명 : `15_다이아몬드분류실습.py`

Seaborn에서 제공하는 다이아몬드 데이터셋(diamonds)의 크기·비율·가격 특징을 이용해
다이아몬드의 세공 등급(cut : Fair / Good / Very Good / Premium / Ideal)을 분류하세요.

### [데이터 특징 (숫자형 7개)]
- carat : 다이아몬드 무게 (캐럿)
- depth : 전체 깊이 비율 (%)
- table : 윗면(테이블) 폭 비율 (%)
- price : 가격 (달러)
- x     : 가로 길이 (mm)
- y     : 세로 길이 (mm)
- z     : 높이 (mm)
- 정답(cut) : 세공 등급 5종 (Fair, Good, Very Good, Premium, Ideal)

* 전체 53,940행 중 빠른 실습을 위해 5,000개를 무작위 추출(sample)하여 사용합니다.
  (문자열 열인 color, clarity는 아직 인코딩을 배우기 전이므로 이번 실습에서는 제외합니다.)

### [요구사항]
1. sns.load_dataset("diamonds")로 데이터를 불러온 뒤,
   sample(n=5000, random_state=42)로 5,000개를 추출하세요.
2. 숫자형 특징 7개(feature_cols)를 X로, "cut" 열을 y로 분리하세요.
3. 전체 데이터 수, 특징 개수, 세공 등급(cut)별 개수를 출력하세요.
4. train_test_split()으로 학습(80%)과 테스트(20%) 데이터를 분리하세요.
   (test_size=0.2, random_state=42, stratify=y)
5. DecisionTreeClassifier(random_state=42) 모델을 생성하고 학습시키세요.
6. RandomForestClassifier(n_estimators=100, random_state=42) 모델을 생성하고 학습시키세요.
7. 두 모델의 학습 정확도와 테스트 정확도를 출력해 과적합 차이를 비교하세요.
8. 랜덤 포레스트의 혼동행렬(confusion_matrix, labels=cut_order)과
   classification_report()를 출력하세요.
9. 각 특징의 중요도(feature_importances_)를 내림차순으로 출력하세요.

### [추가 문제]
1. n_estimators를 10, 50, 100, 200으로 바꾸며 테스트 정확도 변화를 비교하세요.
2. 특징 중요도가 가장 높은 항목 TOP 3를 출력하고, 왜 그 특징들이 세공 등급에 중요한지 생각해 보세요.
3. Seaborn(heatmap, barplot, lineplot)으로 혼동행렬·특성 중요도·나무 개수별 정확도 변화를 시각화해 보세요.
"""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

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
        "figure.figsize": (8, 5),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# --------------------------------------------------
# 제공 상수 (열 이름 및 등급 순서)
# --------------------------------------------------
feature_cols = ["carat", "depth", "table", "price", "x", "y", "z"]
cut_order = ["Fair", "Good", "Very Good", "Premium", "Ideal"]

# 아래에 코드를 작성하세요.
# dataset = sns.load_dataset("diamonds")
dataset = sns.load_dataset("diamonds").sample(n=5000, random_state=42)
# print(dataset)
# print(type(dataset))
# print(len(dataset))

# 특징(feature) 정답(class) 분리
X = dataset[feature_cols] # DataFrame
y = dataset["cut"] # Series

# 데이터셋 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 추가 문제
# 1. n_estimators를 10, 50, 100, 200으로 바꾸며 테스트 정확도 변화를 비교하세요.

counts = [10, 50, 100, 200, 300, 400, 500]
train_acc_list = []
test_acc_list = []
for count in counts:
    forest = RandomForestClassifier(n_estimators=count, random_state=42)
    forest.fit(X_train, y_train)
    forest_train_acc = forest.score(X_train, y_train) * 100
    forest_test_acc = forest.score(X_test, y_test) * 100
    train_acc_list.append(forest_train_acc)
    test_acc_list.append(forest_test_acc)
    print(
        f"N = {count}일 때 : "
        f"학습정확도({forest_train_acc:.2f}%) , "
        f"테스트정확도({forest_test_acc:.2f}%)"
    )

# 조사한 값들을 데이터프레임으로 변경
df_acc = pd.DataFrame({
    "count":counts,
    "train_acc":train_acc_list,
    "test_acc":test_acc_list
})

# 꺾은선 그래프 그리기 (학습정확도, 테스트정확도 각각)
chart = sns.lineplot(
    data=df_acc,
    x="count",
    y="train_acc",
    marker="o",
    label="학습 정확도(%)"
)
sns.lineplot(
    data=df_acc,
    x="count",
    y="test_acc",
    marker="s",
    label="테스트 정확도(%)",
    ax=chart
)

chart.set_title("의사결정나무 수에 따른 정확도 변화", fontsize=25)
chart.set_xlabel("의사결정나무 수(개)", fontsize=18)
chart.set_ylabel("정확도(%)", fontsize=18)
chart.set_xticks(counts)
chart.set_ylim(0, 105)

plt.tight_layout()
plt.show()

# 2. 특징 중요도가 가장 높은 항목 TOP 3를 출력하고, 왜 그 특징들이 세공 등급에 중요한지 생각해 보세요.
# 3. Seaborn(heatmap, barplot, lineplot)으로 혼동행렬·특성 중요도·나무 개수별 정확도 변화를 시각화해 보세요.




