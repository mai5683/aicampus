"""
KNN 분류 (K-최근접 이웃 방식)

의사결정나무 계열 말고 다른 방식의 알고리즘을 살펴보자.
사이킷런은 알고리즘이 바뀌어도 주요 명령은 동일하다.

<방식>
새로운 데이터가 들어왔을 떄, 학습 데이터 중에서 가장 근접한 N개의 이웃을 찾아 다수결로 결정
Depth가 중요한 나무게열과 달리, 이웃 수(K)를 중요하게 취급한다.
"""
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

# 데이터 준비 - 특징 : [무게(g), 지름(cm)]
X = [
    [150, 7], [170, 8], [160, 7], [180, 8],
    [155, 7], [175, 8], [165, 7], [185, 9],
    [145, 7], [155, 8], [140, 6], [170, 7],
    [115, 6], [150, 7], [160, 8], [135, 7]
]

# 정답 : 0 = 사과 (앞 8개), 1 = 오렌지 (뒤 8개)
y = [
    0, 0, 0, 0,
    0, 0, 0, 0,
    1, 1, 1, 1,
    1, 1, 1, 1
]

# 모델 생성 (KNN 모델 생성)
# model = DecisionTreeClassifier()
# model = RandomForestClassifier(random_state=42, n_estimators=100)
# model = KNeighborsClassifier(n_neighbors=5)

# 거리에 가중치 부여 (uniform=균일, distance=거리, 내가 직접 기준을 생성할 수도 있음)
model = KNeighborsClassifier(n_neighbors=5, weights="distance")

# 학습
model.fit(X, y)  # 테스트 분리 없이 그냥 학습 (분리도 가능)

# 예측
new_X = [
    [165, 8],
    [120, 6],
    [150, 7]    # 애매한 값
]
prediction = model.predict(new_X)

# (중요) model.kneighbors()를 사용해서 각 예측마다 가장 가까웠던 이웃의 정보를 확인
distances, indices = model.kneighbors(new_X)
print(distances)
# print(type(distances))
print(indices)
# print(type(indices))

print(model.classes_)   # 모델에 설정된 클래스 순서 (동점이면 앞 순서로 결정)

print("<예측 결과>")
for i in range(len(prediction)):
    a = new_X[i]
    b = "사과" if prediction[i] == 0 else "오렌지"
    print(f"{a}에 대한 예측 : {b}")

    # for k in range(모델에 설정된 n_neighbors 값):
    for k in range(model.n_neighbors):
        idx = indices[i,k]  # X, y에서의 위치
        fruit = "사과" if y[idx] == 0 else "오렌지"
        print(f"    → 거리 : {distances[i,k]:.2f}, 인덱스 : {indices[i,k]:.2f}, {fruit}")






