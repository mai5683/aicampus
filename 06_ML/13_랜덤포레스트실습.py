"""
# ML실습 : 랜덤포레스트 (붓꽃 세트)

파일명 : `13_랜덤포레스트실습.py`

사이킷런 붓꽃세트(iris) 데이터를 이용해서 랜덤포레스트로 학습시키고 테스트하여 지표를 출력

- 테스트 데이터 비율은 20%
- 혼동행렬 히트맵
- 주요 특성 막대그래프
"""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.constants import precision
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, \
    confusion_matrix
from sklearn.model_selection import train_test_split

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

# 데이터 불러오기
dataset = load_iris()

# 입력 정답 분리하기
X = dataset.data
y = dataset.target

# 학습 및 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"전체 데이터 = {len(y)}개")
print(f"학습 데이터 = {len(y_train)}개")
print(f"테스트 데이터 = {len(y_test)}개")

# 모델 생성
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)
model.fit(X_train, y_train) #훈련 데이터 학습

# 예측
predictions = model.predict(X_test)

print(f"학습 정확도 = {model.score(X_train, y_train):.4f}")
print(f"테스트 정확도 = {model.score(X_test, y_test):.4f}")

# 정확도
accuracy = accuracy_score(y_test, predictions)
precision = precision_score(y_test, predictions, average="macro")
recall = recall_score(y_test, predictions, average="macro")
f1 = f1_score(y_test, predictions, average="macro")

print("<분류 평가 지표>")
print(f"정확도 : {accuracy:.4f}")
print(f"정밀도 : {precision:.4f}")
print(f"재현율 : {recall:.4f}")
print(f"F1-스코어 : {f1:.4f}")

print("<분류 보고서>")
print(classification_report(
    y_test,
    predictions,
    # labels=[0,1,2],
    target_names=dataset.target_names,
    digits=4,
    zero_division=0
))

# 차트 출력
# [1] 혼동행렬에 대한 히트맵
# [2] 특징 중요도에 대한 막대 그래프
# 서브플롯을 사용해서 하나의 화면에 출력
# cm = confusion_matrix(y_test, predictions, labels=[0,1,2])
cm = confusion_matrix(y_test, predictions)
df_cm = pd.DataFrame(
    cm,
    index=dataset.target_names,
    columns=dataset.target_names
)
print("<혼동 행렬>")
print(df_cm, "\n")

df_importance = pd.DataFrame({
    "특징": dataset.feature_names,
    "중요도": model.feature_importances_
}).sort_values("중요도", ascending=False)
print("<특징별 중요도>")
print(df_importance, "\n")

# 시각화
# - 서브플롯 생성
fig, axes = plt.subplots(1, 2, figsize=(14,6))

# - 혼동행렬 히트맵
chart = sns.heatmap(
    # cm, #numpy 배열
    df_cm, #pandas dataframe
    annot=True, fmt="d",
    cmap="Purples",
    xticklabels=dataset.target_names,
    yticklabels=dataset.target_names,
    linecolor="black", linewidth=0.5,
    cbar=True,
    ax=axes[0] #서브플롯 배치 옵션
)
chart.set_title("혼동행렬", fontsize=25)
chart.set_xlabel("예측값", fontsize=20)
chart.set_ylabel("실제값", fontsize=20)

# - 특징 중요도
chart = sns.barplot(
    data=df_importance,
    x="특징", y="중요도",
    hue="특징", palette="bright",
    legend=False,
    ax=axes[1] #서브플롯 배치 옵션
)
chart.set_title("특징 중요도", fontsize=25)
chart.set_xlabel("특징", fontsize=20)
chart.set_ylabel("중요도", fontsize=20)
# chart.set_ylim(0, df_importance["중요도"].max() * 1.2)
chart.set_ylim(0, 1)

# 전체 제목
fig.suptitle("랜덤포레스트 붓꽃 분석 결과", fontsize=30)

plt.tight_layout()
plt.show()








