"""
사이킷런 모델에게 해줘! 라고 부탁하기
"""
from sklearn.neural_network import MLPClassifier

# 데이터 준비
# [힘, 스피드]
X = [
    [0.7, 0.4], [0.8, 0.3], [0.9, 0.2], [0.6, 0.3], [0.8, 0.5], [0.7, 0.2],   # 성공한 던지기
    [0.2, 0.9], [0.1, 0.2], [0.3, 0.8], [0.2, 0.4], [0.4, 0.9], [0.3, 0.6],   # 실패한 던지기
]
y = [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0]   # 정답 (1: 성공, 0: 실패)

# 모델 생성 및 학습
model = MLPClassifier(
    random_state=42,            # 첫 랜덤으로 찍을 때 사용할 시드
    learning_rate_init=0.1,     # 학습률
    max_iter=1000,              # 최대 반복 횟수
    activation="logistic",      # 심사위원 점수를 0~1로 바꿔서 계산 (=시그모이드 써라.)
    hidden_layer_sizes=(3,),           # 심사위원(뉴런) 3명
    # hidden_layer_sizes=(8, 4),       # 심사위원(뉴런) 1차=8명, 2차=4명
    # hidden_layer_sizes=(16, 8, 4),   # 심사위원(뉴런) 1차=16명, 2차=8명, 3차=4명
)
model.fit(X, y)     # 학습 데이터 분리 없이 그냥 진행

print("<학습 결과>")
print(f"반복 횟수 : {model.n_iter_}번")

new_X = [
    [0.7, 0.4],
    [0.2, 0.9],
    [0.9, 0.2],
]

scores = model.predict_proba(new_X)[:, 1]
preds = model.predict(new_X)

print(scores)
print(preds)




