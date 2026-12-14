"""
도형 예측 실습

문제 : https://gist.github.com/hiphop5782/83dc64c246cfbe91913e14c9cb445f8e
"""

from pathlib import Path

import cv2
import joblib
import numpy as np
import pandas as pd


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

# 폴더 전체에 대한 예측
image_files = predict_folder.glob("*.png") # 예측폴더의 PNG 가져오세요!
image_files = list(image_files) # 정렬을 위해 list 변경
image_files.sort() # 이름 오름차순 정렬 수행

# 결과 수집 및 CSV 저장
single_records = []

for image_path in image_files:
    # 파일이 존재하지 않는 경우를 스킵 처리
    if not image_path.is_file():
        continue

    image = cv2.imdecode(
        np.fromfile(str(image_path), dtype=np.uint8),
        cv2.IMREAD_COLOR
    )

    # 이미지가 읽히지 않았다면 스킵 처리
    if image is None:
        continue

    # 전처리 및 특징 추출
    # 전처리 (흑백변환 → 이진화 → 외곽 테두리 추출)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(
        gray, 127, 255, cv2.THRESH_BINARY
    )
    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    # 윤곽선 검출이 이루어지지 않은 경우도 스킵 처리
    if len(contours) == 0:
        continue

    # 가장 큰 윤곽선 추출
    contour = max(contours, key=cv2.contourArea)

    # 윤곽선을 이용해서 필요한 정보들을 구한다
    area = cv2.contourArea(contour)  # 추출된 윤곽선에 대한 면적
    perimeter = cv2.arcLength(contour, True)  # 둘레
    x, y, width, height = cv2.boundingRect(contour)  # 위치/크기
    aspect_ratio = width / height  # 종횡비 (폭/높이)
    approx = cv2.approxPolyDP(contour, 0.03 * perimeter, True)
    vertexes = len(approx) # 꼭지점 개수

    # dict 형태로 포장한 뒤 DataFrame화 시켜서 처리
    features = {
        "area": area,
        "perimeter": perimeter,
        "aspect_ratio": aspect_ratio,
        "vertexes": vertexes
    }
    # 주의 : list를 넣거나 dict일 때는 항목이 list여야 한다
    new_X = pd.DataFrame([features])
    # print(new_X)

    # 예측 및 확신도(%) 추출
    prediction = model_pipeline.predict(new_X)[0] # 예측
    confidence = model_pipeline.predict_proba(new_X)[0].max() * 100 # 확신도(%)

    # 현재 예측에 대한 평균 거리 추가
    # - Pipeline에서는 모델의 정보를 확인할 수 없다 (주요 명령만 가능하다)
    # - named_steps로 모델을 꺼내서 정보를 확인해야 한다
    # distances, _ = model_pipeline.kneighbors(new_X) # 안됨
    # distances, _ = model_pipeline.named_steps["model"].kneighbors(new_X) # 안됨(전처리 필요)

    # KNN의 예측 정보를 읽으려면 예측할 때와 동일하게 전처리된 값을 넣어야 하는데...

    # (1) 전처리 과정을 내가 직접 찾아서 적용시키는 방법
    # new_X_added = model_pipeline.named_steps["add"].transform(new_X) # 항목 추가
    # new_X_scaled = model_pipeline.named_steps["scaler"].transform(new_X_added) # 스케일링

    # (2) 모델(-1) 전까지의 모든 과정을 불러와서 한방에 처리하는 방법
    new_X_scaled = model_pipeline[:-1].transform(new_X) # model 제외한 모든단계를 수행한 결과
    distances, _ = model_pipeline.named_steps["model"].kneighbors(new_X_scaled) # 거리정보

    mean_dist = np.mean(distances) # 평균 거리

    # ---------------------------------------------------------
    # unknown 상태 처리 추가 (confidence 70 미만 or 평균거리 2.0 이상)
    # ---------------------------------------------------------
    if confidence < 70 or mean_dist >= 2.0:
        final_prediction = "unknown"
    else:
        final_prediction = prediction

    # 정보 추가
    single_records.append({
        # "filename": str(image_path),  # 전체 경로
        "filename": image_path.name,    # 파일명
        "prediction": prediction,       # 첫 예측 결과
        "final_prediction": final_prediction,# 최종 예측 결과
        "confidence": confidence,       # 확신도(%)
        "mean_dist": mean_dist          # KNN 이웃 평균 거리
    })

    # print(f"파일명 = {image_path.name}")
    # print(f"예측 = {prediction}")
    # print(f"확신도 = {confidence}%")

# DataFrame으로 변경한 뒤 csv 저장
df_single = pd.DataFrame(single_records)
# print(df_single, "\n")

csv_single = output_folder / "predictions.csv"
df_single.to_csv(csv_single, index=False, encoding="utf-8-sig")
print("단일 예측 결과 저장 완료")

# 다중 도형에 대한 예측


