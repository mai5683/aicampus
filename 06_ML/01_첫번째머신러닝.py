"""
의사결정나무를 이용한 제품 불량 판단

진행순서
1. 이미 결정된 입력값과 출력값을 준비한다. (현상 파악)
2. 학습을 위한 모델을 준비
3. 학습 진행
4. 학습에 사용하지 않은 새로운 입력을 준비
5. 예측을 시도하고 결과 확인 및 분석
"""
from sklearn.tree import DecisionTreeClassifier, export_text

# 1. 입력 데이터 [크기, 무게]
X = [
    [100, 20],
    [110, 22],
    [120, 24],
    [300, 50],
    [320, 52],
    [340, 55]
]
y = [0, 0, 0, 1, 1, 1] # 0 : 작은 제품, 1 : 큰 제품

# 2.
# model = DecisionTreeClassifier(random_state=None) #매번 다른시드
model = DecisionTreeClassifier(random_state=42)     #고정 시드

# 3.
model.fit(X, y)

# 4.
new_X = [
    [115, 23],
    [330, 53]
]
result = model.predict(new_X)

# 5
print(result)
print(export_text(model, feature_names=["무게(g)", "크기(cm)"]))







