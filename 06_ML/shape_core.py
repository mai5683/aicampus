
import cv2
import numpy as np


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


