
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from shape_core import preprocess_image, find_contours, extract_features


# -------------------------------------------------------------------
# 경로 설정
# -------------------------------------------------------------------
base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"
train_dir = data_dir / "shapes" / "train"

if train_dir.is_dir():
    print("[완료] 학습용 이미지 폴더를 확인했습니다.")
else:
    print("[오류] 학습용 이미지 폴더가 존재하지 않습니다.")
    print(f"확인 경로 : {train_dir}")
    exit()

print("─" * 60)


# -------------------------------------------------------------------
# 도형별 이미지 파일
# -------------------------------------------------------------------
# 도형 종류
labels = ["circle", "rectangle", "triangle", "pentagon"]

feature_list = []

# 도형별 이미지 파일 탐색 - 리스트로 변환, 파일명 기준 정렬
for label in labels:
    shape_dir = train_dir / label
    image_paths = sorted(shape_dir.glob("*.png"))

    print(f"[정보] {label} : {len(image_paths)}장")
    # print(image_paths[0])    # 첫 번째 이미지 경로 확인

    for image_path in image_paths:
        image = cv2.imread(str(image_path))    # openCV로 이미지 읽기

        if image is None:
            print(f"[경고] 이미지 읽기 실패 : {image_path}")
            continue

        # 이미지 전처리
        binary = preprocess_image(image)

        # 윤곽선 검출
        contours = find_contours(binary)
        if len(contours) == 0:
            print(f"[경고] 윤곽선 검출 실패 : {image_path}")
            continue

        # 면적이 가장 큰 윤곽선 선택
        contour = max(contours, key=cv2.contourArea)

        # 특징 추출 및 저장
        features = extract_features(contour)
        features["label"] = label       # 정답(label)에 해당하는 도형 이름 추가
        feature_list.append(features)   # 리스트에 딕셔너리 추가

print("─" * 60)

if feature_list == []:
    print("[오류] 추출된 특징 데이터가 없습니다.")
    exit()
else:
    print("[완료] 이미지 특징 추출이 완료되었습니다.")
    print(f"[정보] 특징 추출 완료 : {len(feature_list)}장")
    print("[정보] 첫번째 추출 데이터")
    print(feature_list[0])

print("─" * 60)


# -------------------------------------------------------------------
# CSV 파일 저장 및 출력
# -------------------------------------------------------------------
df = pd.DataFrame(feature_list)

print("<특징 추출 데이터프레임>")
print(f"[정보] 처음 5행 확인\n{df.head()}")
print(f"[정보] 전체 행 개수 : {df.shape[0]}개")
print(f"[정보] 전체 열 개수 : {df.shape[1]}개")

print("─" * 60)

# 기본 특징 4개와 정답(label)을 CSV 파일로 저장
csv_path = data_dir / "shape_features.csv"
df.to_csv(csv_path, encoding="utf-8-sig", index=False)

print("<CSV 파일 저장>")
print("[완료] 특징 데이터 CSV 파일을 저장했습니다.")
print(f"[정보] 저장 데이터 : {df.shape[0]}개")
print(f"[정보] 저장 경로 : {csv_path}")

print("─" * 60)


# -------------------------------------------------------------------
# EDA - 원형도 계산
# -------------------------------------------------------------------
# 원형도 = (4 × π × 면적) / 둘레²
# 1에 가까울수록 원에 가까운 형태
df["circularity"] = (4 * np.pi * df["area"] / (df["perimeter"] ** 2))
print("<원형도 추가 데이터프레임>")
print(df.head())

print("─" * 60)


# -------------------------------------------------------------------
# 상관계수 행렬
# -------------------------------------------------------------------
num_features = df[["area", "perimeter", "aspect_ratio", "vertexes", "circularity"]]
corr = num_features.corr(method="pearson")

print("<특징 간 상관계수 행렬>")
print(corr.round(4))

print("─" * 60)



# -------------------------------------------------------------------
# 공통 테마
# -------------------------------------------------------------------
sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Binggrae",
    rc={
        "axes.unicode_minus": False,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlepad": 15,
        "axes.labelsize": 12,
        "axes.labelweight": "bold",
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


# -------------------------------------------------------------------
# 상관계수 히트맵
# -------------------------------------------------------------------
plt.figure()
sns.heatmap(
    data=corr,
    annot=True, fmt=".2f",
    vmin=-1, vmax=1, center=0,
    cmap="RdBu",
    square=True,
    linewidths=0.5,
    linecolor="gray",
    annot_kws={"fontweight": "bold"}
)

plt.title("특징 간 상관계수")
plt.xticks(rotation=45, fontweight="bold")
plt.yticks(rotation=0, fontweight="bold")


# -------------------------------------------------------------------
# 도형별 원형도 박스플롯
# -------------------------------------------------------------------
plt.figure()
sns.boxplot(
    data=df,
    x="label",
    y="circularity",
    hue="label",
    legend=False
)

plt.title("도형별 원형도 분포")
plt.xlabel("도형 종류")
plt.ylabel("원형도")
plt.xticks(rotation=0, fontweight="bold")
plt.yticks(rotation=0, fontweight="bold")

plt.show()


# -------------------------------------------------------------------
# 추가 질문 1
# -------------------------------------------------------------------
# 상관계수 행렬에서 가장 높은 양의 상관관계를 보이는 두 특징
# : vertexes(근사 꼭짓점 개수), circularity(원형도)

# 왜 그렇게 나오는가?
# : 상관계수가 0.9164로, 서로 다른 특징 간의 상관계수 중
#   제일 1에 가까우므로 강한 양의 상관관계를 보인다.
#   이 데이터셋에서는 근사 꼭짓점 개수가 많을수록 원 형태에 가까워지며,
#   원형도도 높아지는 경향이 있다.

# -------------------------------------------------------------------
# 추가 질문 2
# -------------------------------------------------------------------
# 상관계수가 매우 높은 특징들이 함께 있을 때(다중공선성),

# 선형 모델에 미치는 영향
# : 예측값이 같거나 비슷하더라도 각 특징의 가중치가 달라질 수 있다.
#   학습 데이터가 조금만 달라져도 가중치가 크게 변할 수 있기 때문에 가중치가 불안정해지고,
#   각 특징이 예측에 얼마나 영향을 미쳤는지 해석하기 어려워진다.

# 거리 기반 모델(KNN)에 미치는 영향
# : 상관관계가 높은 특징들은 서로 비슷한 정보를 가지고 있기 때문에
#   거리 계산에 해당 정보가 중복으로 반영될 수 있다.
#   이로 인해 특정 정보의 영향력이 커지고, 가까운 이웃을 선택하는 과정에 영향을 줄 수 있다.



