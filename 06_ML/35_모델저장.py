"""
지금까지 학습시킨 모델을 저장하고 불러와서 사용할 수 있습니다.
저장된 모델을 불러오면 따로 학습을 시킬 필요 없이 바로 예측이 가능하다.

설치 :
- pip install scikit-learn joblib
- python -m pip install scikit-learn joblib
-> pip freeze > requirements.txt

import joblib 필요

[주요명령]
joblib.dump(모델, 경로) : 학습된 모델을 지정한 경로에 저장
joblib.load(경로) : 지정한 경로에 저장된 모델 불러오기

모델의 확장자는 `.joblib` 이다.
학습된 규칙 및 가중치가 담긴 모델이 저장된다.

[주의사항]
1. 학습할 때와 동일한 이름/순서의 데이터를 사용해야 예측이 된다.
2. 사이킷런이나 joblib 버전이 다르면 오류 발생 가능성이 존재한다.
"""
import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

# 데이터 준비
dataset = load_iris()
X = dataset.data
# y = dataset.target                        # 0, 1, 2
y = dataset.target_names [dataset.target]   # 실제 이름

# 사이킷런 제공 데이터셋은 ndarray 형태라서 이름이 없다.
# 순서만큼이라도 반드시 맞춰야 예측이 가능
# (아니면 DataFrame으로 바꿔서 이름 부여)

# 학습 및 테스트 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 모델 학습과 평가
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

print("<저장 전 모델 지표>")
print(f"테스트 정확도 : {model.score(X_test, y_test) * 100:.2f} %")

# 예측 대신 모델 저장
# 일반적으로 학습모델들은 `models` 폴더에 저장한다.
from pathlib import Path
model_folder = Path(__file__).resolve().parent / "models"   # 저장 위치
model_folder.mkdir(exist_ok=True)

model_path = model_folder / "iris_forest.joblib"    # 저장될 파일명

# 모델 저장 명령 (파이프라인도 동일하게 저장 가능)
joblib.dump(model, model_path)
print("학습된 모델 저장 완료")
print("─" * 60)


# -------------------------------------------------------
# 원래는 더 이상의 코드가 필요하지 않지만...
# 저장 전/후 모델의 상태가 같음을 증명하기 위해 코드 추가
# -------------------------------------------------------

# 경로는 이미 다 작성되어 있으니 바로 모델을 불러오자.
loaded_model = joblib.load(model_path)

# 저장 전 모델(model)과 불러온 후 모델(loaded_model)의 지표와 에측 비교
predictions_before = model.predict(X_test)
predictions_after = loaded_model.predict(X_test)

print("<저장 전 모델의 지표>")
print(classification_report(y_test, predictions_before))
print("<저장 후 모델의 지표>")
print(classification_report(y_test, predictions_after))

new_X = [
    [5.1, 3.5, 1.4, 0.2],
    [6.7, 3.0, 5.2, 2.3]
]
new_y_before = model.predict(new_X)
new_y_after = loaded_model.predict(new_X)

print("<저장 전 모델의 예측>")
print(new_y_before)
print("<저장 후 모델의 예측>")
print(new_y_after)


