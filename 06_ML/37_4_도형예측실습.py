
import cv2
import joblib
import pandas as pd

from pathlib import Path
from shape_core import (
    preprocess_image, find_contours, extract_features,
    predict_shape, draw_prediction
)


# -------------------------------------------------------------------
# 학습 모델 불러오기
# -------------------------------------------------------------------
base_dir = Path(__file__).resolve().parent
models_dir = base_dir / "models"
model_path = models_dir / "shape_knn.joblib"

print("<학습 모델 불러오기>")

if model_path.is_file():
    model_data = joblib.load(model_path)

    model_pipe = model_data["model"]
    feature_names = model_data["raw_features"]
    best_k = model_data["best_k"]

    print("[완료] 학습 모델을 불러왔습니다.")
    print(f"입력 특징 : {feature_names}")
    print(f"최적 K값 : {best_k}")
    print(f"파일 경로 : {model_path}")

else:
    print("[오류] 학습 모델을 불러오지 못했습니다.")
    print(f"파일 경로 : {model_path}")
    exit()

print("─" * 60)


# -------------------------------------------------------------------
# 이미지 및 결과 저장 경로 설정
# -------------------------------------------------------------------
# 이미지 불러오기 경로
data_dir = base_dir / "data"
shapes_dir = data_dir / "shapes"
predict_dir = shapes_dir / "predict"
predict_multi_dir = shapes_dir / "predict_multi"

# 결과 저장 경로
output_dir = base_dir / "output"
output_predict_dir = output_dir / "predict"
output_multi_dir = output_dir / "predict_multi"
result_csv_path = output_dir / "predictions.csv"

# 결과 저장 폴더 생성
output_predict_dir.mkdir(parents=True, exist_ok=True)
output_multi_dir.mkdir(parents=True, exist_ok=True)


# -------------------------------------------------------------------
# 단일 도형 이미지 분석
# -------------------------------------------------------------------
# 예측할 PNG 이미지 경로 수집
# image_paths = predict_dir.glob("*.png")
# image_paths = sorted(image_paths)
image_paths = sorted(predict_dir.glob("*.png"))

# print(image_paths)          # 이미지 경로 목록 확인
# print(len(image_paths))     # 이미지 개수 확인

results = []    # 예측 결과를 저장할 리스트

print("<단일 도형 이미지 예측 결과>")

for image_path in image_paths:
    image = cv2.imread(str(image_path))    # 이미지 경로를 문자열로 변환하여 불러오기

    if image is None:
        print(f"[오류] 이미지 불러오기 실패 : {image_path.name}")
        continue

    binary = preprocess_image(image)    # 이미지 전처리 및 이진화
    contours = find_contours(binary)    # 윤곽선 검출
    # print(f"{image_path.name} : 윤곽선 {len(contours)}개")

    if len(contours) == 0:
        print(f"[오류] 윤곽선 검출 실패 : {image_path.name}")
        continue

    contour = max(contours, key=cv2.contourArea)   # 가장 큰 윤곽선 선택
    features = extract_features(contour)           # 기본 특징 4개 추출

    # 도형 예측 및 unknown 판정
    pred_label, confidence, mean_dist = predict_shape(
        features, model_pipe, feature_names
    )

    # 예측 결과 출력
    print(
        f"{image_path.name} : {pred_label:<10} | "
        f"꼭짓점 : {features['vertexes']:>2}개 | "
        f"확신도 : {confidence:>6.2f}% | "
        f"평균 거리 : {mean_dist:>8.4f}"
    )

    # 외접 사각형 및 예측 라벨 표시
    image = draw_prediction(image, contour, pred_label)

    # 예측 결과 이미지 저장
    save_path = output_predict_dir / image_path.name

    if not cv2.imwrite(str(save_path), image):
        print(f"[오류] 이미지 저장 실패 : {save_path.name}")

    # CSV 파일에 저장할 예측 결과 추가
    results.append({
        "filename": image_path.name,
        "vertexes": features["vertexes"],
        "mean_dist": mean_dist,
        "pred_label": pred_label,
        "confidence": confidence
    })

print("─" * 60)


# -------------------------------------------------------------------
# 단일 도형 예측 결과 CSV 저장
# -------------------------------------------------------------------
df_result = pd.DataFrame(results)
df_result.to_csv(result_csv_path, index=False, encoding="utf-8-sig")

