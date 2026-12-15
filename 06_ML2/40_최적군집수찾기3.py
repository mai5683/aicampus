"""
최적 군집 수 (K) 찾기 (부제 : 엘보우 기법)

그룹 수를 1개부터 차례대로 늘려가면서 군집화 품질 (Inertia)을 측정
가장 적절한 K를 찾는 것이 목표

[핵심 지표 : 이너셔(Inertia, model.inertia_)]
- 각 데이터와 자신이 속한 군집 중심 사이의 거리를 제곱해서 모두 더한 값
- 값이 작을 수록 군집이 촘촘하게 잘 형성되어 있다는 뜻
- K가 커지면 이너셔는 무조건 작아집니다
- 이너셔의 감소폭이 급격하게 줄어드는 구간이 최적의 K로 볼 수 있습니다
"""

import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# 공통 디자인 설정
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

# make_blobs()를 이용해서 연습용 군집화 데이터를 생성
# X, y = make_blobs(옵션)
X, _ = make_blobs(
    n_samples=200,  # 샘플 데이터 수
    centers=4,      # 중심점 수
    cluster_std=0.8,# 군집 내 데이터의 퍼진 정도
    random_state=42,# 랜덤 시드 고정
)

print("<데이터 정보>")
print(X.shape)

# k=1~9 일 때 이너셔(군집 내 거리 제곱합) 측정 후 출력
k_list = range(1,10)
inertia_list = []

for k in k_list:
    # 최소한의 파이프라인 구성
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("model", KMeans(n_clusters=k, n_init=10, random_state=42))
    ])

    # 학습
    pipe.fit(X)

    # 이너셔 정보 확인
    inertia = pipe["model"].inertia_

    inertia_list.append(inertia)

# k_list와 inertia_list로 라인차트 생성
chart = sns.lineplot(
    x=k_list,
    y=inertia_list,
    marker="o",
    color="gray"
)

# 최적 K를 세로선으로 표시
chart.axvline(
    x=4,
    color="red",
    linestyle="--",
    alpha=0.75,
    label="최적의 엘보우 지점 (K=4)"
)

chart.set_title("엘보우 기법을 사용한 최적의 K 찾기")
chart.set_xlabel("군집 개수(K)")
chart.set_ylabel("이너셔(군집 내 거리 제곱합)")
chart.set_xticks(k_list)
chart.legend()

plt.tight_layout()
plt.show()





