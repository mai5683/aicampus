"""
학습 데이터와 테스트 데이터의 분리 (Train-Test Split)

싸이킷런(scikit-learn)에 기본으로 내장된 붓꽃(iris) 데이터 활용
학습을 시키고 예측을 시킬 예정
"""
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

# 1. 데이터셋 불러오기
# - 딕셔너리와 유시한 Bunch 형태를 반환
iris = load_iris()
# print(iris)
# print(type(iris))

# - 데이터를 X(입력), y(출력)으로 분리
X = iris.data
y = iris.target

print(f"전체 데이터 수 = {len(X)}") # 품종별 50개씩 총 150개
print(f"특징 이름 = {iris.feature_names}")
print(f"분류 대상 = {iris.target_names}")

# 주어진 데이터를 다 학습시키는게 맞을까?
# - 다 학습시키는 것보다 일정비율을 빼서 테스트시키는것이 더 효과적
# - 직접 하는것이 아니라 사이킷런에서 제공되는 명령을 사용
# - train_test_split()

# 2. 학습용 80%, 테스트용 20%로 데이터를 분리
X_train, X_test, y_train, y_test = train_test_split(
    X,              # 분리할 입력 데이터
    y,                    # 분리할 정답 데이터
    test_size=0.2,        # 테스트로 사용할 데이터 비율
    random_state=42,      # 재현성을 높이기 위한 안전장치
    stratify=y,           # y 데이터를 균일하게 분배 (쏠림 방지)
    # shuffle=True,       # 데이터를 분리 전 섞을건가? (기본값 True)
)

# 정상적으로 잘렸는지 확인 (학습용 - 120개, 테스트용 - 30개이길 기대)
print(f"학습 데이터 수 = {len(X_train)}")
print(f"테스트 데이터 수 = {len(X_test)}")

# 3. 모델 생성
# model = DecisionTreeClassifier(random_state=42)
model = DecisionTreeClassifier(random_state=42, max_depth=3)         # max_depth : 해당 지하층까지만 뿌리를 뻗어라.
# model = DecisionTreeClassifier(random_state=42, max_leaf_nodes=6)  # max_leaf_nodes : 해당 숫자만큼만 잎을 펼쳐라.
#                                                                               → 보통 max_depth 를 더 많이 사용한다.

# 4. 학습 데이터로 학습
# - 테스트용이나 분리 전 데이터를 넣지 않도록 주의하세요!
model.fit(X_train, y_train)

# 5. 정확도 측정 (학습용, 테스트용)
# - 학습용 데이터 정확도는 모의고사 성적과 같다
# - 테스트용 데이터 정확도는 실전 수능 성적과 같다
# - 모의고사는 잘 봤는데 실전수능을 못 보는 현상 = 과적합(overfitting)
train_score = model.score(X_train, y_train)
print(f"학습 정확도 = {train_score * 100:.2f}%")

test_score = model.score(X_test, y_test)
print(f"테스트 정확도 = {test_score * 100:.2f}%") # 모델의 진짜 성능

# 6. 결과 예측
predictions = model.predict(X_test)

print("<예측 결과 비교>")
for i in range(len(predictions)):
    # print(f"예측 = {predictions[i]}, 실제 = {y_test[i]}")
    predict = iris.target_names[ predictions[i] ]       #예측숫자(0,1,2)에 대한 실제 이름
    answer = iris.target_names[ y_test[i] ]             #정답(0,1,2)에 대한 실제 이름
    # is_correct = "O" if predictions[i] == y_test[i] else "X"
    is_correct = "O" if predict == answer else "X"
    print(f"예측 = {predict:12}, 실제 = {answer:12} → {is_correct}")

# 7. 모델 정보 확인
print("<모델의 기준 정보 확인>")
print(export_text(model, feature_names=iris.feature_names))

print("클래스 순서")
print(model.classes_)                   # 모델이 학습한 정답의 종류 및 순서
print("클래스별 예측 확률 추정")
print(model.predict_proba(X_test))      # 예측별 확률
print("학습한 특징 수")
print(model.n_features_in_)             # 정답의 개수
print("실제 깊이")
print(model.get_depth())                # 의사결정의 단계 수
print("잎 개수")
print(model.get_n_leaves())             # 의사결정 단계에 따른 경우의 수


