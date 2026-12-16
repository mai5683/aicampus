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
from sklearn.neural_network import MLPRegressor

# 모델(MLPRegressor)을 사용하여 동일한 예측을 수행
# - MLPRegressor는 신경망 회귀 모델
# - 숫자를 예측하면 Regressor, 종류를 맞히면 Classfier가 붙는다.

# 데이터 준비 (X: 커피 잔 수, y: 가격)
X = [[1], [2], [3]]
y = [4000, 8000, 12000]

# 모델 만들고 학습하기
model = MLPRegressor(
    random_state=42,            # 첫 랜덤으로 찍을 때 사용할 시드
    learning_rate_init=0.1,     # 학습률
    max_iter=1000,              # 최대 반복 횟수
    solver="sgd",               # 학습 알고리즘 (천천히 조금씩 고쳐나가라.)
    momentum=0,                 # 관성은 무시하고 최저점 찾으면 끝내라.
    hidden_layer_sizes=(),      # 히든레이어(은닉층) 없음
)
model.fit(X, y)         # 수동으로 하던 예측을 한 번에 클리어

# 모델의 학습 결과 확인 → 가중치(weight)
print("<모델의 학습 결과>")
print(f"가중치 = {model.coefs_}")
print(f"편향 = {model.intercepts_}")
print(f"반복횟수 = {model.n_iter_}")






