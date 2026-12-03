"""
랜덤 포레스트 (Random Forest)

의사결정나무 여러개를 결합하여 예측하는 머신러닝 알고리즘이다.
이렇게 모델 여러개를 결합해서 사용하는 기법을 "앙상블 학습(Ensemble Learning)"이라 한다.

<기존>
데이터 ------> 의사결정나무 ------> 최종 예측

<랜덤포레스트>

데이터 ------> 의사결정나무 1 ------> 정상 ------> 투표결과 (정상2/불량1) ------> 정상
      ------> 의사결정나무 2 ------> 불량
      ------> 의사결정나무 3 ------> 정상
"""
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, classification_report
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# 유방암 진단 데이터 사용
dataset = load_breast_cancer()
X = dataset.data
y = dataset.target

# 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 모델 생성
# model = DecisionTreeClassifier(...)
model = RandomForestClassifier(
    n_estimators=100,   # 생성할 의사결정나무 개수 (기본값 : 100)
    random_state=42,    # 재현을 위한 시드 고정 (의사결정나무와 동일)
)

# 학습
model.fit(X_train, y_train)

# 성능 평가
print("<스코어 확인>")
print(f"학습 정확도 = {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 = {model.score(X_test, y_test) * 100:.2f} %")
print()

# 테스트 데이터로 예측
predictions = model.predict(X_test)

cm = confusion_matrix(y_test, predictions)
# print(cm)
df_cm = pd.DataFrame(
    cm,
    index=dataset.target_names,
    columns=dataset.target_names
)
print(df_cm)
print()

print(classification_report(
    y_test, predictions,
    labels=[0, 1],
    target_names=dataset.target_names,
    digits=4,
    zero_division=0
))

# 나무를 나눌 때 (분기) 어떤 특징을 가장 중요하게 사용했는가?
df_importance = pd.DataFrame({
    "특징": dataset.feature_names,
    "중요도": model.feature_importances_
}).sort_values("중요도", ascending=False)

print("<특징 중요도(DataFrame)>")
print(df_importance.head(), "\n")

series_importance = pd.Series(
    model.feature_importances_,
    index=dataset.feature_names
).sort_values(ascending=False)

print("<특징 중요도(Series)>")
print(series_importance.head(), "\n")



