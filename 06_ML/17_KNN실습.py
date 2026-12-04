"""
# 머신러닝 실습 : KNN (펭귄 품종 분류)

파일명 : 17_KNN실습.py

Seaborn에서 제공하는 penguins 데이터셋을 이용하여
KNN(K-Nearest Neighbors) 모델을 학습시키고
펭귄의 품종을 분류하는 프로그램을 작성하시오.

## [데이터 특징]
- bill_length_mm    : 부리 길이(mm)
- bill_depth_mm     : 부리 깊이(mm)
- flipper_length_mm : 날개 길이(mm)
- body_mass_g       : 몸무게(g)
- species           : 펭귄 품종(Adelie, Chinstrap, Gentoo)

## [요구사항]

1. Seaborn의 penguins 데이터셋을 불러오시오.

2. 학습에 사용할 4개의 특징과 정답 컬럼을 선택하고
   결측치가 포함된 행을 제거하시오.

3. 다음 데이터 정보를 출력하시오.
   - 전체 데이터 개수
   - 특징의 개수
   - 분류 대상 품종
   - 품종별 데이터 개수

4. 데이터를 특징(X)과 정답(y)으로 분리하시오.

5. 학습용 데이터와 테스트용 데이터로 분리하시오.
   - 테스트 데이터 비율 : 20%
   - random_state : 42
   - stratify 옵션 사용

6. KNN 모델을 생성하고 학습시키시오.
   - n_neighbors : 5
   - weights : uniform

7. 테스트 데이터를 예측하고 다음 성능 지표를 출력하시오.
   - 학습 정확도
   - 테스트 정확도
   - 정밀도(macro)
   - 재현율(macro)
   - F1 스코어(macro)
   - 분류 분석 리포트(classification_report)

8. 혼동행렬을 Seaborn 히트맵으로 시각화하시오.
   - 제목 : 펭귄 품종 분류 혼동행렬
   - X축 : 예측 품종
   - Y축 : 실제 품종
   - 각 셀에 데이터 개수 표시

9. 다음 측정 정보를 가진 새로운 펭귄의 품종을 예측하시오.

   부리 길이    부리 깊이    날개 길이    몸무게
      39.5         18.2         190       3750
      49.2         18.5         195       3800
      47.8         15.1         215       5000

10. 새로운 펭귄을 예측할 때 사용된 이웃 정보를 출력하시오.
    - 이웃의 인덱스
    - 이웃과의 거리
    - 이웃의 실제 품종

## [주의사항]

- 데이터 표준화 및 정규화는 적용하지 않는다.
- 정확도는 백분율로 변환하여 소수점 둘째 자리까지 출력한다.
- 정밀도, 재현율, F1 스코어는 소수점 넷째 자리까지 출력한다.
- 이웃과의 거리는 소수점 둘째 자리까지 출력한다.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae Taom",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.2,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.figsize": (7, 6),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# pd.set_option("display.max_rows", None) # 모든 행 출력
pd.set_option("display.max_columns", None) # 모든 열 출력
pd.set_option("display.max_colwidth", None) # 긴 문자열 중간 생략 방지
pd.set_option("display.width", None) # 출력 너비 자동 설정

# 1. Seaborn의 penguins 데이터셋을 불러오시오.
df = sns.load_dataset("penguins")
# print(df, "\n")

# 2. 학습에 사용할 4개의 특징과 정답 컬럼을 선택하고
#    결측치가 포함된 행을 제거하시오.
feature_columns = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]
df = df[feature_columns + ["species"]]
df = df.dropna()
# print(df, "\n")

# 3. 다음 데이터 정보를 출력하시오.
#    - 전체 데이터 개수
#    - 특징의 개수
#    - 분류 대상 품종
#    - 품종별 데이터 개수
print("전체 데이터 수", len(df))
print("특징 수", len(feature_columns))
print("분류 대상 품종")
print(df["species"].unique())
print(df.groupby("species").size().index)

# 4. 데이터를 특징(X)과 정답(y)으로 분리하시오.
X = df[feature_columns]
y = df["species"]

# 5. 학습용 데이터와 테스트용 데이터로 분리하시오.
#    - 테스트 데이터 비율 : 20%
#    - random_state : 42
#    - stratify 옵션 사용
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 6. KNN 모델을 생성하고 학습시키시오.
#    - n_neighbors : 5
#    - weights : uniform
model = KNeighborsClassifier(n_neighbors=5, weights="uniform")
model.fit(X_train, y_train)

# 7. 테스트 데이터를 예측하고 다음 성능 지표를 출력하시오.
#    - 학습 정확도
#    - 테스트 정확도
#    - 정밀도(macro)
#    - 재현율(macro)
#    - F1 스코어(macro)
#    - 분류 분석 리포트(classification_report)
print(f"학습 정확도 = {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 = {model.score(X_test, y_test) * 100:.2f} %")

predictions = model.predict(X_test)

print(f"정밀도 = {precision_score(y_test, predictions, average="macro"):.4f}")
print(f"재현율 = {recall_score(y_test, predictions, average="macro"):.4f}")
print(f"F1점수 = {f1_score(y_test, predictions, average="macro"):.4f}")
print(classification_report(
    y_test, predictions,
    # labels=df["species"].unique(),
    labels=model.classes_,
    digits=3,
    zero_division=0
))

# 8. 혼동행렬을 Seaborn 히트맵으로 시각화하시오.
#    - 제목 : 펭귄 품종 분류 혼동행렬
#    - X축 : 예측 품종
#    - Y축 : 실제 품종
#    - 각 셀에 데이터 개수 표시
cm = confusion_matrix(y_test, predictions, labels=model.classes_)
df_cm = pd.DataFrame(cm, index=model.classes_, columns=model.classes_)
print("<혼동행렬>")
print(df_cm, "\n")

chart = sns.heatmap(
    df_cm,
    annot=True, fmt="d",
    cmap="Blues",
    xticklabels=model.classes_,
    yticklabels=model.classes_,
    square=True
)
chart.set_title("펭귄 품종 분류 혼동행렬", fontsize=25)
chart.set_xlabel("예측 품종", fontsize=20)
chart.set_ylabel("실제 품종", fontsize=20)
# chart.tick_params(axis="both", labelrotation=0)

plt.tight_layout()
plt.show()

# 9. 다음 측정 정보를 가진 새로운 펭귄의 품종을 예측하시오.
#    부리 길이    부리 깊이    날개 길이    몸무게
#       39.5         18.2         190       3750
#       49.2         18.5         195       3800
#       47.8         15.1         215       5000
new_X = pd.DataFrame([
    [39.5, 18.2, 190, 3750],
    [49.2, 18.5, 195, 3800],
    [47.8, 15.1, 215, 5000]
], columns=feature_columns)
print(new_X, "\n")

new_X = pd.DataFrame({
    "bill_length_mm": [39.5, 49.2, 47.8],
    "bill_depth_mm": [18.2, 18.5, 15.1],
    "flipper_length_mm": [190, 195, 215],
    "body_mass_g": [3750, 3800, 5000],
})
print(new_X, "\n")

# 예측
new_predictions = model.predict(new_X)

# 10. 새로운 펭귄을 예측할 때 사용된 이웃 정보를 출력하시오.
#     - 이웃의 인덱스
#     - 이웃과의 거리
#     - 이웃의 실제 품종
distances, indexes = model.kneighbors(new_X)

print("<신규 예측 결과>")
for i in range(len(new_predictions)):
    print(f"{new_X.iloc[i].tolist()} → {new_predictions[i]}")

    for k in range(model.n_neighbors):
        distance = distances[i, k]
        index = indexes[i, k]
        print(
            f"    → "
            f"거리 : {distance:.2f} , "
            f"인덱스 : {index} , "
            f"품종 : {y_train.iloc[index]}"
        )

