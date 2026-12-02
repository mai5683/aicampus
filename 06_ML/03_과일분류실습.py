
import numpy as np
from sklearn.tree import DecisionTreeClassifier, export_text

# 1. 입력 데이터 [무게, 지름]
X = [
    [150, 7],
    [170, 8],
    [160, 7],
    [180, 8],
    [110, 6],
    [120, 6],
    [100, 5],
    [130, 6]
]
y = [0, 0, 0, 0, 1, 1, 1, 1]

new_X = [
    [165, 8],
    [115, 6]
]

# 2. 모델 생성 및 학습
model = DecisionTreeClassifier(random_state=42)
model.fit(X, y)

# 3. 새로운 과일 예측 및 출력
predictions = model.predict(new_X)

print("=== 제품 판별 결과 ===")
for i in range(len(predictions)):
    fruit = "사과" if predictions[i] == 0 else "오렌지"
    print(
        f"무게 : {new_X[i][0]}g, "
        f"지름 : {new_X[i][1]}cm"
        f" → {fruit}"
    )
# for i in range(len(predictions)):
#     if predictions[i] == 0:
#         print(f"무게: {new_X[i][0]}g, 지름: {new_X[i][1]}cm → 사과")
#     else:
#         print(f"무게: {new_X[i][0]}g, 지름: {new_X[i][1]}cm → 오렌지")

print("")

# 4. 학습 기준 출력
print("=== 학습으로 정해진 기준 ===")
print(export_text(model, feature_names=["weight", "diameter"]))

print("")

# 5. 학습 데이터 정확도 확인
# - 전체 데이터 중에서 올바르게 예측한 비율
accuracy = model.score(X, y)
print(f"정확도 : {accuracy * 100:.2f}%")

# 6. 추가 예측
# - 데이터가 한 개 뿐이더라도 형식은 맞춰야 한다.
extra_X = [
    [140, 7]
]
extra_predictions = model.predict(extra_X)
extra_fruit = "사과" if extra_predictions[0] == 0 else "오렌지"
print(f"무게 : 140g, 지름 : 7cm → {extra_fruit}")

# 7. 모델의 추가 정보 확인
print("클래스 순서")
print("model.classes_")             # 모델이 학습한 정답의 종류 및 순서
print("클래스별 예측 확률 추정")
print(model.predict_proba(new_X))   # 예측별 확률
print("학습한 특징 수")
print(model.n_features_in_)         # 정답의 개수
print("실제 깊이")
print(model.get_depth())            # 의사결정의 단계 수
print("잎 개수")
print(model.get_n_leaves())         # 의사결정 단계에 따른 경우의 수



