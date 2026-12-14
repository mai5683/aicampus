"""
도형 예측 실습

문제 : https://gist.github.com/hiphop5782/83dc64c246cfbe91913e14c9cb445f8e
"""

from pathlib import Path
import joblib
import numpy as np

# 커스텀 전처리 함수
def add_circularity(data):
    copy = data.copy()
    copy["circularity"] = (4 * np.pi * copy["area"]) / (copy["perimeter"] ** 2)
    return copy

# 1. 저장된 KNN 정보 불러오기
root_folder = Path(__file__).resolve().parent
predict_folder = root_folder / "data" / "shapes" / "predict"
multi_predict_folder = root_folder / "data" / "shapes" / "predict_multi"
model_path = root_folder / "models" / "shape_knn.joblib"
output_folder = root_folder / "output"
output_folder.mkdir(exist_ok=True) # 없으면 생성

# 안전 장치 - 모델이 없으면 중지
if not model_path.is_file():
    raise SystemExit("저장된 모델이 없습니다")

# 모델 불러와서 필요한 정보들을 추출
# (주의) 커스텀 전처리 함수인 add_circularity가 미리 준비되어야 한다
package = joblib.load(model_path)

model_pipeline = package["model"]
feature_names = package["feature_names"]
class_names = package["class_names"]
best_k = package["best_k"]
print("모델 정보를 불러왔습니다")

# 단일 도형에 대한 예측

# 다중 도형에 대한 예측


