"""
비지도 학습

정답을 알려줘서 학습시키는 지도학습과 다르게
데이터만 주고 유사한 것끼리 묶게 만드는 방식

대표적인 학습 방법 : K-means 군집화(Clustering)
"""
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 정답 없는 데이터를 준비
df = pd.DataFrame({
    "무게": [
        100, 110, 105, 115,
        300, 320, 310, 330,
        600, 620, 610, 630
    ],
    "크기": [
        20, 22, 21, 23,
        50, 52, 51, 53,
        80, 82, 81, 83
    ],
    # "판정": ["작은", "작은"]    # 정답 없음
})

# 특징 추출
X = df[["무게", "크기"]]    # 사실상 지금은 같음

# 표준화
# K-means도 KNN처럼 거리 기반이므로 단위를 맞춰야 함.
scaler = StandardScaler()

# 학습, 테스트 분리는 생략한 상태
X_scaled = scaler.fit_transform(X)

# 모델 생성
# - n_clusters에 설정한 개수만큼 그룹을 나눈다.
# - n_init에 설정한 횟수만큼 중심을 랜덤배치해서 그룹을 나눈다.
model = KMeans(
    random_state=42,
    n_clusters=3,
    n_init=10,
    # init="random",  # 초기화 방법 (random, k-means++, 등)
)

# 학습 (y는 없어서 못 넣는다.)
model.fit(X_scaled)

# 학습된 결과 분석
result = df.copy()
result["그룹"] = model.labels_    # 분류된 그룹의 결과

print("<군집화 결과>")
print(result, "\n")

# (추가) 시각화 전 각 중심의 좌표를 추출
# - 추출하면 표준화 처리된 값이 나오므로 역변환 필요
# print(model.cluster_centers_)
# print(type(model.cluster_centers_))
centers = scaler.inverse_transform(
    model.cluster_centers_
)
print(centers)
print(type(centers))


# 시각화(산점도)
import matplotlib.pyplot as plt
import seaborn as sns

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

chart = sns.scatterplot(
    data=result,
    x="무게",
    y="크기",
    hue="그룹",   # 그룹별로 다른 색상
    palette="Set1",
    marker="X",
    s=100,
)

# 중심좌표(centers)도 출력
sns.scatterplot(
    x=centers[:, 0],    # 앞쪽 좌표들
    y=centers[:, 1],    # 뒤쪽 좌표들
    color="black",
    s=100,
    marker="o",
    label="군집 중심",
    ax=chart
)

plt.tight_layout()
plt.show()



