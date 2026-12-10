"""
이미 만들어진 models/iris_forest.joblib 를 불러와서 예측
"""

import joblib
from pathlib import Path

model_folder = Path(__file__).resolve().parent / "models"
model_path = model_folder / "iris_forest.joblib"

# 저장된 모델 불러오기
model = joblib.load(model_path)

# 이미 학습이 되어 있으므로 fit()은 무의미하다.

# DataFrame이 아니라면 데이터의 순서를 맞춰야 한다.
new_X = [
    [5.1, 3.5, 1.4, 0.2],
    [6.7, 3.0, 5.2, 2.3]
]

predictions = model.predict(new_X)

print("예측", predictions)




