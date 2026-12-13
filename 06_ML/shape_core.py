
import cv2
import numpy as np
import pandas as pd


# 이미지 전처리 - 이진화
def preprocess_image(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    return binary

# 윤곽선 검출
def find_contours(binary):
    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    return contours

# 특징 추출
def extract_features(contour):
    # 윤곽선 면적
    area = cv2.contourArea(contour)
    # 윤곽선 둘레
    perimeter = cv2.arcLength(contour, True)
    # 외접 사각형 너비 / 높이
    x, y, w, h = cv2.boundingRect(contour)
    aspect_ratio = w / h
    # 근사 꼭짓점 개수
    epsilon = perimeter * 0.03
    approx = cv2.approxPolyDP(contour, epsilon, True)
    vertexes = len(approx)

    # 추출한 특징들 딕셔너리로 반환
    return {
        "area": area,
        "perimeter": perimeter,
        "aspect_ratio": aspect_ratio,
        "vertexes": vertexes
    }


# -------------------------------------------------------------------
# 원형도 파생 특징 함수
# -------------------------------------------------------------------
def add_circularity(data):
    df = data.copy()    # df 복사본 생성
    df["circularity"] = (4 * np.pi * df["area"] / (df["perimeter"] ** 2))
    return df


# -------------------------------------------------------------------
# 도형 예측 및 unknown 판정
# -------------------------------------------------------------------
def predict_shape(features, model_pipe, feature_names):
    # 학습 당시의 특징 순서에 맞춰 DataFrame 생성
    new_X = pd.DataFrame([features], columns=feature_names)

    pred_label = model_pipe.predict(new_X)[0]   # 새로운 도형의 종류 예측
    proba = model_pipe.predict_proba(new_X)[0]  # 도형 종류별 예측 확률 추출
    confidence = proba.max() * 100              # 가장 높은 예측 확률을 백분율로 변환

    # KNN 단계 제외하고, 학습 당시와 동일한 전처리 적용 (원형도 추가 및 표준화)
    X_scaled = model_pipe[:-1].transform(new_X)
    # 파이프라인 내부의 KNN 모델에서 이웃 거리 추출 (인덱스는 사용하지 않음)
    dists, _ = model_pipe.named_steps["knn"].kneighbors(X_scaled)

    mean_dist = dists.mean()                    # 가까운 이웃까지의 평균 거리 계산

    if confidence < 70 or mean_dist >= 2.0:
        pred_label = "unknown"                  # unknown(미학습 도형)으로 판정

    return pred_label, confidence, mean_dist    # 최종 도형 이름, 확신도, 평균 거리 반환


# -------------------------------------------------------------------
# 외접 사각형 및 예측 라벨 표시
# -------------------------------------------------------------------
def draw_prediction(image, contour, pred_label):
    x, y, w, h = cv2.boundingRect(contour)

    # 판정 결과에 따른 색상 지정 (BGR)
    if pred_label == "unknown":
        color = (0, 0, 255)      # 빨간색
    else:
        color = (0, 255, 0)      # 초록색

    # 외접 사각형 그리기
    cv2.rectangle(image, (x, y), (x + w, y + h), color, 2)

    # 예측 라벨 표시
    cv2.putText(
        img=image,
        text=pred_label,
        org=(x, max(15, y - 10)),
        fontFace=cv2.FONT_HERSHEY_SIMPLEX,
        fontScale=0.6,
        color=color,
        thickness=2
    )

    return image


