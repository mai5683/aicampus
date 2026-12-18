"""
ML 신경망 마지막 예제 (이미지 분류)

숫자가 손글씨 형태로 그려진 이미지를 분류하는 것이 목표

사이킷런에 존재하는 load_digits()로 데이터셋을 불러 온다.

- 이미지 크기를 (8x8)로 만든 소형 데이터이고 0부터 9 중 하나가 써 있다.
- 원래 픽셀은 0~255이지만 여기서는 0~16으로 구성되어 있다.
- 결국에는 이미지도 숫자 배열일 뿐이라는 사실이 중요!

MLPClassifier를 만들어서 값을 예측하도록 구현하는 것이 목표!
"""


from sklearn.datasets import load_digits

# 데이터 불러오기
digits = load_digits()

# 하나만 표시
import matplotlib.pyplot as plt
import seaborn as sns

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

sns.heatmap(
    digits.images[0],   # 맨 처음 이미지
    cmap="gray",
    annot=True,
    fmt=".0f",
    square=True,
)

plt.tight_layout()
plt.show()

