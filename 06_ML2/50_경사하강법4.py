"""
모델을 이용하여 앞에서 수동으로 한 가중치 조정을 처리하고 확인
"""
from sklearn.neural_network import MLPClassifier

# 데이터 준비 [구름 양, 습도]
X = [
    [0.9, 0.8], [0.8, 0.9], [0.7, 0.8], [0.8, 0.6], [0.6, 0.9], [0.9, 0.7],   # 비가 온 날
    [0.2, 0.3], [0.4, 0.2], [0.3, 0.5], [0.1, 0.4], [0.5, 0.3], [0.4, 0.4],   # 비가 안 온 날
]
y = [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0]   # 정답 (1: 비 옴, 0: 비 안 옴)

# 모델 만들고 학습하기
model = MLPClassifier(
    random_state=42,
    learning_rate_init=0.1,
    max_iter=3000,
    activation="logistic",
    # hidden_layer_sizes=(3,),
    hidden_layer_sizes=(8, 4),
    # tol=0,       # 조기 수렴 처리 금지 (Tolerance, 공차)
    # alpha=0,     # 가중치 크기 벌점(L2 규제) 끄기
)
model.fit(X, y)

print("<학습 결과>")
print(f"반복 횟수 = {model.n_iter_}회")
print(f"손실 개수 = {len(model.loss_curve_)}개")
print()

count = 1
for loss in model.loss_curve_:
    print(f"{count}회차 → {loss:.2f}")
    count += 1
print("<가중치>")
print(model.coefs_)
print()

print("<편향>")
print(model.intercepts_)




