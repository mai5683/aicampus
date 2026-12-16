"""
시뮬레이션 45번을 수동 코드로 작성

주제 : 커피 1잔 가격 맞추기

문제 : 커피 3잔을 사서 12000원이 나왔습니다. 한 잔의 가격은 얼마일까요?

<진행순서>
1. 일단 아무 가격이나 찍는다.      (예측)
2. 얼마나 틀렸는지 본다.          (오차)
3. 조금씩 고친다.                (수정)
→ 맞힐 때까지 반복하거나 일정 횟수만큼 반복한다.

"""

# 모델 없이 수작업으로 진행

cups = 3                # 잔 수
answer = 12000          # 낸 돈 (정답)
price = 1000            # 처음 예측한 한 잔 가격 (찍음)
learning_rate = 0.1     # 오차를 반영하여 예측을 개선할 비율 (10%) → 비율 변경 가능

# 일정 오차 이내로 접근하면 종료시키기

# error = float("inf")        # 오차를 무한대라고 생각하고 줄여 나가자.
# while error >= 1:
#     pred = cups * price  # 예상 금액
#     error = answer - pred  # 오차 계산
#     price += error * learning_rate  # 가격 조정
#     print(f"오차 = {error:,.4f}원, 조정된 가격 = {price:,.0f}원")

count = 0
while True:
    pred = cups * price                 # 예상 금액
    error = answer - pred               # 오차 계산
    if error < 1:
        break
    price += error * learning_rate      # 가격 조정
    print(f"오차 = {error:,.4f}원, 조정된 가격 = {price:,.0f}원")
    count += 1

print(f"학습 횟수 = {count}번")



