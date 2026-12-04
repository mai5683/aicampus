"""
# ML 실습 : 다이아몬드 세공 등급 분류하기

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
        "figure.figsize": (7, 6),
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
dataset = sns.load_dataset("diamonds").sample(n=5000, random_state=42)
# print(dataset)
# print(type(dataset))      # type과 len은 수시로 확인해주자.
# print(len(dataset))

# 특징(feature) 정답(class) 분리
X = dataset[feature_cols]   # DataFrame
y = dataset["cut"]          # Series

# 데이터셋 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"학습데이터 = {len(X_train)}개, 테스트데이터 = {len(X_test)}개")

# 모델 생성
tree = DecisionTreeClassifier(random_state=42)
forest = RandomForestClassifier(n_estimators=100, random_state=42)

# 학습
tree.fit(X_train, y_train)
forest.fit(X_train, y_train)

# 정확도 비교
tree_train_acc = tree.score(X_train, y_train) * 100
forest_train_acc = forest.score(X_train, y_train) * 100
tree_test_acc = tree.score(X_test, y_test) * 100
forest_test_acc = forest.score(X_test, y_test) * 100

print(f"의사결정나무 학습 정확도 = {tree_train_acc:.2f} %")
print(f"의사결정나무 학습 정확도 = {forest_train_acc:.2f} %")
print(f"의사결정나무 테스트 정확도 = {tree_test_acc:.2f} %")
print(f"랜덤포레스트 테스트 정확도 = {forest_test_acc:.2f} %")
acc_diff = forest_test_acc - tree_test_acc
print(f"(+{acc_diff:.2f}% 향상됨) \n")

# 혼동행렬 및 분류 성능 보고서 (예측 필요)
predictions = forest.predict(X_test)
cm = confusion_matrix(y_test, predictions, labels=cut_order)
df_cm = pd.DataFrame(cm, index=cut_order, columns=cut_order)    # cut_order : 정답지가 어떤 형태인지 보여줌
print("<혼동행렬>")
print(df_cm, "\n")

print("<분류 보고서>")
print(
    classification_report(
        y_test, predictions,
        labels=cut_order,
        digits=3,
        zero_division=0
    )
)

df_importance = pd.DataFrame({
    "feature" : feature_cols,
    "importance" : forest.feature_importances_
}).sort_values("importance", ascending=False)

print("<특징 중요도>")
print(df_importance, "\n")




