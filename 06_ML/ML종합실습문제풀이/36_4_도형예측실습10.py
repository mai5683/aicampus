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

# 다중 도형에 대한 예측
image_files = multi_predict_folder.glob("*.png") # 예측폴더의 PNG 가져오세요!
image_files = list(image_files) # 정렬을 위해 list 변경
image_files.sort() # 이름 오름차순 정렬 수행

for image_path in image_files:
    # 파일별 카운트를 위한 딕셔너리
    count_dict = {
        "pentagon": 0,
        "circle": 0,
        "triangle": 0,
        "rectangle": 0,
        "unknown": 0,
    }

    # 파일이 존재하지 않는 경우를 스킵 처리
    if not image_path.is_file():
        continue

    # 이미지 읽기 (한글 경로 포함)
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

    # predict 때와 달라지는점 : 윤곽선이 여러개라는 사실
    for contour in contours: #윤곽선 개수만큼 반복
        # 여기서 하는 작업이 단일도형예측에서의 파일 1개와 같다

        # 윤곽선을 이용해서 필요한 정보들을 구한다
        area = cv2.contourArea(contour)  # 추출된 윤곽선에 대한 면적

        # 안전장치 - 면적 300 미만은 스킵
        if area < 300:
            continue

        perimeter = cv2.arcLength(contour, True)  # 둘레
        x, y, width, height = cv2.boundingRect(contour)  # 위치/크기
        aspect_ratio = width / height  # 종횡비 (폭/높이)
        approx = cv2.approxPolyDP(contour, 0.03 * perimeter, True)
        vertexes = len(approx)  # 꼭지점 개수

        # dict 형태로 포장한 뒤 DataFrame화 시켜서 처리
        features = {
            "area": area,
            "perimeter": perimeter,
            "aspect_ratio": aspect_ratio,
            "vertexes": vertexes
        }
        # 주의 : list를 넣거나 dict일 때는 항목이 list여야 한다
        new_X = pd.DataFrame([features])

        # 예측 및 확신도(%) 추출
        prediction = model_pipeline.predict(new_X)[0]  # 예측
        confidence = model_pipeline.predict_proba(new_X)[0].max() * 100  # 확신도(%)

        # 현재 예측에 대한 평균 거리 추가
        new_X_scaled = model_pipeline[:-1].transform(new_X)  # model 제외한 모든단계를 수행한 결과
        distances, _ = model_pipeline.named_steps["model"].kneighbors(new_X_scaled)  # 거리정보
        mean_dist = np.mean(distances)  # 평균 거리

        # ---------------------------------------------------------
        # unknown 상태 처리 추가 (confidence 70 미만 or 평균거리 2.0 이상)
        # ---------------------------------------------------------
        if confidence < 70 or mean_dist >= 2.0:
            final_prediction = "unknown"
        else:
            final_prediction = prediction

        # count_dict에 대해 final_prediction에 해당하는 항목을 카운트 증가처리
        count_dict[final_prediction] += 1

        # 최종 결과 요약
        # result = {
        #     # "filename": str(image_path),  # 전체 경로
        #     "filename": image_path.name,    # 파일명
        #     "prediction": prediction,       # 첫 예측 결과
        #     "final_prediction": final_prediction,# 최종 예측 결과
        #     "confidence": confidence,       # 확신도(%)
        #     "mean_dist": mean_dist          # KNN 이웃 평균 거리
        # }
        # print(result)

        # 그림 그리기
        # color = 초록 if 최종예측 != "unknown" else 빨강
        color = (0, 255, 0) if final_prediction != "unknown" else (0, 0, 255)
        x, y, width, height = cv2.boundingRect(contour) # 위에도 있음
        cv2.rectangle(image, (x, y), (x+width-1, y+height-1), color, 2)
        label = f"판정 : {final_prediction} ({confidence:.2f}%)"
        cv2.putText(image, label, (x-20, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    # 다음 파일로 넘어가기 전에 카운트 출력
    print(image_path.name + "에 대한 분석 결과")
    print(count_dict)

    # 파일로 저장하기
    output_multi_folder = output_folder / "predict_multi"  # 저장 위치
    output_multi_folder.mkdir(exist_ok=True)  # 폴더 생성
    # cv2.imwrite(output_multi_folder / image_path.name, image) # ascii 코드 이름만 가능
    success, encoded = cv2.imencode(".png", image)  # 파일명 한글도 가능
    if success:
        encoded.tofile(str(output_multi_folder / image_path.name))



