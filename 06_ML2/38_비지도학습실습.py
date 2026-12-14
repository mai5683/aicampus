"""
# 머신러닝 실습 : 카페 고객 이용 유형 묶기 (K-means 군집화)

고객의 월 방문 횟수와 월 구매금액을 이용해 이용 패턴이 비슷한 고객끼리 묶으세요.

[데이터]
- 방문횟수 : 한 달 동안 방문한 횟수 (단위: 회)
- 구매금액 : 한 달 동안 구매한 금액 (단위: 원)

고객 유형이라는 정답 y는 제공하지 않습니다.
"""


import pandas as pd
import seaborn as sns

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Seaborn 테마와 Windows 한글 폰트(맑은 고딕) 설정
sns.set_theme(
    style="whitegrid",
    font="Malgun Gothic",
    rc={"axes.unicode_minus": False},
)

df = pd.DataFrame({
    "고객번호": [
        "C001", "C002", "C003", "C004",
        "C005", "C006", "C007", "C008",
        "C009", "C010", "C011", "C012"
    ],
    "방문횟수": [
        1, 2, 1, 2,
        5, 6, 5, 7,
        12, 14, 13, 15
    ],
    "구매금액": [
        5000, 9000, 6000, 11000,
        30000, 36000, 32000, 40000,
        85000, 100000, 92000, 110000
    ]
})

# 아래에 코드를 작성하세요.
#[요구사항]
# 1. 방문횟수와 구매금액을 X로 선택하세요. (고객번호 제외)
X = df[["방문횟수", "구매금액"]]

# 2. StandardScaler로 표준화하세요.
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 3. KMeans로 그룹을 3개 만드세요.
#     - n_clusters=3, random_state=42, n_init=10
model = KMeans(
    random_state=42,
    n_clusters=3,
    n_init=10
)
model.fit(X_scaled)

# 4. 원본 DataFrame의 사본에 '그룹' 열을 추가하여 출력하세요.
result = df.copy()
result["그룹"] = model.labels_

print(result, "\n")

# 5. 그룹별 방문횟수와 구매금액의 평균을 출력하세요.
print(result.groupby("그룹")[["방문횟수", "구매금액"]].mean(), "\n")

# 6. 군집 중심을 원래 단위(방문횟수, 원)로 복원하여 출력하세요.
centers = scaler.inverse_transform(
    model.cluster_centers_
)
print(centers)

# 7. 그룹별 색상이 다른 산점도와 군집 중심(빨간 X)을 그래프로 표시하세요.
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
    x="방문횟수",
    y="구매금액",
    hue="그룹",   # 그룹별로 다른 색상
    palette="Set2",
    marker="o",
    s=100,
)

# 중심좌표(centers)도 출력
sns.scatterplot(
    x=centers[:, 0],    # 앞쪽 좌표들
    y=centers[:, 1],    # 뒤쪽 좌표들
    color="red",
    s=180,
    marker="X",
    label="군집 중심",
    ax=chart
)

plt.title("카페 고객 이용 유형 군집화")
plt.tight_layout()
plt.show()


# [생각할 문제] (코드 맨 아래 주석으로 작성)
# 1. 표준화 없이 계산하면 어떤 특징의 숫자가 거리 계산을 지배하게 되나요?
# 2. 그룹 0은 반드시 방문이 가장 적은 고객인가요?
# 3. 이 결과만으로 고객의 만족도를 알 수 있나요?