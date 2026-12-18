"""
# 신경망 실습 : 사람 얼굴 이미지 40명 분류 (MLPClassifier)

scikit-learn의 `fetch_olivetti_faces()` 얼굴 사진 데이터(64x64 흑백, 40명 × 10장 = 400장)를
`MLPClassifier`로 학습해 인물 번호(0~39)를 분류하고, 이미지를 옆으로 밀었을 때의 변화를 확인하세요.
(이 데이터는 이미 0.0~1.0 범위로 정규화되어 있습니다.)

[요구사항]
1. `X`(400, 4096)와 `y`(400,)를 학습 80% / 테스트 20%로 분할하세요 (`random_state=42`, 비율 유지).
2. `MLPClassifier` 모델을 학습하고 반복 횟수(`n_iter_`)와 테스트 정확도를 출력하세요.
3. 테스트 이미지 중 틀린 인덱스 목록을 출력하고, 테스트 0번 이미지의 실제 인물·예측 인물·확률(%)을 출력하세요.
4. 테스트 0번 이미지를 `64x64`로 복원해 오른쪽으로 6픽셀 민 뒤 다시 예측하고,
   원본과 이동 이미지를 나란히 시각화하세요.

[추가 질문]
1. 입력 4,096개 → 은닉 뉴런 128개 → 출력 40개 구조일 때 전체 학습 파라미터 수는 몇 개인가요?
2. 얼굴을 오른쪽으로 몇 픽셀 밀었을 때 예측 결과가 어떻게 달라지며, 왜 이런 현상이 생길까요?
"""
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from sklearn.datasets import fetch_olivetti_faces
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

# 데이터 불러오기 (최초 실행 시 약 4MB 자동 다운로드)
faces = fetch_olivetti_faces(shuffle=True, random_state=42)
X = faces.data     # (400, 4096), 이미 0.0~1.0 정규화 완료
y = faces.target   # (400,), 인물 번호 0~39

# 학습 및 테스트 데이터 분리
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print(f"학습 데이터 = {X_train.shape}, {y_train.shape}")
print(f"테스트 데이터 = {X_test.shape}, {y_test.shape}")

model = MLPClassifier(
    random_state=42,
    max_iter=1000,
    learning_rate_init=0.001,
    activation="logistic",
    # activation = 은닉층에서 사용할 활성화 함수 지정
    # logistic = 시그모이드 함수 적용 → 계산 결과를 0~1 사이로 변환
    hidden_layer_sizes=(128,)
)
model.fit(X_train, y_train)

# 학습 결과 분석
train_acc = model.score(X_train, y_train) * 100
test_acc = model.score(X_test, y_test) * 100
print("<학습 결과 분석>")
print(f"반복 횟수 = {model.n_iter_}번")
print(f"학습 정확도 = {train_acc:.2f}%")
print(f"테스트 정확도 = {test_acc:.2f}%")

# 테스트 분석 (틀린 테스트 확인)
df_test = pd.DataFrame({
    "정답" : y_test
})
df_test["예측"] = model.predict(X_test)
df_test["확률"] = np.max(model.predict_proba(X_test), axis=1) * 100
df_test["판정"] = np.where(df_test["정답"] == df_test["예측"], "일치", "불일치")

print()
print("<테스트 결과>")
print(df_test, "\n")

print("<틀린 테스트 결과>")
condition = df_test["판정"] == "불일치"
print(df_test[condition], "\n")

# 0번 이미지를 옆으로 6칸 밀어서 시각화
image = X_test[0]   # 0번 이미지를 추출
image = image.reshape(64, 64)
print(image.shape)

# 열방향(→)으로 6칸 이동 (반대는 음수로 하면 되고, 세로는 축을 0으로
moved_image = np.roll(image, 6, axis=1)

# 두 이미지를 모두 예측시켰을 때 차이가 있는지 확인
pred_image = model.predict([image.flatten()])[0]
pred_move = model.predict([moved_image.flatten()])[0]
print(f"이미지의 정답 = {y_test[0]}")
print(f"이동 전 이미지 예측 = {pred_image}")
print(f"이동 후 이미지 예측 = {pred_move}")

# 두 이미지 모두 시각화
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

fig, axes = plt.subplots(1, 2, figsize=(11, 5))

chart = sns.heatmap(
    image,
    cmap="gray",
    vmin=0,
    vmax=1,
    cbar=False, xticklabels=False, yticklabels=False,
    square=True,
    ax=axes[0],
)
chart.set_title("원본 이미지")

chart = sns.heatmap(
    moved_image,
    cmap="gray",
    vmin=0,
    vmax=1,
    cbar=False, xticklabels=False, yticklabels=False,
    square=True,
    ax=axes[1],
)
chart.set_title("6칸 이동한 이미지")

plt.tight_layout()
plt.show()


