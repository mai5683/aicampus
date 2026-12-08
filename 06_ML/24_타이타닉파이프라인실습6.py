"""
## 추가로 고민해볼 수 있는 문제 (선택사항)

1. 파생데이터의 생성 및 이를 활용한 분석
  - family_size     : sibsp + parch + 1 (본인 포함 총 가족 수)
  - fare_per_person : fare / family_size (가족 합산 운임 -> 진짜 1인당 운임)
  - is_child : age <= 12 이면 1, 아니면 0 ("여성과 어린이 먼저" 도메인 반영)
  - deck_known : 결측치 77%로 버릴 뻔한 deck 열을 "기록 있음(1) / 없음(0)" 신호로 활용 (1등석 승객일수록 객실 구역 기록이 남아 있어 생존율과 상관이 큼)
  - `FunctionTransformer`를 사용해서 파이프라인 시작하자마자 파생데이터가 생성되도록 처리해보세요
2. 한쪽으로 심하게 치우친 열 전용 로그 변환 (3갈래 ColumnTransformer)
  - 운임(fare)은 대부분 7~50달러인데 최고 512달러짜리 극단값이 섞여 있습니다.
  - 운임 열에만 [중앙값 채우기 -> np.log1p 로그 압축 -> 표준화] 전용 파이프라인을 연결합니다.
     (np.log1p(x) = log(1 + x) : 운임이 0달러인 무료 승객이 있어도 log(0) 에러가 나지 않음!)

추가된 로직들을 반영하면 다음과 같이 처리됩니다.
```
입력 ---> [ 파생데이터생성 → 심하게 기울어진 데이터 보정 → 수치/범주 전처리 ] → 예측
```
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
from sklearn.preprocessing import StandardScaler, OneHotEncoder, FunctionTransformer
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

# (주의)
# - deck은 결측치 비율이 압도적으로 높아서 범주화 처리를 하면 위험하다
# - 전처리에서 유무로 변환하고 바로 버릴 예정
# - raw_cols는 최초에 추출할 특징 (최종아님)
# - num_cols는 숫자 전처리할 특징 (파생되는 항목들까지 포함)
# - cat_cols는 범주화 전처리할 특징 (파생되는 항목들까지 포함)
# - skew_cols는 기울어진 데이터 특징
raw_cols = ["pclass", "age", "sibsp", "parch", "fare", "sex", "embarked", "deck"]
num_cols = ["pclass", "age", "sibsp", "parch", "family_size", "is_child", "deck_known"]
cat_cols = ["sex", "embarked"]
skew_cols = ["fare", "fare_per_person"]

X = df[raw_cols] # 특징 데이터
y = df["survived"] # 정답 데이터

# print("<결측치 개수>")
# print(X.isna().sum())

# 학습 / 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 전처리 함수
# - 전달되는 DataFrame으로 원하는 작업을 한 뒤 반환
# - 단, 변환을 시킬 때에는 가급적 사본을 만들어서 하는것을 권장
def feature_adder(data):
    # 원본과 링크를 끊기 위해 복사본 생성
    result = data.copy()

    # 복사본에 필요한 데이터를 추가
    # (1) 총 가족 수(family_size)
    # = 형제/배우자 + 부모/자녀 + 본인
    result["family_size"] = result["sibsp"].fillna(0) + result["parch"].fillna(0) + 1

    # (2) 1인당 운임 (fare_per_person)
    # = fare / family_size (가족 합산 운임 -> 진짜 1인당 운임)
    result["fare_per_person"] = result["fare"].fillna(0) / result["family_size"]

    # (3) 어린이 여부 (is_chilld) : 12세 이하
    result["is_child"] = (result["age"] <= 12).astype(int)

    # (4) deck 기록 유무 (deck_known)
    # result["deck_known"] = (result["deck"].isna() == False).astype(int)
    result["deck_known"] = result["deck"].notna().astype(int)
    result = result.drop(columns=["deck"]) #deck은 제거

    # 복사본을 반환 (복사본이 계속해서 파이프라인으로 흘러감)
    return result

# 3. ColumnTransformer를 구성하세요.
# 4. 전처리(ColumnTransformer)와 KNeighborsClassifier(n_neighbors=5)를 하나의 Pipeline으로 묶으세요.
model_pipeline = Pipeline([
    # 파생데이터들은 전처리 전에 이미 생겨있어야 한다
    # 순서상으로 봤을 때 전처리보다 먼저 실행이 되도록 배치를 해야한다
    # ("별칭", FunctionTransformer(실행될 함수이름)),
    ("add", FunctionTransformer(feature_adder)), # 파생항목을 추가하는 커스텀 전처리 함수
    ("prep", ColumnTransformer([
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")), # 결측치
            ("scaler", StandardScaler()), # KNN을 위한 표준화 도구
        ]), num_cols), # 숫자 칸들에 대한 처리 지정 (파생데이터 포함)
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")), # 결측치
            ("encoder", OneHotEncoder(handle_unknown="ignore")), #원-핫 인코더
        ]), cat_cols), # 범주형 칸들에 대한 처리 지정 (파생데이터 포함)
        ("skew", Pipeline([
            # skew_cols=["fare"]가 있을 경우 결측치가 존재할 수 있으니 처리해야함
            ("imputer", SimpleImputer(strategy="median")),# 결측치 처리
            # (주의) ColumnTransformer에서 커스텀 전처리 함수를 쓸 때 데이터가 늘어나는지, 유지되는지, 줄어드는지를 알려줘야함
            # 적을 수 있는 항목 : None, "one-to-one", 직접 만든 함수명
            ("log", FunctionTransformer(np.log1p, feature_names_out="one-to-one")), # 로그 처리
            ("scaler", StandardScaler()), #스케일링 처리
        ]), skew_cols), # 비대칭 칸에 대한 처리 지정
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
    "deck": [np.nan, np.nan, np.nan]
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











