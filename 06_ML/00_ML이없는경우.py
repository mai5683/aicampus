"""
프로그램에서 사람들이 하고 싶어하는 작업은 크게 두 가지로 나눠진다.
1. 분류(classfication) - 주어진 선택지 중에서 고르는 것
2. 회귀(regression) - 연속적인 수치형 데이터의 예측
"""


X = [
    [150, 15],   # 150g, 15cm
    [145, 15.1], # 145g, 15.1cm
    [120, 11]    # 120g, 11cm
]

# 위 사과를 양품(1)과 불량(0)으로 구분하십시오.
# - 기준을 반드시 알아야 함.
# - 기준이 135g 이상, 14cm 이상이어야 판매 가능한 양품이라면
result = []

for weight, size in X:
    if weight >= 135 and size >= 14:
        result.append(1)
    else:
        result.append(0)

print("판정결과", result)