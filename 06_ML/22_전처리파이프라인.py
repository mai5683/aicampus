"""
전처리 파이프라인

'파이프라인'이라는 표현은 프로그래밍에서 여러 개를 조합한 세트를 만드는 걸 의미한다.
전처리를 여러 개 수행해야 하기 떄문에 파이프라인으로 만들어서 자동 진행되도록 구성한다.
- 결측치 처리
- 범주화 데이터 처리(원-핫 인코딩)
- 열 맞추기(reindex)
- 표준화 또는 정규화
"""


import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline

df = pd.DataFrame({
    "설비라인": [
        "A라인", "A라인", "B라인", "B라인", "C라인", "C라인",
        "A라인", "A라인", "B라인", "B라인", "C라인", "C라인"
    ],
    "가동시간": [
        10, 12, 15, 14, 20, 22,
        45, 50, 48, 52, 60, 65
    ],
    "온도": [
        42.0, np.nan, 45.0, 44.0, 48.0, 47.0,   # 두 번째 행에 결측치(NaN) 존재
        80.0, 85.0, np.nan, 82.0, 90.0, 92.0    # 아홉 번째 행에 결측치(NaN) 존재
    ],
    "상태": [
        "정상", "정상", "정상", "정상", "정상", "정상",
        "이상", "이상", "이상", "이상", "이상", "이상"
    ]
})

print("<결측치 개수 확인>")
print(df.isna().sum())

# 특징(X)과 정답(y) 분리
X = df[["설비라인", "가동시간", "온도"]]
y = df["상태"]

# 학습 테스트 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# -------------------------------------------------------
# 열 종류별 전처리 규칙 정의 (ColumnsTransformer)
# -------------------------------------------------------
num_cols = ["가동시간", "온도"]   # 숫자 데이터 열
cat_cols = ["설비라인"]          # 범주형 데이터 열

# (1) 숫자 데이터 열에 대한 전처리 ?
# - 결측치 처리 (평균 / 중앙값 / 최빈값)
# - 표준화 (KNN에서는 필수)

# 해석 : 결측치는 중앙값으로 처리하고, 표준화를 수행하도록 매뉴얼을 작성!
num_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),  # 결측치 처리 방침
    ("scaler", StandardScaler()),                   # 표준화 처리 방침
])

# (2) 범주형 데이터 열에 대한 전처리 ?
# - 결측치 처리 (최빈값)
# - 원-핫 인코딩

cat_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),   # 결측치 처리 방침
    ("encoder", OneHotEncoder(handle_unknown="ignore")),
])

# (3) 통합 파이프라인
preprocessor = ColumnTransformer([
    ("num", num_pipeline, num_cols),    # num은 이름
    ("cat", cat_pipeline, cat_cols),    # cat은 이름
])

# -------------------------------------------------------
# (4) 최종 모델 파이프라인
# -------------------------------------------------------
model_pipeline = Pipeline([
    ("prep", preprocessor),
    ("model", KNeighborsClassifier(n_neighbors=3))
])

# 이제부터는 파이프라인을 이용하여 한 번에 처리
model_pipeline.fit(X_train, y_train)

print("<정확도>")
print(f"학습용 = {model_pipeline.score(X_train, y_train)* 100:.2f} %")
print(f"테스트용 = {model_pipeline.score(X_test, y_test)* 100:.2f} %")

# 자동화 파이프라인에서 진행된 내용들을 확인
num_median = model_pipeline.named_steps["prep"]\
                            .named_transformers_["num"]\
                            .named_steps["imputer"]
print(f"계산된 중앙값", num_median.statistics_)
print(type(num_median.statistics_))

encoder = model_pipeline.named_steps["prep"]\
                        .named_transformers_["cat"]\
                        .named_steps["encoder"]
print(encoder.categories_[0])
print(type(encoder.categories_[0]))

# 예측 수행
# - 범주에 없는 데이터
# - NaN이 존재하는 경우
# - 앞서 했던 전처리(get_dummies, reindex, fillna) 불필요
new_X = pd.DataFrame({
    "설비라인" : ["B라인", "C라인", "D라인"],
    "가동시간" : [13, 58, 52],
    "온도" : [43.0, np.nan, 89.0]
})

predictions = model_pipeline.predict(new_X)

print("<예측 결과 확인>")
for i in range(len(predictions)):
    print(
        f"라인 : {new_X.loc[i, "설비라인"]},"
        f"가동시간 : {new_X.loc[i, "가동시간"]}H ,"
        f"온도 : {new_X.loc[i, "온도"]}도 → "
        f"예측 : {predictions[i]}"
    )



