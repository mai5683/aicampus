"""
최적의 K값 찾기

문제 : https://gist.github.com/hiphop5782/83dc64c246cfbe91913e14c9cb445f8e
"""

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, FunctionTransformer


# 커스텀 전처리 함수
def add_circularity(data):
    copy = data.copy()
    copy["circularity"] = (4 * np.pi * copy["area"]) / (copy["perimeter"] ** 2)
    return copy

# CSV 불러와서 특징(X)과 정답(y) 분리
root_folder = Path(__file__).resolve().parent #ML 폴더
csv_path = root_folder / "data" / "shape_features.csv"

# 안전장치 - 파일 없는 경우
# if not csv_path.exists(): # 있기만 하면 됨 (폴더든 파일이든)
if not csv_path.is_file(): # 반드시 파일이어야 함
    raise SystemError("파일이 존재하지 않습니다")

# csv를 읽어와서 DataFrame으로 변환
df = pd.read_csv(csv_path, encoding="utf-8-sig")
# print(df, "\n")

# 컬럼 미리 지정
feature_names = ["area", "perimeter", "aspect_ratio", "vertexes"]
num_cols = ["area", "perimeter", "aspect_ratio", "vertexes", "circularity"]
# cat_cols = []

# 특징 및 정답 분리
X = df[feature_names]
y = df["label"]

n_list = range(2, 30, 1)
# mean_list = []
# std_list = []
mean_list = np.array([])
std_list = np.array([])
for n in n_list:
    model_pipeline = Pipeline([
        ("add", FunctionTransformer(add_circularity)),     # 원형도 추가
        ("prep", ColumnTransformer(                        # 컬럼을 나눠 처리해야 할 때
            transformers=[
                ("num", Pipeline([                         # 숫자 컬럼들
                    ("imputer", SimpleImputer()),          # 결측치 처리
                    ("scaler", StandardScaler()),          # 스케일링
                ]), num_cols),
                # ("cat", Pipeline([]), cat_cols)          # 범주형 컬럼들
            ],
            verbose_feature_names_out=False,
        )),
        ("model", KNeighborsClassifier(n_neighbors=n))     # 모델
    ])

    # K-Fold 교차검증 후 점수 구하기
    scores = cross_val_score(model_pipeline, X, y, cv=5)
    # print(scores)
    # print(type(scores)) # ndarray

    # 데이터 추가
    # mean_list.append(np.mean(scores))
    mean_list = np.append(mean_list, np.mean(scores))
    # std_list.append(np.std(scores))
    std_list = np.append(std_list, np.std(scores))

# 하한선을 계산하여 베스트 값을 추출
low_list = mean_list - std_list
best_idx = np.argmax(low_list) # 최고값 위치 추출
best_k = n_list[best_idx] # 최적의 k값
best_value = low_list[best_idx] # 최고의 값 (평균-편차)

print("<최적의 K 탐색 결과>")
print(f"K = {best_k}")
print(f"정확도 = {best_value}")

# 시각화 처리 (라인 + 산점도)
import matplotlib.pyplot as plt
import seaborn as sns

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

chart = sns.lineplot(
    x=n_list,       #설정된 n의 범위
    y=low_list,     #계산한 정확도 하한신뢰선
    marker="o",
    linewidth=2,
    color="black",
    label="5-Fold 정확도"
)
sns.scatterplot(
    x=[best_k],
    y=[best_value],
    color="red",
    marker="X",
    s=120,
    label="최적의 K",
    zorder=9,
    ax=chart
)

chart.set_title("K-Fold 교차 검증 결과", fontsize=25)
chart.set_ylim(0, 1)

plt.tight_layout()
plt.show()



