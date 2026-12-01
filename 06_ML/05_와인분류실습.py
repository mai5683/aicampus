"""
scikit-learn wine 세트를 다운로드받아 학습 진행 후 예측 수행 및 모델 분석

사용할 함수 : load_wine
"""
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

# 데이터 불러오기
wine = load_wine()
X = wine.data
y = wine.target

# 데이터셋 기본 정보 출력
print("<데이터셋 정보 출력>")
print(f"전체 데이터 수 = {len(X)}개")
# print(f"분류 특징 = {wine.feature_names}")
print(f"분류 특징 수 = {len(wine.feature_names)} 종류")
print(f"분류 정답 수 = {len(wine.target_names)} 종류")
for name in wine.target_names:
    print(f" → {name}")

# 학습과 테스트용 데이터셋 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.25,     #테스트 비율 25%
    random_state=42,    #테스트 위해 시드 고정
    stratify=y,         #균일한 분배
)

print(f"학습 데이터 수 = {len(X_train)} 개")
print(f"테스트 데이터 수 = {len(X_test)} 개")

# 모델 생성 및 학습
# model = DecisionTreeClassifier(random_state=42)
model = DecisionTreeClassifier(random_state=42, max_depth=3)
model.fit(X_train, y_train)

# 정확도 확인
train_score = model.score(X_train, y_train)
test_score = model.score(X_test, y_test)
print(f"학습 정확도 = {train_score * 100:.2f} %")
print(f"테스트 정확도 = {test_score * 100:.2f} %")

# 예측
predictions = model.predict(X_test)
count = 0
for i in range(len(predictions)):
    # print(f"실제 : {y_test[i]} , 예측 : {predictions[i]}")
    predict = wine.target_names[ predictions[i] ]
    real = wine.target_names[ y_test[i] ]
    result = "" if predict == real else "(오답)"
    print(f"실제 : {real} , 예측 : {predict} {result}")
    if predict != real:
        count += 1

print(f"예측이 틀린 횟수 = {count} 회")
correct_ratio = (len(predictions) - count) / len(predictions) * 100
print(f"예측 정확도 = {correct_ratio:.2f} %")

# 모델 정보 분석
print(export_text(model, feature_names=wine.feature_names))

print(f"의사결정나무 깊이 = {model.get_depth()}")
print(f"의사결정나무 잎 개수 = {model.get_n_leaves()}")






