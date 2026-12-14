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

# 일단 n_neighbors=3으로 가정하고 K-Fold 교차검증(5겹) 수행

# 최소한의 파이프라인
# model_pipeline = Pipeline([
#     ("add", FunctionTransformer(add_circularity)),     # 원형도 추가
#     ("imputer", SimpleImputer()),                      # 결측치 처리
#     ("scaler", StandardScaler()),                      # 전체 스케일링
#     ("model", KNeighborsClassifier(n_neighbors=3))     # 모델
# ])

# 배우던 방식의 파이프라인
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
    ("model", KNeighborsClassifier(n_neighbors=3))     # 모델
])

# K-Fold 교차검증 후 점수 구하기
scores = cross_val_score(model_pipeline, X, y, cv=5)
# print(scores)
# print(type(scores)) # ndarray

print(f"<k={3}일 때, 교차 검증 결과>")
print(f"평균 = {np.mean(scores)}")
print(f"편차 = {np.std(scores)}")









