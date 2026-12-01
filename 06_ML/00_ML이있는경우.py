"""
ML을 위한 준비

사이킷런(scikit learn) 설치 후 프로그램을 실행

설치 명령
- pip install scikit-learn
- python -m pip install scikit-learn
"""
from sklearn.tree import DecisionTreeClassifier, export_text

# 이제 기준이 아니라 사례를 알려준다.
X = [
    [150, 15],   # 150g, 15cm
    [145, 15.1], # 145g, 15.1cm
    [120, 11]    # 120g, 11cm
]

y = [1, 1, 0]

# 학습을 위한 모델을 생성 (의사결정나무)
model = DecisionTreeClassifier(random_state=42)

# 학습 (X : 데이터, y : 정답)
model.fit(X, y)

# 예측
result = model.predict(
    [
        [148, 14.9],  # 148g, 14.9cm
        [118, 10.5]   # 118g, 10.5cm
    ]
)

print(result)

# 그래서 얼마로 나눴는가?
print(export_text(model, feature_names=["weight", "size"]))


