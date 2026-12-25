# 저장된 모델과 데이터 불러오기
from pathlib import Path
import numpy as np
import pandas as pd
import tensorflow as tf
import os
import logging

from sklearn.metrics import accuracy_score, classification_report

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

CLASS_NAMES = ["정지", "금지", "주의", "안내"]

# 경로 설정
root_folder = Path(__file__).resolve().parent
data_folder = root_folder / "data"
model_folder = root_folder / "models"

model_path = model_folder / "14_sign_learning.keras"
npz_path = data_folder / "14_sign_learning.npz"
history_path = model_folder / "14_sign_learning_history.csv"

# 안전 장치(생략)

# 불러오기
model = tf.keras.models.load_model(model_path)
print("모델 불러오기 완료")

df_history = pd.read_csv(history_path, encoding="utf-8-sig")
print("학습이력 불러오기 완료")

npz = np.load(npz_path)

X_test = npz["X_test"].astype(np.float32)
y_test = npz["y_test"].astype(np.int64)
print(f"y_test 분포 = {np.bincount(y_test)}")
# [요구사항]
# 3. 테스트 정확도와 분류 리포트(`CLASS_NAMES` 적용)를 출력하고, 학습·검증 곡선(`outputs/14_sign_learning.png`)과 혼동행렬(`outputs/14_sign_confusion.png`)을 저장하세요.
test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
test_probs = model.predict(X_test, verbose=0)
test_preds = np.argmax(test_probs, axis=1)

print("<테스트 성능 평가>")
print(f"테스트 손실 = {test_loss:.4f}")
print(f"테스트 정확도 = {test_acc * 100:.2f}%") # metrics=["accuracy"]가 있을 경우만 가능
print(f"테스트 정확도 = {accuracy_score(y_test, test_preds) * 100:.2f}%") # metric 설정 없이도 확인 가능 (예측 수행 필요)
print()
print("<분류 리포트>")
print(classification_report(y_test, test_preds, target_names=CLASS_NAMES, zero_division=0, digits=4))

# 4. 모델을 `models/14_sign_cnn.keras`로 저장한 뒤 다시 불러와 `new_X` 4장을 판정하고, 결과를 `outputs/14_sign_predict.png`로 저장해 화면에 표시하세요.
npz = np.load(data_folder / "signs_rgb.npz")
# 안전장치 생략
new_X = npz["new_X"].astype(np.float32)
new_y = npz["new_y"]

# new_X = np.clip(new_X * 0.35, 0, 255) # 어둡게
# new_X = np.clip(new_X * 1.2, 0, 255) # 밝게

# 신규 예측
new_probs = model.predict(new_X, verbose=0) # 확률
new_preds = np.argmax(new_probs, axis=1)    # 클래스

np_class = np.array(CLASS_NAMES)
df_result = pd.DataFrame({
    "실제" : np_class[new_y.astype(int)],
    "예측" : np_class[new_preds.astype(int)],
    "확률" : np.max(new_probs, axis=1) * 100,
})

# 5. [도전 과제] 최고 확률이 80% 미만이면 `"판단 보류"`로 처리하고, `new_X`의 밝기를 35%로 낮춘 어두운 표지판에서 예측이 어떻게 달라지는지 확인하세요.
df_result["예측"] = np.where(df_result["확률"] < 80, "보류", df_result["예측"])

print("<판정 결과>")
print(df_result.to_string(index=False))

# [추가 질문]
# 1. `11`번(손글씨 CNN)은 입력 채널이 `1`이었지만 이번 실습에서 `3`인 이유는 무엇인가요?
#   → 컬러니까
# 2. `정지`와 `금지` 표지판은 색이 비슷한데, CNN은 무엇을 보고 둘을 구분할까요?
#   → 패턴 특징 분석을 통해서 구분이 가능
# 3. 데이터를 `학습 / 검증 / 테스트` 3분할로 나누는 이유는 무엇인가요?
#   → 모델의 성능을 체계적으로 검증하여 믿을만한 모델을 만들기 위해
# 4. 어두운 표지판에서 확률이 떨어지거나 틀린다면, 어떻게 개선할 수 있을까요?
#   → 오늘만 사는 코딩스타일이라면 기존 X_train을 복제하여 0.35로 변화시켜 추가학습 (4번에서)
#   → 조금 더 미래를 대비하여 다양한 변화를 X_train에 줘서 추가학습 (5번에서)
#   → 레이어에 이러한 상황을 처리할 수 있는 층을 배치 (6번에서)