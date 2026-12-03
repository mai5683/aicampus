"""
# ML 실습 : 동전 정보 분석

파일명 : `11_동전분류.py`

다음 `coins.csv` 파일을 data 폴더에 저장하고 이를 학습시켜 금액을 맞추도록 해보세요
- 테스트 비율 `20%`
- 학습 후 테스트 수행하여 지표 출력
- 분류에 사용된 특징 나열
- 시각화 구현
- 정보 분석
- 혼동 행렬 정보 출력 및 정확도, 정밀도, 재현율, F1점수 출력
"""

from pathlib import Path
import pandas as pd
from numpy.ma.extras import column_stack
from scipy.spatial.transform import rotation
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, classification_report, accuracy_score, \
    precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text


# CSV 불러오기
try:
    data_folder = Path(__file__).resolve().parent / "data"
    df = pd.read_csv(data_folder / "coins.csv", encoding="utf-8")
except Exception as e:
    print("파일이 없습니다")
    exit(1)

# 학습을 위한 데이터 준비
feature_names = [
    "width", "height", "area", "perimeter", "brightness", "brightness_std"
]
X = df[feature_names]
y = df["price"]

# print(X)
# print(y)

# 데이터셋 분리 (학습/테스트)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2,
    random_state=42,
    stratify=y
)
print("X 분리 결과", len(X_train), len(X_test))

# 모델 생성 및 학습
# model = DecisionTreeClassifier(random_state=42, max_depth=3)
model = DecisionTreeClassifier()
model.fit(X_train, y_train)

# ------------------------------------------------------
# 모델 분석
# ------------------------------------------------------
print("<모델 성능 평가>")
print(f"학습 정확도 : {model.score(X_train, y_train) * 100:.2f} %")
print(f"테스트 정확도 : {model.score(X_test, y_test) * 100:.2f} %")

print("<모델 종합 분석>")
print(export_text(model, feature_names=feature_names))
print("최대 깊이", {model.get_depth()})
print("최대 잎사귀 수", {model.get_n_leaves()})
print("전체 노드 개수", model.tree_.node_count)

# 테스트 데이터로 에측 수행
predictions_test = model.predict(X_test)

# ------------------------------------------------------
# 혼동행렬 : 정답지 필요
# ------------------------------------------------------
labels = [10, 50, 100, 500]
print("<혼동 행렬 정보>")
cm = confusion_matrix(y_test, predictions_test, labels=labels)
df_cm = pd.DataFrame(cm, index=labels, columns=labels)
print(df_cm, "\n")

# ------------------------------------------------------
# 혼동행렬의 시각화 (Matplotlib, Seaborn, sklearn)
# ------------------------------------------------------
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
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.ymargin": 0.2,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "figure.figsize": (10, 6),
        "figure.autolayout": True,
        "savefig.dpi": 150
    }
)

# subplot을 사용해서 두 개의 차트를 동시에 출력
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# (1) Seaborn 사용
# 히트맵(Heatmap)을 이용해서 혼돈행렬을 시각화
chart = sns.heatmap(
    cm,             # 히트맵을 표시할 데이터
    annot=True,          # 수치 표시
    fmt="d",             # 수치 형식 지정
    cmap="Blues",        # 색상 세트 지정
    xticklabels=labels,  # X축 라벨
    yticklabels=labels,  # Y축 라벨
    linewidths=1,        # 경계선 두께
    linecolor="gray",    # 경계선 색상
    square=True,         # 정사각형으로 영역 표시
    # 서브플롯으로 배치하기 위해 자리를 지정
    ax=axes[0]
)
chart.set_title("동전 분류 혼동행렬", fontsize=25)
chart.set_xlabel("예측 금액", fontsize=20, rotation=0)
chart.set_ylabel(
    "실제 금액", fontsize=20,
    rotation=0, labelpad=30
)
chart.tick_params(axis="both", labelrotation=0)
# True(가능한 뒤에 표시), False(가능한 앞에 표시), line(일반 선보다는 뒤에 표시)
chart.set_axisbelow(False)
chart.grid(True)

