"""
02번 예제에서 진행했던 Keras 기반 집값회귀를 PyTorch로 동일하게 구현

[Why PyTorch?]
1. 최신 모델은 대부분 PyTorch로 출시됩니다. (YOLO, SAM, Stable Diffusion 등) <-- 가장 큰 이유
2. 학습 방법을 마음대로 바꿀 수 있습니다. (예 : 불량을 놓치면 벌점 x5)
3. Windows에서 NVIDIA GPU를 쉬운 설정으로 사용할 수 있습니다.

[install]
CPU용 설치 (GPU용은 설치방법이 다름)

python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
"""

import torch
# from torch import nn
import torch.nn as nn

# 데이터(X)와 정답(y) 준비
# (참고) pytorch에서는 numpy가 아니라 torch.tensor()를 사용, 명령은 95% 이상 유사
# (주의) pytorch에서는 정답도 2차원이어야 함
# houses = np.array([...], dtype=np.float32) # Keras 코드
# houses = torch.tensor([...], dtype=torch.float32) # PyTorch 코드
houses = torch.tensor([
    [20, 0.5, 7], # 20m² 크기에 역에서 0.5km 떨어진 집은 7천만원입니다
    [20, 1.5, 6],
    [20, 2.5, 5],
    [30, 0.5, 9],
    [30, 1.5, 8],
    [30, 2.5, 7],
    [40, 0.5, 11],
    [40, 1.5, 10],
    [40, 2.5, 9],
], dtype=torch.float32) # PyTorch 코드

X = houses[:, :-1] # 마지막 칸 빼고 전부
# y = houses[:, -1] # 마지막 칸만 (이러면 1차원이라 정상적인 진행이 안됨)
# y = houses[:, -1].reshape(-1, 1) # 차원을 reshape으로 맞춤
y = houses[:, -1:] # 한 칸만 꺼내는 코드가 아니므로 차원이 유지됨 (권장)
# print("X의 모양", X.shape)
# print("y의 모양", y.shape)
print("X의 모양", tuple(X.shape)) # 기존 형태대로 출력을 원한다면
print("y의 모양", tuple(y.shape)) # 기존 형태대로 출력을 원한다면

# 시드 고정
# tf.keras.utils.set_random_seed(42) # Keras 코드
torch.manual_seed(42) # PyTorch 코드

# 모델 설계

# <Keras 코드 - 한 층씩 배치하는 형태>
# model = tf.keras.Sequential([
#     tf.keras.Input(shape=(2,)), # 입력층
#     tf.keras.layers.Dense(1),   # 출력층
# ])

# <PyTorch 코드 - 흐름을 생성>
# 숫자 2개를 받아서 1개를 내보내는 선형 흐름 생성
# model = torch.nn.Linear(2, 1) # 풀네임
model = nn.Linear(2, 1) # 별칭으로 줄여서

# 모델의 학습 방법을 설정

# <Keras 코드 - 전용 명령에 옵션으로 방법을 설정>
# model.compile(
#     optimizer=tf.keras.optimizers.Adam(learning_rate=0.01), # 최적화 도구의 종류
#     loss="mse", # MSE(Mean Squared Error)를 최적으로 만들도록 지시
# )

# <PyTorch 코드 - 직접 객체들을 생성>
criterion = nn.MSELoss() # 벌점 계산 도구 (다른것을 사용할 수 있음)
optimizer = torch.optim.Adam(model.parameters(), lr=0.01) # 가중치 수정 도구

# 반복 학습

# <Keras 코드 - 한 줄로 스마트하게 끝내려고 노력>
# history = model.fit(
#     X, y, epochs=2000, batch_size=9, verbose=1
# )

# <PyTorch 코드 - 한땀한땀 정성스럽게 구현>
loss_list = [] # history 대신 사용할 리스트 (직접 담아야함)

for epoch in range(1, 2001): # 2000번 반복
    optimizer.zero_grad()           # 지난 회차의 기울기 계산을 제거 (안 지우면 계속 쌓임)
    pred = model(X)                 # 예측하기
    # print("pred", pred.detach())    # 기울기(grad_fn) 정보 빼고 예측값만 꺼내는 명령
    loss = criterion(pred, y)       # 벌점(손실) 계산하기 (예측-정답)
    # print("loss", loss.detach())      # 기울기(grad_fn) 정보 빼고 손실값만 꺼내는 명령
    # print("loss", loss.item())      # 값만 꺼내는 명령
    loss.backward()                 # 역전파 (계산은 자동으로 함)
    optimizer.step()                # 경사하강 (계산은 자동으로 함)

    loss_list.append(loss.item())   # 손실 정보 기록

print("학습 완료")


# 모델 학습 결과(가중치, 편향) 확인

# <Keras 코드>
# weights, bias = model.layers[0].get_weights()
# print(f"면적 가중치 w1 = {weights[0, 0]:.4f}")
# print(f"거리 가중치 w2 = {weights[1, 0]:.4f}")
# print(f"편향 b = {bias[0]:.4f}")

# <PyTorch 코드>
print(f"면적 가중치 w1 = {model.weight[0, 0].item():.4f}")
print(f"거리 가중치 w2 = {model.weight[0, 1].item():.4f}")
print(f"편향 b = {model.bias[0].item():.4f}")


# 모델 저장
from pathlib import Path
model_folder = Path(__file__).resolve().parent / "models"
model_folder.mkdir(exist_ok=True)

# <Keras 코드>
# model_path = model_folder / "02_house.keras"
# model.save(model_path)

# <PyTorch 코드>
# - model을 통째로 저장하지 않고 가중치와 편향에 대한 정보만 저장
# print("<state_dict 정보>")
# print(model.state_dict())

model_path = model_folder / "15_house.pt"
torch.save(model.state_dict(), model_path)


# 신규 데이터 예측
# new_X = np.array([[25, 1.0], [35, 2.0]], dtype=np.float32) # Keras
new_X = torch.tensor([
    [25, 1.0],
    [35, 2.0]
], dtype=torch.float32)

# preds = model.predict(new_X, verbose=0) # Keras
# preds = model(new_X) # PyTorch ( 불필요한 기울기 계산까지 준비.. 학습때처럼 )

with torch.no_grad(): # 일시적으로 기울기와 관련된 처리를 하지 않는 영역을 생성
    preds = model(new_X) # 예측 수행

print(preds)

print("<예측 결과>")
print(f"25m², 1.0km 집의 예상 가격 = {preds[0].item():.2f} (천만원)")
print(f"35m², 2.0km 집의 예상 가격 = {preds[1].item():.2f} (천만원)")








