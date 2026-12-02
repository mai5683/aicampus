"""
CSV 데이터를 읽어와 학습에 사용

CSV를 DataFrame 형태로 읽어와서 X, y로 분할 후 학습 진행

[전체 흐름]
CSV 읽기 → DataFrame 생성 → X, y 분리 → 학습/테스트 분리 → 평가
"""

from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

data_folder = Path(__file__).resolve().parent / "data"
csv_file = data_folder / "product_size.csv"

# csv 읽어서 DataFrame 만들기
df = pd.read_csv(csv_file, encoding="utf-8-sig")
# print(df, "\n")

# 데이터 준비
# (주의) 제품번호는 입력이 아닙니다 (식별값)
X = df[["무게", "크기"]] #DataFrame인데 되나?
y = df["종류"] #Series인데 되나?

print("X의 형태", X.shape)
print("Y의 형태", y.shape)

# 학습 및 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size = 0.25, random_state=42, stratify=y
)

# 모델 학습과 평가
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

print(f"학습 정확도 : {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 : {model.score(X_test, y_test) * 100:.2f} %")

# 예측
# - 예측을 위한 입력도 DataFrame이어야 한다
new_X = pd.DataFrame({
    "무게": [113, 328],
    "크기": [22, 53]
})

predictions = model.predict(new_X) #DataFrame인데 예측이 될까?

for i in range(len(predictions)):
    print(
        f"무게 : {new_X.iloc[i]["무게"]}g, "
        f"크기 : {new_X.iloc[i]["크기"]}cm → "
        f"예측 결과 : {predictions[i]}"
    )

