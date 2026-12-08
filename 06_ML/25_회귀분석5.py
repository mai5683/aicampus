"""
회귀분석 (Linear Regression)

정해진 종류를 예측하는 분류와 달리 연속적인 수치를 예측하는 방식(알고리즘)
분류와 목표도 다르고, 지표도 다르고, 방법도 다르다
"""
from sklearn.linear_model import LinearRegression

# 데이터 준비
# - 특징(X) : 기계 가동 시간 (H)
X = [
    [1], [2], [3], [4], [5],
    [6], [7], [8], [9], [10]
]

# - 정답(y) : 생산비용 (KRW)
y = [12, 18, 25, 29, 36, 42, 47, 53, 61, 65]

# - 질문 : 3.5시간, 7.5시간, 12시간 가동 시 예상 비용은?
new_X = [
    [3.5], [7.5], [12]
]

# 학습 및 테스트 데이터 분리 (생략)

# 모델 생성 및 학습
model = LinearRegression()
model.fit(X, y)

# 예측
predictions = model.predict(new_X)

for i in range(len(predictions)):
    print(
        f"가동시간 {new_X[i][0]} 시간 → "
        f"예상 생산 비용 : {predictions[i]:.2f} 만원"
    )

# 결과 분석
# - 선형 회귀에서는 직선이 어떤 모양인지를 알아야 한다
# - 직선이 어떤 모양인지는 가중치(기울기)와 편향(절편)으로 알 수 있다
# - 기울기(coef_) : 가동시간이 1시간 늘어날 때마다 증가하는 비용(변동비)
# - 절편(intercept_) : 가동시간이 0시간일 때 기본 비용(고정비)
print("<회귀선 정보>")
print(f"가중치(기울기) = {model.coef_[0]:.2f}")
print(f"편향(절편) = {model.intercept_:.2f}")








