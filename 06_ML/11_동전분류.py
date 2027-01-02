"""
# ML 실습 : 동전 정보 분석

파일명 : `11_동전분류.py`

다음 `coins.csv` 파일을 data 폴더에 저장하고 이를 학습시켜 금액을 맞추도록 해보세요
- 테스트 비율 `20%`
- 학습 후 테스트 수행하여 지표 출력
- 분류에 사용된 특징 나열
- 시각화 구현
- 정보 분석
- 혼동 행렬 정보 출력 및 정확도, 정밀도, 재현율, F1점수 출력
"""

from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# CSV 불러오기
try:
    data_folder = Path(__file__).resolve().parent / "data"
    df = pd.read_csv(data_folder / "coins.csv", encoding="utf-8-sig")
except Exception as e:
    print("파일이 올바르지 않습니다")
    exit(1)

# 학습을 위한 데이터 준비
feature_names = [
    "width", "height", "area",
    "perimeter", "brightness", "brightness_std"
]
X = df[feature_names]
y = df["price"]

# print(X)
# print(y)

# 데이터셋 분리(학습/테스트)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2,
    random_state=42,
    stratify=y
)
print("분리 결과", len(X_train), len(X_test))

# 모델 생성 및 학습
model = DecisionTreeClassifier(random_state=42, max_depth=3)
model.fit(X_train, y_train)

# 성능 평가
print("<모델 성능 평가>")
print(f"학습 정확도 : {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 : {model.score(X_test, y_test) * 100:.2f} %")

# 예측을 위한 데이터를 불러와서 예측 수행
try:
    df_pred = pd.read_csv(
        data_folder / "coins_measurements.csv",
        encoding="utf-8-sig"
    )
except Exception as e:
    print("예측에 사용할 csv가 없습니다")
    exit(1)

new_X = df_pred[feature_names] # 새로운 X를 준비
predictions = model.predict(new_X) # 예측 수행
df_pred["price"] = predictions # DataFrame에 추가

# print(df_pred, "\n")
# DF를 이용한 분석 등을 수행

# 최종 결과를 별도의 파일로 저장
df_pred.to_csv(
    data_folder / "coins_predictions.csv",
    index=False,
    encoding="utf-8-sig"
)
print("분석 및 저장 완료")



