"""
# 머신러닝 실습 : 타이타닉 생존자 예측하기 (Pipeline + ColumnTransformer)
파일명 : `24_타이타닉파이프라인실습.py`

23번에서 연습한 ColumnTransformer + Pipeline 구조를 실제 대규모 데이터셋(Seaborn titanic, 891명)에 적용해 봅니다.

타이타닉 데이터에는
숫자형 결측치(age 177건), 범주형 결측치(embarked 2건), 문자열 열(sex, embarked),
단위 차이가 큰 숫자 열(pclass 1~3 vs fare 0~512)이 모두 섞여 있습니다.
dropna()로 승객을 버리지 않고 파이프라인으로 한 번에 처리해 보세요!

### [데이터 특징]
- 숫자형 열 : pclass(객실등급), age(나이, NaN 포함), sibsp(형제/배우자), parch(부모/자녀), fare(운임)
- 범주형 열 : sex(성별), embarked(승선항 S/C/Q, NaN 포함)
- 정답(y)   : survived (0: 사망, 1: 생존)

[요구사항]
1. sns.load_dataset("titanic")을 불러와 특징(X)과 정답(y)을 선택하고,
   열별 결측치 개수(X.isna().sum())를 출력하세요. (주의: dropna()를 쓰지 마세요!)
2. 전처리 전에 먼저 train_test_split()으로 학습 80%, 테스트 20%로 분리하세요.
   (조건: test_size=0.2, random_state=42, stratify=y 적용)
3. ColumnTransformer를 구성하세요.
4. 전처리(ColumnTransformer)와 KNeighborsClassifier(n_neighbors=5)를 하나의 Pipeline으로 묶으세요.
5. 파이프라인을 학습 데이터로 학습(fit)하고, 학습 정확도와 테스트 정확도(%)를  소수점 둘째 자리까지 출력하세요.
6. 아래 new_passengers 3명(결측치 NaN과 학습에 없던 승선항 'X' 포함)의 생존 여부를 파이프라인의 predict()와 predict_proba()로 예측해 출력하세요.


```py
# --------------------------------------------------
# 예측할 새로운 승객 3명 — 제공 코드
# (나이 NaN, 운임 NaN, 학습 때 없던 승선항 'X' 포함!)
# --------------------------------------------------
new_passengers = pd.DataFrame({
    "pclass": [1, 3, 2],
    "age": [28.0, np.nan, 35.0],
    "sibsp": [0, 0, 1],
    "parch": [0, 0, 0],
    "fare": [80.0, 7.8, np.nan],
    "sex": ["female", "male", "female"],
    "embarked": ["C", "S", "X"],
})
```
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import confusion_matrix, classification_report
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.utils.estimator_checks import check_classifiers_multilabel_output_format_decision_function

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


# 데이터 로드
df = sns.load_dataset("titanic")
# print(df, "\n")

# 데이터 분리
# - 숫자형 열 : pclass(객실등급), age(나이, NaN 포함), sibsp(형제/배우자), parch(부모/자녀), fare(운임)
# - 범주형 열 : sex(성별), embarked(승선항 S/C/Q, NaN 포함)
# - 정답(y)   : survived (0: 사망, 1: 생존)
num_cols = ["pclass", "age", "sibsp", "parch", "fare"]
cat_cols = ["sex", "embarked"]

X = df[num_cols + cat_cols] # 특징 데이터
y = df["survived"] # 정답 데이터
# print(X, "\n")

# 1. sns.load_dataset("titanic")을 불러와 특징(X)과 정답(y)을 선택하고,
#    열별 결측치 개수(X.isna().sum())를 출력하세요. (주의: dropna()를 쓰지 마세요!)
print("<결측치 개수>")
print(X.isna().sum())

# 2. 전처리 전에 먼저 train_test_split()으로 학습 80%, 테스트 20%로 분리하세요.
#    (조건: test_size=0.2, random_state=42, stratify=y 적용)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 3. ColumnTransformer를 구성하세요.
# 4. 전처리(ColumnTransformer)와 KNeighborsClassifier(n_neighbors=5)를 하나의 Pipeline으로 묶으세요.
model_pipeline = Pipeline([
    ("prep", ColumnTransformer([
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")), # 결측치
            ("scaler", StandardScaler()), # KNN을 위한 표준화 도구
        ]), num_cols), # 숫자 칸들에 대한 처리 지정
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")), # 결측치
            ("encoder", OneHotEncoder(handle_unknown="ignore")), #원-핫 인코더
        ]), cat_cols), # 범주형 칸들에 대한 처리 지정
    ])), # 전처리 파이프라인
    ("model", KNeighborsClassifier(n_neighbors=5)) # 모델
])

# 5. 파이프라인을 학습 데이터로 학습(fit)하고, 학습 정확도와 테스트 정확도(%)를  소수점 둘째 자리까지 출력하세요.
model_pipeline.fit(X_train, y_train)

# (참고) score를 호출하면 내부적으로 predict를 사용한다
print("<파이프라인 모델 정확도>")
print(f"학습 정확도 = {model_pipeline.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 = {model_pipeline.score(X_test, y_test) * 100:.2f} %")

# 6. 아래 new_passengers 3명(결측치 NaN과 학습에 없던 승선항 'X' 포함)의 생존 여부를 파이프라인의 predict()와 predict_proba()로 예측해 출력하세요.
new_passengers = pd.DataFrame({
    "pclass": [1, 3, 2],
    "age": [28.0, np.nan, 35.0],
    "sibsp": [0, 0, 1],
    "parch": [0, 0, 0],
    "fare": [80.0, 7.8, np.nan],
    "sex": ["female", "male", "female"],
    "embarked": ["C", "S", "X"],
})

predictions = model_pipeline.predict(new_passengers) # 결과 예측
probabilities = model_pipeline.predict_proba(new_passengers) # 결과 확률 추출

print("<새로운 승객의 생존 예측 결과>")
for i in range(len(predictions)):
    row = new_passengers.iloc[i]
    survived = "생존" if predictions[i] == 1 else "사망"
    percent = probabilities[i, 1] * 100 # 클래스1의 예측확률
    print(f"{row} → 결과 : {survived} ({percent:.2f}%)")

#-----------------------------------------------
# 모델 분석 지표 출력
#-----------------------------------------------
# 혼동행렬
y_pred = model_pipeline.predict(X_test)
cm = confusion_matrix(y_test, y_pred)
df_cm = pd.DataFrame(
    cm,
    index= ["실제 사망(0)", "실제 생존(1)"],
    columns= ["예측 사망(0)", "예측 생존(1)"]
)
print()
print("<혼동 행렬>")
print(df_cm, "\n")

# 분류 리포트
print(
    classification_report(
        y_test, y_pred,
        target_names=["사망", "생존"],
        digits=4
    )
)

# 혼동행렬을 히트맵으로 시각화
chart = sns.heatmap(
    df_cm,
    annot=True, fmt="d",
    cmap="Blues",
    cbar=False
)
chart.set_title("타이타닉 샘플 혼동행렬", fontsize=25)
chart.set_xlabel("예측", fontsize=20)
chart.set_ylabel("실제", fontsize=20)
plt.tight_layout()
plt.show()










