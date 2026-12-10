"""
# 머신러닝 실습 2 : 자동차 연비 예측하기 (다중 선형 회귀)

파일명 : `32_자동차연비예측실습.py`

제공되는 파일(`car_mpg.csv`)을 data 폴더에 넣고 이를 불러오세요.
불러온 자동차 398대의 정보를 이용하여 자동차의 연비(mpg)를 예측하는 다중 선형 회귀 모델을 만드세요.
(데이터에는 특징과 정답 모두 결측치가 포함되어 있습니다)

[데이터]
- cylinders    : 기통 수
- displacement : 배기량
- horsepower   : 마력
- weight       : 무게
- acceleration : 가속 성능
- model_year   : 모델 연도
- origin       : 생산지(usa, japan, europe)
- name         : 차량 모델명
- mpg          : 연비(정답)

[요구사항]
1. 데이터의 크기와 열별 결측치 개수를 출력하세요.
2. 정답에 결측치가 있는 데이터는 제거하세요.
3. name을 제외하고 특징(X)과 정답(y)을 분리하세요.
4. 학습 데이터와 테스트 데이터를 80:20 비율로 분리하세요. (random_state=42)
5. 다음 조건에 맞게 전처리를 구성하세요.
 - 수치형 데이터의 결측치는 중앙값으로 처리합니다.
 - 범주형 데이터의 결측치는 최빈값으로 처리합니다.
 - 범주형 데이터는 원-핫 인코딩을 적용합니다.
 - 학습하지 않은 범주가 입력되어도 예측할 수 있어야 합니다.
6. 전처리와 다중 선형 회귀 모델을 하나의 파이프라인으로 구성하고 학습시키세요.
7. 학습된 모델의 특징별 기울기와 절편을 출력하세요.
8. 테스트 데이터를 이용하여 MAE, RMSE, R²를 출력하세요.
9. 새로운 자동차 3대의 예상 연비를 출력하세요.
10. 테스트 데이터의 실제 연비와 예측 연비를 산점도로 시각화하고 기준선(y = x)을 표시하세요.
11. 전처리가 완료된 학습 데이터를 DataFrame으로 구성하세요.
  - 전처리 이후의 특징 이름을 컬럼명으로 사용하세요.
  - 기존 학습 데이터의 인덱스를 유지하세요.
  - 정답(mpg)을 컬럼으로 추가하세요.
12. 전체 특징과 정답에 대한 상관계수 행렬을 구하고 출력하세요.
  - 피어슨 상관계수를 사용하세요.
  - 소수점 넷째 자리까지 표시하세요.
13. 각 특징과 연비(mpg)의 상관관계를 분석하세요.
  - 연비와의 상관계수만 추출하세요.
  - 특징별 기울기와 상관계수를 하나의 DataFrame으로 구성하세요.
  - 상관계수의 절댓값을 기준으로 내림차순 정렬하세요.
  - 연비와 가장 강한 상관관계를 갖는 특징을 출력하세요.
  - 연비와 가장 약한 상관관계를 갖는 특징을 출력하세요.
14. 전체 상관계수를 히트맵으로 시각화하세요.
  - Seaborn을 사용하세요.
  - 각 칸에 상관계수를 소수점 둘째 자리까지 표시하세요.
  - 색상 범위는 -1부터 1까지 설정하세요.
  - 양의 상관관계는 빨간색, 음의 상관관계는 파란색으로 표시하세요.
  - X축 라벨은 45도 회전시키세요.
  - 적절한 차트 제목을 설정하세요.

[추가로 생각해볼 내용]
1. 특징과 정답의 결측치를 서로 다른 방식으로 처리한 이유를 설명하세요.
2. name을 학습 대상에서 제외한 이유를 설명하세요.
3. 수치형 데이터에 표준화를 적용한 모델을 추가로 학습시키세요.
4. 표준화 적용 전후 모델의 R²와 특징별 기울기 절댓값의 크기 순위를 비교하세요.
5. 표준화 적용 여부에 따라 기울기의 크기가 달라지는 이유를 설명하세요.
6. 상관관계 분석에 전체 데이터가 아닌 학습 데이터만 사용한 이유를 설명하세요.
7. 연비와 가장 강한 양의 상관관계를 갖는 특징과 가장 강한 음의 상관관계를 갖는 특징은 무엇인가요? 각각 자동차의 특성과 연관 지어 설명하세요.
8. 연비와의 상관관계뿐만 아니라 특징들 사이의 상관관계도 분석하세요. 절댓값이 0.8 이상인 특징의 조합을 찾아 어떤 관계가 있는지 설명하세요.
9. 원-핫 인코딩된 생산지(origin)의 상관계수가 양수 또는 음수라는 것은 무엇을 의미하는지 설명하세요.
10. 회귀계수의 절댓값이 가장 큰 특징과 상관계수의 절댓값이 가장 큰 특징은 동일한가요? 서로 다른 결과가 나올 수 있는 이유를 설명하세요.
11. 표준화 전후의 상관계수는 달라지는지 확인하고, 그 이유를 설명하세요.
12. 연비와의 상관계수가 0에 가까운 특징은 연비 예측에 불필요한 특징이라고 판단할 수 있을까요?

```py
# 예측할 새로운 자동차 데이터
new_cars = pd.DataFrame({
    "cylinders":    [4,      8,      4],
    "displacement": [110.0,  350.0,  140.0],
    "horsepower":   [85.0,   np.nan, 110.0],
    "weight":       [2200,   4200,   2600],
    "acceleration": [16.5,   12.0,   15.0],
    "model_year":   [82,     75,     81],
    "origin":       [np.nan, "usa",  "korea"],
})
```

# 다중공선성(Multicollinearity)
회귀분석에서 독립변수(특징)들이 서로 강한 선형 관계를 가지고 있어서
개별 영향을 구분하기 어려운 상황을 의미 (=쌍둥이같은 특징)

자동차로 예를 들면
- 무게가 많이 나갈수록 차가 크다
- 차가 클수록 배기량이 늘어나고
- 배기량이 늘어나려면 마력이 높아야 한다

유사한 특징을 두 번 학습하지 않도록 가급적이면 제거하는 방향을 추천 (모델의 성능도 향상됨)

해결 방법
1. 상관계수 분석
2. VIF(분산팽창계수) 확인
    = 1 / (1 - R²)
    = 우리가 알고있는 모델의 R²은 정답이 연비일 경우이지만 지금은 정답이 각 특징인 경우
    = 10이상이면 강하게 다중공선성을 의심 (→ 제거를 하려고 노력)
    = 5~10 정도면 합리적인 다중공선성 의심이 가능
3. 제거 전/후의 R²을 비교해도 됨
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# pd.set_option("display.max_rows", None) # 모든 행 출력
pd.set_option("display.max_columns", None) # 모든 열 출력
pd.set_option("display.max_colwidth", None) # 긴 문자열 중간 생략 방지
pd.set_option("display.width", None) # 출력 너비 자동 설정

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

#--------------------------------------------------
# 제공되는 csv 불러오기
#--------------------------------------------------
folder = Path(__file__).resolve().parent / "data"
csv_file = folder / "car_mpg.csv"
df = pd.read_csv(csv_file, encoding="utf-8-sig")
# print(df)

# 1. 데이터의 크기와 열별 결측치 개수를 출력하세요.
print("─"*30)
print("1. 데이터 정보")
print(f"데이터 크기 : {df.shape}")
print("(결측치 정보)")
print(df.isna().sum())

# 2. 정답에 결측치가 있는 데이터는 제거하세요.
print("─"*30)

quiz2_before = df.shape
df = df.dropna(subset=["mpg"])
quiz2_after = df.shape
quiz2_count = quiz2_before[0] - quiz2_after[0]
print(f"결측치 제거 전 형태 : {quiz2_before}")
print(f"결측치 제거 후 형태 : {quiz2_after}")
print(f"제거된 행 수 : {quiz2_count}")

# 3. name을 제외하고 특징(X)과 정답(y)을 분리하세요.
print("─"*30)

# X = df[ ["cylinders", "displacement", "horsepower", "weight", "acceleration", "model_year", "origin"] ]
X = df.drop(columns=["name", "mpg"])
y = df["mpg"]

num_cols = [
    "cylinders", "displacement", "horsepower", "weight", "acceleration", "model_year"
]
cat_cols = ["origin"]

# 4. 학습 데이터와 테스트 데이터를 80:20 비율로 분리하세요. (random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 5. 다음 조건에 맞게 전처리를 구성하세요.
#  - 수치형 데이터의 결측치는 중앙값으로 처리합니다.
#  - 범주형 데이터의 결측치는 최빈값으로 처리합니다.
#  - 범주형 데이터는 원-핫 인코딩을 적용합니다.
#  - 학습하지 않은 범주가 입력되어도 예측할 수 있어야 합니다.
# 6. 전처리와 다중 선형 회귀 모델을 하나의 파이프라인으로 구성하고 학습시키세요.
model_pipeline = Pipeline([
    ("prep", ColumnTransformer(
        transformers=[
            ("num", Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
            ]), num_cols),
            ("cat", Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore")),
            ]), cat_cols)
        ],
        verbose_feature_names_out=False
    )),
    ("model", LinearRegression())
])
model_pipeline.fit(X_train, y_train)
print("학습이 완료되었습니다")

# 7. 학습된 모델의 특징별 가중치와 편향을 출력하세요.
feature_names = model_pipeline.named_steps["prep"].get_feature_names_out()
weights = model_pipeline.named_steps["model"].coef_
bias = model_pipeline.named_steps["model"].intercept_

df_weights = pd.DataFrame({
    "특징" : feature_names,
    "가중치" : weights
})
df_weights["가중치절대값"] = df_weights["가중치"].abs()
df_weights = df_weights.sort_values("가중치절대값", ascending=False)

print("─"*30)
print("회귀계수(가중치)와 편향")
print(df_weights.round(4))
print(f"편향 = {bias:.4f}")

# 8. 테스트 데이터를 이용하여 MAE, RMSE, R²를 출력하세요.
predictions = model_pipeline.predict(X_test)

MAE = mean_absolute_error(y_test, predictions)
RMSE = root_mean_squared_error(y_test, predictions)
R2 = r2_score(y_test, predictions)
train_R2 = model_pipeline.score(X_train, y_train)

print("─"*30)
print(f"MAE = {MAE:.4f}")
print(f"RMSE = {RMSE:.4f}")
print(f"테스트 R² = {R2:.4f}")
print(f"학습 R² = {train_R2:.4f}")

# 9. 새로운 자동차 3대의 예상 연비를 출력하세요.
new_cars = pd.DataFrame({
    "cylinders":    [4,      8,      4],
    "displacement": [110.0,  350.0,  140.0],
    "horsepower":   [85.0,   np.nan, 110.0],
    "weight":       [2200,   4200,   2600],
    "acceleration": [16.5,   12.0,   15.0],
    "model_year":   [82,     75,     81],
    "origin":       [np.nan, "usa",  "korea"],
})

new_predictions = model_pipeline.predict(new_cars)

result = new_cars.copy()
result["mpg"] = new_predictions.round(4)

print("─"*30)
print("<새로운 예측 결과>")
print(result)

# 10. 테스트 데이터의 실제 연비와 예측 연비를 산점도로 시각화하고 기준선(y = x)을 표시하세요.
# - 테스트 데이터(y_test) , 예측 결과 (predictions)
chart = sns.scatterplot(x = y_test,y = predictions)

chart.axline(
    xy1=(0, 0),
    slope=1,
    color="red",
    linestyle="--",
    label="기준선"
)

chart.set_title("연비 예측 결과 분석", fontsize=30)
chart.set_xlabel("실제 연비", fontsize=15)
chart.set_ylabel("예측 연비", fontsize=15)
chart.axis("equal") # x, y축 간격을 동일하게
chart.legend()

plt.tight_layout()
plt.show()

# 11. 전처리가 완료된 학습 데이터를 DataFrame으로 구성하세요.
#   - 전처리 이후의 특징 이름을 컬럼명으로 사용하세요.
#   - 기존 학습 데이터의 인덱스를 유지하세요.
#   - 정답(mpg)을 컬럼으로 추가하세요.
df_train = pd.DataFrame(
    # 파이프라인에 학습데이터를 넣어서 전처리한 결과를 사용
    model_pipeline.named_steps["prep"].transform(X_train),
    index=X_train.index,
    columns=model_pipeline.named_steps["prep"].get_feature_names_out()
    # columns=feature_names
)
print("─"*30)
df_train["mpg"] = y_train

corr = df_train.corr(numeric_only=True) # 피어슨 상관계수 (-1 ~ +1)

print("<상관계수>")
print(corr.round(2))

chart = sns.heatmap(
    corr,
    annot=True, fmt=".2f",
    cmap="RdBu_r",
    vmin=-1, center=0, vmax=1,
    square=True,
    linecolor="white", linewidths=0.5
)
chart.set_title("자동차 연비예측 특징별 상관관계", fontsize=30)
plt.tight_layout()
plt.show()

# 12. 전체 특징과 정답에 대한 상관계수 행렬을 구하고 출력하세요.
#   - 피어슨 상관계수를 사용하세요.
#   - 소수점 넷째 자리까지 표시하세요.
corr_mpg = corr["mpg"].drop("mpg")
print(type(corr_mpg))

df_corr_mpg = pd.DataFrame({
    "상관계수": corr_mpg,
    "절대값": corr_mpg.abs()
})
df_corr_mpg = df_corr_mpg.sort_values(
    "절대값", ascending=False
)
print("<연비에 대한 자동차 특징별 상관계수>")
print(df_corr_mpg)

# 막대그래프로 부호를 고려하여 표시
chart = sns.barplot(
    data=df_corr_mpg,
    x="상관계수",
    y=df_corr_mpg.index,
    # 히트맵처럼 색상을 보여주기 위한 처리
    hue="상관계수",
    palette="RdBu_r",
    hue_norm=(-1, 1),
    legend=False,
    dodge=False, # hue 때문에 막대가 분리되는걸 방지
)

# 기준선을 강조 표시
chart.axvline(0, color="black", linewidth=2)

chart.set_title("연비에 대한 상관계수", fontsize=25)
chart.set_xlabel("상관계수", fontsize=15)
chart.set_ylabel("특징", fontsize=15)
chart.set_xlim(-1, 1)

plt.tight_layout()
plt.show()

# 13. 각 특징과 연비(mpg)의 상관관계를 분석하세요.
#   - 연비와의 상관계수만 추출하세요.
#   - 특징별 기울기와 상관계수를 하나의 DataFrame으로 구성하세요.
#   - 상관계수의 절댓값을 기준으로 내림차순 정렬하세요.
#   - 연비와 가장 강한 상관관계를 갖는 특징을 출력하세요.
print(df_corr_mpg.head(1))
#   - 연비와 가장 약한 상관관계를 갖는 특징을 출력하세요.
print(df_corr_mpg.tail(1))


# 14. 전체 상관계수를 히트맵으로 시각화하세요.
#   - Seaborn을 사용하세요.
#   - 각 칸에 상관계수를 소수점 둘째 자리까지 표시하세요.
#   - 색상 범위는 -1부터 1까지 설정하세요.
#   - 양의 상관관계는 빨간색, 음의 상관관계는 파란색으로 표시하세요.
#   - X축 라벨은 45도 회전시키세요.
#   - 적절한 차트 제목을 설정하세요.

