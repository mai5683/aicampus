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

# 원래대로라면 폴더별로 .iterdir()을 통해서 반복을 해야하지만...
# 폴더가 많기 때문에 코드가 조잡해질 가능성이 크므로
# 기준 폴더에서 한방에 조회하는 방법을 사용
images = list(train_folder.glob("*/*.png")) # 바로 아래 있는 폴더만
# images = list(train_folder.glob("**/*.png")) # 안에 있는 폴더 전체

# 파일 명 순으로 정렬
images.sort()

for image_path in images:
    # image_path의 소속 = 폴더(부모)의 이름 = 도형의 종류
    print(image_path.parent.name)
    print(image_path)

    # 안전장치(1) : 파일이 없는 경우를 skip
    if not image_path.is_file():
        continue

    # 예제 1번에서 image_path를 분석하는 내용을 붙여넣기
    # opencv로 읽어서 전처리 (이미지는 있다고 가정)
    # image = cv2.imread(image_path) # 파일명이 아스키코드일 경우만 가능
    image = cv2.imdecode(  # 파일명이 유니코드여도 가능
        np.fromfile(str(image_path), dtype=np.uint8),
        cv2.IMREAD_COLOR
    )

    # 안전장치(2) : 이미지가 없는 경우도 skip
    if image is None:
        continue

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
    # 안전장치(3) - 윤곽선이 없다면 문제가 있는 것이므로 skip 처리
    if len(contours) == 0:
        continue

    # 윤곽선 정보를 이용해서 문제에서 요구하는 값들을 추출
    # - area : 윤곽선 면적 (cv2.contourArea)
    # - perimeter : 윤곽선 둘레 (cv2.arcLength)
    # - aspect_ratio : 외접 사각형 너비 / 높이 (cv2.boundingRect)
    # - vertexes : 근사 꼭짓점 개수 (len(cv2.approxPolyDP(contour, 0.03 * perimeter, True)))
    # - label : 도형 폴더 이름 (circle, rectangle, triangle, pentagon)
    # contour = contours[0] # 첫 번째 윤곽선이라고 가정
    contour = max(contours, key=cv2.contourArea)  # 면적이 가장 큰 윤곽선 추출

    area = cv2.contourArea(contour)  # 추출된 윤곽선에 대한 면적
    perimeter = cv2.arcLength(contour, True)  # 둘레
    # 안전장치(4) - 둘레나 면적에 문제가 있다면 skip
    if area <= 0 or perimeter <= 0:
        continue

    x, y, width, height = cv2.boundingRect(contour)  # 위치/크기
    aspect_ratio = width / height  # 종횡비 (폭/높이)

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



