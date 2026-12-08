"""
# 머신러닝 가벼운 연습 : 택시 주행 거리에 따른 요금 예측 (Linear Regression)

파일명 : `26_선형회귀실습.py`

25번에서 배운 LinearRegression의 기본 흐름(학습 -> 예측 -> 기울기·절편 확인)을 택시 주행 거리(km)와 요금(원) 데이터로 가볍게 연습해 보세요.

[데이터]
- X : 택시 주행 거리 (km)
- y : 택시 요금 (원)

[요구사항]
1. LinearRegression 모델을 생성하고 X, y로 학습시키세요. (학습/테스트 분리 생략)
2. 아래 new_X(2.5km, 6.5km, 15km)의 예상 택시 요금을 예측해 출력하세요.
3. 학습된 회귀선의 기울기(coef_[0])와 절편(intercept_)을 소수점 둘째 자리까지 출력하세요.
4. 기울기와 절편이 택시 요금에서 각각 무엇을 의미하는지 코드 아래에 주석으로 적어 보세요.
5. (보너스) 직접 계산한 `기울기 * 15 + 절편` 값이 `model.predict([[15]])` 결과와 같은지 확인해 보세요.
"""

from sklearn.linear_model import LinearRegression

# 특징(X) : 주행 거리 (km) — 2차원 리스트 유지
X = [
    [1], [2], [3], [4], [5],
    [6], [7], [8], [9], [10]
]

# 정답(y) : 택시 요금 (원)
y = [5200, 6300, 7600, 8800, 10100, 11200, 12500, 13700, 14900, 16200]

# 예측할 새로운 주행 거리 (2.5km, 6.5km, 15km)
new_X = [
    [2.5], [6.5], [15]
]

# 아래에 코드를 작성하세요.
model = LinearRegression()
model.fit(X, y)

predictions = model.predict(new_X)
for i in range(len(predictions)):
    print(
        f"주행 거리 {new_X[i][0]} km → "
        f"예상 요금 {predictions[i]:.0f} 원"
    )

# 정보 확인
w = model.coef_[0] # 가중치(weight) = 기울기
b = model.intercept_ # 편향(bias) = 절편

print("<회귀선 정보>")
print(f"가중치 = {w:.2f} 원/km") # 거리요금
print(f"편향 = {b:.2f} 원") # 기본요금

# 회귀선과 예측결과의 일치여부 판정
y_15km = w * 15 + b
print(f"수동 계산 결과 : {y_15km}원")
y_15km = model.predict([[15]])
print(f"자동 계산 결과 : {y_15km[0]}원")





