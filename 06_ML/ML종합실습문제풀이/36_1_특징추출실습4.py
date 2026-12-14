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

# 특징을 저장하기 위한 리스트 생성
records = []

for image_path in images:
    # image_path의 소속 = 폴더(부모)의 이름 = 도형의 종류
    # print(image_path.parent.name)
    # print(image_path)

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
    # print("윤곽선 개수", len(contours))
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

    # 최종 정보를 Dictionary로 만들어서 records에 추가
    records.append({
        "area": area,
        "perimeter": perimeter,
        "aspect_ratio": aspect_ratio,
        "vertexes": vertexes,
        "label": image_path.parent.name # 정답 = 폴더명
    })

# 반복이 끝나고 데이터 분석
df = pd.DataFrame(records) # 리스트를 데이터프레임으로 변경

# 데이터 상태 확인
print("<데이터 확인>")
# print(df, "\n")
print(f"도형 종류 = {df["label"].nunique()}", "\n")
print(f"도형별 개수 = {df["label"].value_counts()}", "\n")

# CSV 저장
# csv_path = root_folder / "shape_features.csv"
csv_path = Path(__file__).resolve().parent / "shape_features.csv"
df.to_csv(csv_path, index=False, encoding="utf-8-sig")
print(f"CSV 저장 완료 : {csv_path}", "\n")

# EDA
# - 원형도를 추가하여 분석하세요
# - 원형도(둥근 정도) = (4 * 원주율 * 면적) / 둘레²
df_eda = df.copy()
df_eda["circularity"] = (4 * np.pi * df_eda["area"]) / (df_eda["perimeter"] ** 2)

# 상관관계 분석 시키기 (피어슨 상관계수)
corr = df_eda.corr(numeric_only=True)

print("<상관계수 행렬>")
print(corr.round(2), "\n")

# 서브플롯을 사용하여 상관관계 히트맵과 도형별 원형도 분포를 한번에 그리기
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# (좌) 히트맵
chart = sns.heatmap(
    corr,
    annot=True, fmt=".2f",
    cmap="RdBu_r",
    vmin=-1, center=0, vmax=1,
    square=True,
    ax=axes[0] #배치될 위치
)
chart.set_title("특징별 상관관계 히트맵", fontsize=20)

# (우) 원형도
chart = sns.barplot(
    data=df_eda, #DataFrame(x, y로 데이터 컬럼명 지정 필요)
    x="label",
    y="circularity",
    estimator="mean",
    errorbar="sd",
    hue="label",
    ax=axes[1]
)
chart.set_title("도형별 원형도 비교", fontsize=20)

plt.tight_layout()
plt.show()



