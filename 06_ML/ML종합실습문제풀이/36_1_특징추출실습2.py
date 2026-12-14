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



