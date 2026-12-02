"""
# ML 실습 과제

##  머신러닝 실습 2 : 유방암 데이터 분류 및 데이터 분리 옵션 비교
파일명 : 06_유방암분류_실습.py

scikit-learn에 내장된 유방암(breast_cancer) 데이터셋을 사용하여
종양의 크기, 질감 등 30가지 특징으로 악성(malignant)과 양성(benign)을 분류하는 모델을 만드세요.

## [요구사항]
1. load_breast_cancer()로 데이터를 불러오고 X, y를 저장하세요.
2. 전체 데이터 수와 분류 대상(target_names)을 출력하세요.
3. train_test_split()으로 학습용 75%, 테스트용 25%로 분리하세요.
   (조건: random_state=42, stratify=y 적용)
4. DecisionTreeClassifier 모델을 생성(random_state=42)하고 학습시키세요.
5. 학습 정확도와 테스트 정확도를 출력하세요.
6. 테스트 데이터 전체를 예측한 뒤, 처음 10개 샘플의 실제 정답과 예측값을 비교 출력하세요.

## [추가 문제]
1) test_size를 0.3(테스트 30%)으로 변경했을 때의 학습 정확도와 테스트 정확도를 비교해 보세요.
2) stratify=y 옵션을 뺐을 때와 넣었을 때 테스트 데이터의 클래스(0과 1) 개수가 어떻게 달라지는지 확인해 보세요.
   (힌트: y_test.tolist().count(0), y_test.tolist().count(1) 활용)
"""

from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

# 데이터셋 불러오기
dataset = load_breast_cancer()
# print(dataset)
# print(type(dataset))

X = dataset.data
y = dataset.target
print("<데이터셋 분석>")
print(f"입력 수 = {len(X)}, 정답 수 = {len(y)}")
print(f"분류 대상 = {dataset.target_names}")
print(f"특징 개수 = {len(dataset.feature_names)} 개")

# 데이터셋 분리하기 (학습용 75% , 테스트용 25%)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25,
    random_state=42,
    stratify=y
)
print(f"학습용 입력 수 = {len(X_train)} , 정답 수 = {len(y_train)}")
print(f"테스트용 입력 수 = {len(X_test)} , 정답 수 = {len(y_test)}")
# (+추가) stratify=y 옵션에 따른 데이터 분포 확인
print(f"정답에 포함된 0의 개수 = {y_test.tolist().count(0)} 개")
print(f"정답에 포함된 1의 개수 = {y_test.tolist().count(1)} 개")

# 모델 생성 및 학습
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

# 정확도(accuracy) 출력
train_score = model.score(X_train, y_train)
test_score = model.score(X_test, y_test)

print("<모델 정확도>")
print(f"학습 정확도 = {train_score * 100:.2f} %")
print(f"테스트 정확도 = {test_score * 100:.2f} %")

# 학습한 모델을 이용하여 예측 수행
predictions = model.predict(X_test)

print("<예측 결과 확인>")
# for prediction in predictions: # 정답확인이 어려움
correct, wrong = 0, 0
for i in range(len(predictions)):
    actual = dataset.target_names[ y_test[i] ]
    predicted = dataset.target_names[ predictions[i] ]
    marker = "" if actual == predicted else "→ (오답)"
    # print(f"실제 = {actual:10} , 예측 = {predicted:10} {marker}")
    if actual == predicted:
        correct += 1
    else:
        wrong += 1

print(f"올바른 판정 횟수 = {correct} 회")
print(f"잘못된 판정 횟수 = {wrong} 회")

# 모델의 분류 상태를 확인
print("<모델 분석>")
# print(export_text(model, feature_names=dataset.feature_names))
print(f"최대 트리 깊이 = {model.get_depth()}")
print(f"리프 노드 개수 = {model.get_n_leaves()}")
print(f"전체 노드 개수 = {model.tree_.node_count}")
print(f"분류 클래스 = {model.classes_}")
print(f"분할 기준 = {model.criterion}")

# 시각화
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.tree import plot_tree

sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Malgun Gothic",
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
        "figure.figsize": (16, 9),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

plot_tree(
    model,
    max_depth=None, # 무제한(전부 다 표시)
    # max_depth=1, # 표시할 최대 깊이 제한
    feature_names=dataset.feature_names, # 특징 이름의 종류
    class_names=dataset.target_names, # 분류 결과의 종류
    precision=3, #소수점 정밀도
    filled=True, #불순도에 따른 색상 설정
    rounded=True, #노드 모서리를 둥글게
    impurity=True, #불순도 표시 여부(기본값 : True)
)
plt.title("유방암 분류 의사결정나무", fontsize=20)
plt.tight_layout()
# plt.show()

# 특징 중요도 출력 (학습 후)
import pandas as pd

print("<특징 중요도 확인>")

df = pd.DataFrame({
    "특징" : dataset.feature_names,
    "중요도" : model.feature_importances_
})
condition = df["중요도"] > 0
df = df[condition].sort_values("중요도", ascending=False)
print(df, "\n")

print(f"실제 분석에 사용된 특징은 {len(df)}개 입니다")



