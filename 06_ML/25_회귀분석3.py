"""
회귀분석 (Linear Regression)

정해진 종류를 예측하는 분류와 달리 연속적인 수치를 예측하는 방식(알고리즘)
분류와 목표도 다르고, 지표도 다르고, 방법도 다르다
"""

# 데이터 준비
# - 특징(X) : 기계 가동 시간 (H)
X = [
    [1], [2], [3], [4], [5],
    [6], [7], [8], [9], [10]
]

# - 정답(y) : 생산비용 (KRW)
y = [12, 18, 25, 29, 36, 42, 47, 53, 61, 65]

# - 질문 : 3.5시간, 7.5시간, 12시간 가동 시 예상 비용은?
new_X = [
    [3.5], [7.5], [12]
]

# 차트로 만들어서 규칙을 찾아보자!
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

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

# 차트 생성을 위한 DataFrame 생성
np_X = np.array(X)
df_X = pd.DataFrame({
    "가동시간" : np_X[:, 0],
    "생산비용" : y
})
print(df_X)

# Seaborn에서 제공하는 회귀선 출력 기능 사용
# - 학습의 개념이 아니라 편하게 보기 위한 임시 방편
chart = sns.regplot(
    data=df_X,
    x="가동시간",
    y="생산비용",
    ci=None, #회귀선의 신뢰구간 표시 안함
    scatter_kws={"color":"black", "s":40, "label":"실제 측정값"},
    line_kws={"color":"red", "linewidth":1, "label":"예상 회귀선"}
)
chart.set_title("원본 데이터", fontsize=25)
chart.set_xlabel("기계 가동 시간(H)", fontsize=20)
chart.set_ylabel("생산 비용 (만원)", fontsize=20)
chart.set_xlim(0, 14)
chart.set_ylim(0, 100)

plt.tight_layout()
plt.show()