# (2) Scikit-learn에서 제공하는 혼동행렬 표시 가능
chart = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=labels,
)
chart.plot(
    cmap="Greens",      # 컬러 세트
    values_format="d",  # 값 표시 형식
    colorbar=True,      # 컬러바 표시
    # 서브플롯 상에서 차트가 표시될 위치를 지정
    ax=axes[1]
)
plt.title("동전 분류 혼동행렬2")
plt.xlabel("예측 금액")
plt.ylabel("실제 금액")
plt.grid(False)

# 전체 제목 설정
fig.suptitle("동전 분류모델 성능 분석(Seaborn & Scikit-Learn)", fontsize=30)

# 서브플롯 준비 후 출력
plt.tight_layout()
plt.show()

# ------------------------------------------------------
# 기타 분석 (특징 중요도, 각종 지표들)
# ------------------------------------------------------
df_importance = pd.DataFrame({
    "특징" : feature_names,
    "중요도" : model.feature_importances_,
})
# condition = df_importance["중요도"] > 0
# df_importance = df_importance[condition].sort_values(
#     "중요도", ascending=False
# )
df_importance = df_importance.sort_values(
    "중요도", ascending=False
)
df_importance = df_importance.round(2)

print("<특징별 중요도 확인>")
print(df_importance, "\n")

# bar차트 구현
chart = sns.barplot(
    data=df_importance,     # 데이터
    x="중요도",
    y="특징",
    hue="중요도",
    legend=False,
)

chart.set_title("동전 특징별 중요도", fontsize=25)
chart.set_xlabel("중요도", fontsize=20)
chart.set_ylabel("특징", fontsize=20)
chart.set_xlim(0, 1)    # (중요) x차트 범위 설정 (비율일 떄)

for container in chart.containers:
    chart.bar_label(container, fmt="{:,}", padding=5)

plt.tight_layout()
plt.show()

# ------------------------------------------------------
# 기타 분석 (각종 점수 지표)
# ------------------------------------------------------
print("<분류 분석 리포트>")
print(
    classification_report(
        y_test, predictions_test,
        labels=[10, 50, 100, 500],
        target_names=["10원", "50원", "100원", "500원"],
        digits=4,           # 소수점 자리제어
        zero_division=0     # 분모가 0인 경우
))

# 각종 점수들을 개별적으로 출력
print(f"정확도 = {accuracy_score(y_test, predictions_test)}")
print(f"정밀도 = {precision_score(y_test, predictions_test, average='macro')}")
print(f"재현율 = {recall_score(y_test, predictions_test, average='macro')}")
print(f"F1점수 = {f1_score(y_test, predictions_test, average='macro')}")

print()
# 각종 점수들을 개별적으로 출력 (average=None이면 결과가 numpy 배열로 나옴)
precision_list = precision_score(y_test, predictions_test, average=None)
recall_list = recall_score(y_test, predictions_test, average=None)
f1_list = f1_score(y_test, predictions_test, average=None)
for i in range(len(labels)):
    print(
        f"{labels[i]}원 → "
        f"정밀도({precision_list[i]:.2f}%), )"
        f"재현율({recall_list[i]:.2f}, )"
        f"F1점수({f1_list[i]:.2f})"
)

# ------------------------------------------------------
# 예측을 위한 데이터를 불러와서 예측 수행
# ------------------------------------------------------
try:
    df_pred = pd.read_csv(
        data_folder / "coins_measurements.csv",
        encoding="utf-8"
    )
except Exception as e:
    print("예측에 사용할 csv가 없습니다.")
    exit(1)

new_X = df_pred[feature_names]       # 새로운 X를 준비
predictions = model.predict(new_X)   # 에측 수행
df_pred["price"] = predictions       # DataFrame에 추가

# print(df_pred, "\n")
# DF를 이용한 분석 등을 수행

# 최종 결과를 별도의 파일로 저장
df_pred.to_csv(
    data_folder / "coins_measurements.csv",
    index=False,
    encoding="utf-8-sig"
)
print("분석 및 저장 완료")




