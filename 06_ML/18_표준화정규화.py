"""
데이터 표준화와 정규화

KNN처럼 단위에 민감한 방식의 모델의 성능을 올리기 위해 같은 수치로 맞춰야 합니다
단위를 조정해서 이 작업을 수행하게 됩니다.

1. 표준화
- 각 열의 평균을 `0` , 표준편차를 `1`로 맞추는 작업
- 공식 : (원래값 - 평균) / 표준편차
- StandardScaler라는 도구를 사용하여 처리
- 평균보다 작으면 음수, 크면 양수로 변함
- 이상치(유독 크거나 작은값)의 영향을 덜 받아 머신러닝에서 가장 사랑하는 전처리 방법 중 하나

2. 정규화
- 모든 데이터를 0에서 1 사이에 몰아놓는 작업 (=비율로 변환)
- MinMaxScaler라는 도구를 사용하여 처리
"""

# 동일한 펭귄 데이터로 표준화를 수행하기 전/후를 비교

import seaborn as sns
import pandas as pd
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

# 데이터 준비
feature_columns = [
    "bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"
]
dataset = sns.load_dataset("penguins")[feature_columns + ["species"]].dropna()

X = dataset[feature_columns]    #특징
y = dataset["species"]          #정답

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
# print(X_train)
# print(type(X_train))

# 표준화 전 KNN 모델 준비(기존에 풀던 방식)
model_before = KNeighborsClassifier(n_neighbors=5)
model_before.fit(X_train, y_train)
acc_before = model_before.score(X_test, y_test) * 100 # 표준화 전 정확도(%)

print("<표준화 전 상황에서의 평균과 표준편차>")
# print(X_test.mean())
# print(X_test.std())
print(X_test.agg(["mean", "std"])) #집계함수 묶음처리

# 표준화 작업
scaler = StandardScaler() # 전처리 도구

# (학습 데이터 변환) 별도 설정이 없으면 numpy array가 나옴
scaler.set_output(transform="pandas") #이걸 해야 결과 형태가 동일해짐
X_train_scaled = scaler.fit_transform(X_train)
# print(X_train_scaled)
# print(type(X_train_scaled))

X_test_scaled = scaler.transform(X_test)
# print(X_test_scaled)
# print(type(X_test_scaled))

print("<표준화 후 상황에서의 평균과 표준편차>")
# print(X_test_scaled.mean())
# print(X_test_scaled.std())
print(X_test_scaled.agg(["mean", "std"])) #집계함수 묶음처리

# 표준화 후 KNN 모델 준비
model_after = KNeighborsClassifier(n_neighbors=5)
model_after.fit(X_train_scaled, y_train)
acc_after = model_after.score(X_test_scaled, y_test) * 100

# 표준화 전후의 정확도 차이를 비교
print(f"정확도(전) = {acc_before:.2f} %")
print(f"정확도(후) = {acc_after:.2f} %")

# 표준화된 데이터로 학습한 모델(model_after)에 신규 예측을 수행

# - 신규 데이터 준비
new_X = pd.DataFrame([
    [39.5, 18.2, 190, 3750],
    [49.2, 18.5, 195, 3800],
    [47.8, 15.1, 215, 5000]
], columns=feature_columns)

# prediction = model_after.predict(new_X)  # 멸망의 시작 (학습은 표준화해놓고 테스트는 원본으로?)
new_X_scaled = scaler.transform(new_X)
predictions = model_after.predict(new_X_scaled)  # 제대로 된 예측 (학습과 예측 모두 표준화)

# 표준화된 데이터로 근접한 데이터 정보 출력
distances, indexes = model_after.kneighbors(new_X_scaled)

print("<신규 예측 결과>")
for i in range(len(predictions)):
    features = new_X_scaled.iloc[i].tolist()    # 입력특징
    predict = predictions[i]              # 예측
    print(f"{features} → {predict}")

    for k in range(model_after.n_neighbors):
        distance = distances[i, k]
        index = indexes[i, k]
        answer = y_train.iloc[index]
        print(
            f"    → "
            f"거리 : {distance:.2f}, "
            f"인덱스 : {index}, "
            f"품종 : {answer}"
        )





