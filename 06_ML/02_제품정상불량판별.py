"""
제품 정상, 불량 판별

제품의 무게(g)와 크기(mm)를 이용하여 정상 제품과 불량 제품을 자동으로 판별하는 머신러닝 프로그램을 작성하시오.
의사결정나무(Decision Tree)를 이용하여 주어진 데이터를 학습하고, 새로운 제품의 정상·불량 여부를 예측하시오.
"""
import numpy as np
from sklearn.tree import DecisionTreeClassifier, export_text


# 1. 입력 데이터 [크기, 무게]
X = [
    [100, 20],
    [102, 21],
    [98, 19],
    [101, 20],
    [160, 35],
    [170, 38],
    [155, 33],
    [180, 40]
]
y = [0, 0, 0, 0, 1, 1, 1, 1]

new_X = [
    [99, 20],
    [175, 39],
    [105, 22]
]

# 2. 모델 생성 및 학습
model = DecisionTreeClassifier(random_state=42)
model.fit(X, y)

# 3. 새로운 제품 결과 예측
result = model.predict(new_X)

# 결과 출력
print("[제품 판별 결과]")
for i in range(len(result)):
    if result[i] == 0:
        print(f"{new_X[i]} → 정상")
    else:
        print(f"{new_X[i]} → 불량")

print("-"*30)

# 4. 학습 기준 출력
print("[학습으로 정해진 기준]")
print(export_text(model, feature_names=["weight", "size"]))

# 5. 분석 결과 시각화
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(
    style="whitegrid",
    palette="pastel",
    font="Malgun Gothic",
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
        "figure.figsize": (8, 5),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# 차트 출력을 위해 데이터 변환
np_X = np.array(X)
np_y = np.array(y)

# 산점도 생성
chart = sns.scatterplot(
    x = np_X[:, 0],
    y = np_X[:, 1],
    s = 100,
    hue = np_y,
    palette = {0:"blue", 1:"red"}
)

# 차트 꾸미기
chart.set_title("제품 정상·불량 분포", fontsize=25)
chart.set_xlabel("무게(g)")
chart.set_ylabel("크기(mm)")
handles, labels = chart.get_legend_handles_labels()   # 기존 정보
chart.legend(title="판정 결과", labels=[""])
chart.grid(True)

plt.show()



