"""
# ML 실습 : CSV 데이터 학습

파일명 : `08_설비상태분류.py`

제공되는 `equipment.csv`를 읽어 설비의 온도와 진동을 이용해 상태를 분류하세요.

### [데이터]
- 측정번호: 데이터를 식별하는 번호
- 온도: 설비에서 측정한 온도
- 진동: 설비에서 측정한 진동값
- 상태: 모델이 예측해야 할 정답

이 데이터는 학습 흐름을 연습하기 위한 가상 자료입니다.
실제 설비의 정상·이상 판정 기준이 아닙니다.
"""

# csv 읽기
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

data_folder = Path(__file__).resolve().parent / "data"
csv_file = data_folder / "equipment.csv"
if not csv_file.exists():
    print("파일이 존재하지 않습니다")
    exit(1)

df = pd.read_csv(csv_file, encoding="utf-8-sig")
print(df.head(), "\n")
print("상태 수", df["상태"].value_counts())

# 학습 및 테스트 데이터 준비
X = df[["온도", "진동"]]
y = df["상태"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25,
    random_state=42,
    stratify=y
)
print(f"테스트 데이터의 정상 항목 개수 = {y_test.tolist().count("정상")}")
print(f"테스트 데이터의 이상 항목 개수 = {y_test.tolist().count("이상")}")

# 모델 준비 및 학습
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

# 정확도
print("<정확도 분석>")
print(f"학습 정확도 : {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 : {model.score(X_test, y_test) * 100:.2f} %")

# 예측
new_X = pd.DataFrame({
    "온도": [52, 85, 45, 90],
    "진동": [1.2, 4.5, 2.2, 5.0]
})
predictions = model.predict(new_X)

for i in range(len(predictions)):
    print(
        f"온도 : {new_X.iloc[i]["온도"]} 도, "
        f"진동 : {new_X.iloc[i]["진동"]} → "
        f"예측 : {predictions[i]}"
    )




