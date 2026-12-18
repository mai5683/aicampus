"""
역전파(Backpropagation)

손실을 기반으로 가중치와 편향을 갱신할 수 있도록 계산하는 알고리즘

제공된 시뮬레이션 52번을 코드로 수동 구현해서 확인
"""

# 데이터 준비
stops = 2       # 2개의 정류장을 지나가는데 (X)
duration = 8    # 8분 걸렸어요. (y)

weight = 1.0    # 가중치 초기값 (랜덤)
bias = 0.0      # 편향 초기값 (랜덤)

# [1] ~ [4] 를 여러 번 반복
for count in range(1, 11):
    print("─" * 30)
    print(f"{count} 회차")

    # [1] 순전파
    # 가중치와 편향으로 예측,  y' = X * weight + bias
    prediction = stops * weight + bias

    # [2] 손실 계산
    error = prediction - duration  # 예측 - 실제
    loss = error ** 2

    print(f"예측 = {prediction}분, 오차 = {error}, 손실 = {loss}")

    # (Q) weight와 bias 중 누가 더 많은 시간 변화를 일으키는가?
    # (A) 각각을 1씩 늘려서 예측시간의 차이를 확인해보니 weight가 bias보다 2배 더 많은 변화를 일으킨다.
    print(f"weight를 1 늘리면 {prediction}분 → {stops * (weight + 1) + bias}분")
    print(f"bias를 1 늘리면 {prediction}분 → {stops * weight + (bias + 1)}분")

    # [3] 역전파
    # 역전파를 위한 예상시간의 변화율(기울기)을 구한다.
    # = 시간이 0.01 늘어나면 손실이 얼마나 늘어나는지를 계산
    gradient = 2 * error  # 정확한 계산은 아니지만 0.0001 정도 차이로 맞기 때문에 사용
    print(f"역전파를 위해 계산한 변화량 = {gradient}")

    # [4] 경사하강
    # 가중치와 편향을 갱신시킨다.
    gradient_weight = gradient * stops  # 정류장 수만큼 변화량이 증가한다.
    gradient_bias = gradient * 1  # 편향은 변화량이 일정하다.

    # 제공되는 학습률에 따라 계산된 gradient들을 가중치와 편향에 반영 (경사하강법처럼 방향이 반대)
    learning_rate = 0.05
    weight -= gradient_weight * learning_rate
    bias -= gradient_bias * learning_rate
    print(f"변경된 가중치 = {weight:.2f}")
    print(f"변경된 편향 = {bias:.2f}")


