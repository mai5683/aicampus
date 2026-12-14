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

# 수집 후 확인
for i in range(len(mean_list)):
    print(
        f"평균 = {mean_list[i]} , "
        f"편차 = {std_list[i]}"
    )


    