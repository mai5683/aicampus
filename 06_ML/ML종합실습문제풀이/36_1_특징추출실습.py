"""
종합 실습 문제 풀이

문제 : https://gist.github.com/hiphop5782/83dc64c246cfbe91913e14c9cb445f8e

EDA :
- Exploratory Data Analysis (탐색적 데이터 분석)
- 본격적인 모델 학습 및 전처리 전에 데이터 구조 패턴하는 초기 작업
- 대표적으로 시각화, 상관관계 분석, 결측치 확인, 이상치 확인, ...
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from pathlib import Path
import cv2
from fontTools.pens import perimeterPen

# 공통 디자인 설정
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae Taom",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.2,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.figsize": (7, 6),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# 1차 목표 : data/shapes/train/circle/001.png 읽어서 정보 추출하기

# 파일 정보를 설정
root_folder = Path(__file__).resolve().parent / "data/shapes"
train_folder = root_folder / "train"
circle_folder = train_folder / "circle"
image_path = circle_folder / "001.png"

# opencv로 읽어서 전처리 (이미지는 있다고 가정)
# image = cv2.imread(image_path) # 파일명이 아스키코드일 경우만 가능
image = cv2.imdecode( # 파일명이 유니코드여도 가능
    np.fromfile(str(image_path), dtype=np.uint8),
    cv2.IMREAD_COLOR
)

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
print("윤곽선 개수", len(contours))
# 윤곽선이 없다면 문제가 있는 것
if len(contours) == 0:
    # print("윤곽선이 존재하지 않습니다")
    # exit(1)
    raise SystemError("윤곽선이 존재하지 않습니다")

# 윤곽선 정보를 이용해서 문제에서 요구하는 값들을 추출
# - area : 윤곽선 면적 (cv2.contourArea)
# - perimeter : 윤곽선 둘레 (cv2.arcLength)
# - aspect_ratio : 외접 사각형 너비 / 높이 (cv2.boundingRect)
# - vertexes : 근사 꼭짓점 개수 (len(cv2.approxPolyDP(contour, 0.03 * perimeter, True)))
# - label : 도형 폴더 이름 (circle, rectangle, triangle, pentagon)
# contour = contours[0] # 첫 번째 윤곽선이라고 가정
contour = max(contours, key=cv2.contourArea) # 면적이 가장 큰 윤곽선 추출

area = cv2.contourArea(contour) # 추출된 윤곽선에 대한 면적
perimeter = cv2.arcLength(contour, True) # 둘레
if area <= 0 or perimeter <= 0:
    raise SystemError("윤곽선에 이상이 있습니다")

x, y, width, height = cv2.boundingRect(contour) # 위치/크기
aspect_ratio = width / height # 종횡비 (폭/높이)

# 다각형의 모서리를 최대한 제거하는 명령 (허용오차 = 둘레의 3%로 설정)
approx = cv2.approxPolyDP(contour, 0.03 * perimeter, True)
vertexes = len(approx)

# 최종 정보 출력
print("도형 분석 결과")
print(f"면적 : {area}")
print(f"둘레 : {perimeter}")
print(f"종횡비 : {aspect_ratio}")
print(f"꼭지점 : {vertexes}개")
print(f"꼭지점 : {len(contour)}개")




