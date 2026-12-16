"""
# 머신러닝 실습 : 구독 서비스 고객 이탈 예측 (로지스틱 회귀 파이프라인)

파일명 : 44_고객이탈예측실습.py

구독 서비스 고객 60명의 이용 기록(수치형 + 범주형 + 일부 결측치 포함)으로
`이탈여부(0=유지, 1=이탈)`를 예측하는 로지스틱 회귀 파이프라인을 개발하세요.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Malgun Gothic",
    rc={"axes.unicode_minus": False},
)

# 구독 고객 데이터 60명 (일부 결측치 np.nan 포함)
df = pd.DataFrame({
    "이용개월수": [
        24, 30, 18, 36, 28, 15, 40, 22, 33, np.nan,
        20, 26, 14, 38, 29, 19, 32, 25, 16, 42,
        12, 27, 21, 35, 17, 11, 23, 31, 13, 10,
        2,  4,  1,  5,  3,  6,  2,  7,  4,  np.nan,
        8,  3,  5,  1,  9,  6,  2, 10,  4,  7,
        12, 5,  3, 14,  8,  6, 11,  9, 13,  7,
    ],
    "월요금": [
        2.9, 3.9, 2.9, 3.9, 2.9, 1.9, 3.9, 2.9, 3.9, 2.9,
        1.9, 3.9, 2.9, 3.9, 2.9, 2.9, 3.9, np.nan, 1.9, 3.9,
        2.9, 3.9, 2.9, 3.9, 1.9, 2.9, 2.9, 3.9, 1.9, 2.9,
        1.9, 1.9, 1.9, 2.9, 1.9, 1.9, 2.9, 1.9, 1.9, 1.9,
        2.9, 1.9, 1.9, 2.9, 1.9, np.nan, 1.9, 2.9, 1.9, 2.9,
        1.9, 2.9, 1.9, 2.9, 1.9, 2.9, 1.9, 2.9, 2.9, 1.9,
    ],
    "문의횟수": [
        0, 1, 1, 0, 1, 2, 0, 1, 0, 1,
        2, 0, 2, 1, 0, 1, 0, 1, 2, 0,
        3, 1, 2, 0, 2, 3, 1, 0, 3, 2,
        6, 5, 8, 4, 7, 5, 6, 4, 5, 7,
        4, 6, 5, 9, 4, 5, 7, 3, 6, 4,
        3, 5, 6, 3, 4, 5, 3, 4, 2, 4,
    ],
    "요금제": [
        "스탠다드", "프리미엄", "스탠다드", "프리미엄", "스탠다드", "베이직", "프리미엄", "스탠다드", "프리미엄", "스탠다드",
        "베이직", "프리미엄", "스탠다드", "프리미엄", "스탠다드", "스탠다드", "프리미엄", "스탠다드", np.nan, "프리미엄",
        "스탠다드", "프리미엄", "스탠다드", "프리미엄", "베이직", "스탠다드", "스탠다드", "프리미엄", "베이직", "스탠다드",
        "베이직", "베이직", "베이직", "스탠다드", "베이직", "베이직", "스탠다드", "베이직", "베이직", "베이직",
        "스탠다드", "베이직", "베이직", "스탠다드", "베이직", "베이직", np.nan, "스탠다드", "베이직", "스탠다드",
        "베이직", "스탠다드", "베이직", "스탠다드", "베이직", "스탠다드", "베이직", "스탠다드", "스탠다드", "베이직",
    ],
    "이탈여부": [0] * 30 + [1] * 30,
})

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.labelweight": "bold",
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


# 1. 특징(`X`: 이용개월수, 월요금, 문의횟수, 요금제)과 정답(`y`: 이탈여부)을 분리하고,
#    학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 비율 유지).
num_cols = ["이용개월수", "월요금", "문의횟수"]
cat_cols = ["요금제"]
feature_cols = ["이용개월수", "월요금", "문의횟수", "요금제"]

X = df[feature_cols]
y = df["이탈여부"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 2. `ColumnTransformer`와 `Pipeline`으로 수치형(결측치 대치·표준화)과 범주형(결측치 대치·원-핫 인코딩)
#    전처리 및 `LogisticRegression` 모델을 묶어 학습하세요.
print("<결측치 현황>")
print("특징 결측치 수")
print(X.isna().sum())
print(f"정답 결측치 수 = {y.isna().sum()}")

print("<결측치 행>")
# 가로축(axis=1) 방향으로 결측치가 1개라도 있으면
condition = X.isna().any(axis=1)
# # 가로축(axis=1) 방향으로 결측치로만 구성되어 있으면
# condition = X.isna().all(axis=1)
print(X[condition])

# 데이터에 하자가 없는 걸 확인했으니 파이프라인 구성
pipe = Pipeline([
    ("prep", ColumnTransformer(
        transformers=[
            # 숫자 : 결측치(중앙값) → 스케일링
            ("num", Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]), num_cols),
            # 범주 : 결측치(최빈값) → 원-핫 인코딩
            ("cat", Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder())
            ]), cat_cols),
        ],
        verbose_feature_names_out=False
    )),
    ("model", LogisticRegression()),
])
pipe.fit(X_train, y_train)

train_acc = pipe.score(X_train, y_train)
test_acc = pipe.score(X_test, y_test)
print(f"학습 정확도 = {train_acc * 100:.2f}%")
print(f"테스트 정확도 = {test_acc * 100:.2f}%")

# 3. 테스트 데이터의 이탈 확률(`predict_proba`)을 구하고, 판정 임계값 `0.5`와 `0.3`일 때의
#    정확도·정밀도·재현율과 혼동행렬을 각각 비교 출력하세요.

# 확률은 두 개가 나온다. 지금은 [유지확률, 이탈확률] 형태로 나오므로 관심 있는 확률만 추출
test_probs = pipe.predict_proba(X_test)[:, 1]   # 이탈(1) 확률만 추출

pred_50 = (test_probs >= 0.5).astype(int)   # 50%를 기준으로 한 예측
pred_30 = (test_probs >= 0.3).astype(int)   # 30%를 기준으로 한 예측

# 혼동행렬 구하기
print()
print("<혼동 행렬>")

cm_50 = confusion_matrix(y_test, pred_50)
cm_30 = confusion_matrix(y_test, pred_30)
# print(cm_50)
# print(cm_30)

label = ["유지", "이탈"]
df_cm_50 = pd.DataFrame(cm_50, index=label, columns=label)
df_cm_30 = pd.DataFrame(cm_30, index=label, columns=label)
print(df_cm_50, "\n")
print(df_cm_30, "\n")

# 나머지 지표 확인
print(f"정밀도(0.5) = {precision_score(y_test, pred_50):.2f})")
print(f"정밀도(0.3) = {precision_score(y_test, pred_30):.2f})")
print(f"재현율(0.5) = {recall_score(y_test, pred_50):.2f})")
print(f"재현율(0.3) = {recall_score(y_test, pred_30):.2f})")
print(f"F1점수(0.5) = {f1_score(y_test, pred_50):.2f})")
print(f"F1점수(0.3) = {f1_score(y_test, pred_30):.2f})")
print()

# 4. `new_customers` 3명의 이탈 확률(%)과 판정(`유지`/`이탈`)을 DataFrame으로 출력하세요.
# 예측 대상 신규 고객 3명 (일부 결측치 포함)
new_customers = pd.DataFrame({
    "이용개월수": [28, 3, 11],
    "월요금":     [3.9, 1.9, np.nan],
    "문의횟수":   [0, 7, 3],
    "요금제":     ["프리미엄", "베이직", "스탠다드"],
})
new_probs = pipe.predict_proba(new_customers)[:, 1]

new_result = new_customers.copy()
new_result["이탈확률"] = (new_probs * 100).round(2)
new_result["판정"] = (new_probs >= 0.5).astype(int)
new_result["판정"] = np.where(new_result["판정"] == 1, "이탈", "유지")
print("<신규 데이터 판정 결과>")
print(new_result, "\n")

# 5. 임계값 `0.5` vs `0.3`의 혼동행렬을 Seaborn 히트맵으로 나란히 시각화하세요.
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))

# 0.5일 경우
chart = sns.heatmap(
    df_cm_50,
    annot=True, fmt="d",
    cmap="Blues",
    cbar=False,
    square=True,
    ax=axes[0]
)
chart.set_title("임계확률 0.5인 경우")
chart.set_xlabel("예측")
chart.set_ylabel("실제")

# 0.3일 경우
chart = sns.heatmap(
    df_cm_30,
    annot=True, fmt="d",
    cmap="Blues",
    cbar=False,
    square=True,
    ax=axes[1]
)

chart.set_title("임계확률 0.3인 경우")
chart.set_xlabel("예측")
chart.set_ylabel("실제")

plt.suptitle("임계확률에 따른 혼동행렬 비교", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.show()

# [추가 질문]
# 1. 학습된 로지스틱 회귀 모델의 가중치(`coef_`)를 확인해 이탈 확률을 가장 크게 높이는 요인과 낮추는 요인을 찾아보세요.
# print(pipe["model"].coef_[0])
# print(type(pipe["model"].coef_[0]))
# print(pipe["pred"].get_feature_names_out())
df_weights = pd.DataFrame({
    "특징" : pipe["prep"].get_feature_names_out(),
    "가중치" : pipe["model"].coef_[0]              # ---> print해서 확인한 걸 입력하는 것!
})
df_weights["가중치절대값"] = df_weights["가중치"].abs()

df_weights = df_weights.sort_values("가중치", ascending=False)

print("<특징별 가중치>")
print(df_weights, "\n")

# 2. 이탈 고객을 놓치지 않고 선제 할인 쿠폰을 보내려는 마케팅팀이라면 임계값 `0.5`와 `0.3` 중 어느 쪽이 더 유리할까요?
# 한 명이라도 더 놓치지 않기 위해 임계값이 낮은 0.3 을 선택해야 함.
# 재현율을 봐야 함.

 


