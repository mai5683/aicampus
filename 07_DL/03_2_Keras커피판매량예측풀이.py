"""
# 딥러닝 실습 1-2 : 저장된 아이스커피 모델 불러와 분석 및 예측 (Keras)

파일명 : 03_2_Keras커피판매량예측.py

`03_1_Keras커피판매량학습.py`에서 저장한 `models/03_coffee.keras` 모델을 불러와
학습된 파라미터를 분석하고 새로운 날의 판매량을 예측하세요.

[요구사항]
1. `models/03_coffee.keras` 모델을 불러오고 `model.summary()`로 구조를 확인하세요.
2. 불러온 모델의 가중치(`w1`: 기온, `w2`: 할인율)와 편향(`b`)을 꺼내 출력하세요.
3. `new_X` 2건의 예상 판매량을 예측해 출력하세요.

[추가 질문]
1. 학습된 `w1`, `w2`, `b` 값을 볼 때 기온이 1°C 오르면 판매량은 약 몇 잔 변하나요?
 → 온도의 가중치인 약 3.03만큼 증가합니다.
2. 저장된 모델을 불러올 때 `compile()`이나 `fit()`을 다시 호출하지 않아도 예측되는 이유는 무엇인가요?
 → 이미 학습이 완료된 상태로 모델을 저장했기 때문에 다시 학습할 필요가 없이 예측이 가능합니다.
```py
# 예측 대상 2건: [기온(°C), 할인율(%)]
new_X = np.array([
    [22,  5],
    [28, 15],
], dtype=np.float32)
"""

# (중요) 경고 제거 설정 (반드시 import tensorflow보다 먼저)
import os
import platform
import logging

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# - TF_CPP_MIN_LOG_LEVEL : "0"=전부표시, "1"=정보 숨김, "2"=에러만 표시, "3"=전부 숨김
# - TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf
import numpy as np
import pandas as pd

# 1. `models/03_coffee.keras` 모델을 불러오고 `model.summary()`로 구조를 확인하세요.
from pathlib import Path
model_path = Path(__file__).resolve().parent / "models" / "03_coffee.keras"

model = tf.keras.models.load_model(model_path)
model.summary()

# 2. 불러온 모델의 가중치(`w1`: 기온, `w2`: 할인율)와 편향(`b`)을 꺼내 출력하세요.
weights, bias = model.layers[0].get_weights()
print(f"기온 가중치 = {weights[0, 0]:.4f}")
print(f"할인율 가중치 = {weights[1, 0]:.4f}")
print(f"편향 = {bias[0]:.4f}")

# 3. `new_X` 2건의 예상 판매량을 예측해 출력하세요.
new_X = np.array([
    [22,  5],
    [28, 15],
], dtype=np.float32)

new_preds = model.predict(new_X, verbose=0).flatten()

df_result = pd.DataFrame({
    "기온" : new_X[:, 0].astype(int) ,
    "할인율" : new_X[:, 1].astype(int) ,
    "예측 판매량" : new_preds
    # "예측 판매량" : np.round(new_preds, 2)
    # "예측 판매량" : (np.round(new_preds, 2) * 100).astype(int) / 100
})

print("<신규 데이터 예측 결과>")
# print(df_result, "\n")
# print(df_result.to_string(index=False), "\n")
print(
    df_result.to_string(
        index=False,
        formatters={
            "예측 판매량" : "{:,.2f}".format
        }
    ),
    "\n"
)