print("<단일 도형 예측 결과 저장>")
print(f"분석한 이미지 : {len(results)}개")
print(f"이미지 저장 경로 : {output_predict_dir}")
print(f"CSV 저장 경로 : {result_csv_path}")
print("─" * 60)


# -------------------------------------------------------------------
# 다중 도형 이미지 분석
# -------------------------------------------------------------------
multi_image_paths = sorted(predict_multi_dir.glob("*.png"))

print("<다중 도형 이미지 예측 결과>")

for image_path in multi_image_paths:
    image = cv2.imread(str(image_path))

    if image is None:
        print(f"[오류] 이미지 불러오기 실패 : {image_path.name}")
        continue

    binary = preprocess_image(image)    # 이미지 전처리 및 이진화
    contours = find_contours(binary)    # 윤곽선 검출

    # 도형 종류별 개수를 저장할 딕셔너리
    counts = {
        "circle": 0,
        "rectangle": 0,
        "triangle": 0,
        "pentagon": 0,
        "unknown": 0
    }

    for contour in contours:

        # 면적이 300 미만인 윤곽선 제외
        if cv2.contourArea(contour) < 300:
            continue

        # 도형의 기본 특징 4개 추출
        features = extract_features(contour)

        # 도형 예측 및 unknown 판정
        pred_label, confidence, mean_dist = predict_shape(
            features, model_pipe, feature_names
        )

        # 예측한 도형의 개수 증가
        counts[pred_label] += 1

        # 외접 사각형 및 예측 라벨 표시
        image = draw_prediction(image, contour, pred_label)

    # 이미지별 도형 종류 및 개수 출력
    print(f"[{image_path.name}]")

    for label, count in counts.items():
        print(f"{label:<10} : {count:>2}개")

    print(f"전체 도형 개수 : {sum(counts.values())}개")
    print("─" * 60)

    # 예측 결과 이미지 저장
    save_path = output_multi_dir / image_path.name

    if not cv2.imwrite(str(save_path), image):
        print(f"[오류] 이미지 저장 실패 : {save_path.name}")

print("<다중 도형 예측 결과 저장>")
print(f"이미지 저장 경로 : {output_multi_dir}")
print("─" * 60)


# -------------------------------------------------------------------
# 추가 질문 1
# -------------------------------------------------------------------
# unknown으로 걸러진 이미지는 어떤 파일이며,
# 직접 열어봤을 때 어떤 모양이었나요?

# : 009.png 파일이며, 직접 이미지를 열어보니 별 모양이었다.
#   예측 확신도는 100%였지만 이웃 평균 거리가 4.5406으로
#   설정한 기준인 2.0 이상이었기 때문에 unknown으로 분류되었다.
#   실제 결과 이미지에서도 별 모양에 빨간색 사각형이 그려져 있고
#   unknown이라는 글자가 표시된 것을 확인할 수 있었다.
#   다중 도형 이미지인 multi_03.png에서도
#   별 모양의 도형이 unknown으로 분류된 것을 확인하였다.

# -------------------------------------------------------------------
# 추가 질문 2
# -------------------------------------------------------------------
# KNN에서 확신도(predict_proba)만 보지 않고
# 이웃 거리(kneighbors)를 함께 확인하면
# 미학습 도형을 더 잘 걸러낼 수 있는 이유는 무엇인가요?

# : KNN은 학습하지 않은 도형이 들어오더라도
#   기존에 학습했던 도형 중 하나로 예측하기 때문이다.
#   특히 이번 실습에서는 K값이 1이기 때문에
#   가장 가까운 이웃 하나를 기준으로 예측하여 확신도가 100%로 나타난다.

#   하지만 확신도가 100%라고 해서 반드시 올바르게 예측한 것은 아니다.
#   이웃 거리도 함께 확인하면
#   새로운 도형이 기존에 학습했던 도형과 얼마나 비슷한지 판단할 수 있다.
#   따라서 확신도가 높더라도 이웃 거리가 너무 멀다면 unknown으로 분류하여
#   학습하지 않은 도형이 기존 도형으로 잘못 분류되는 것을 줄일 수 있다.


