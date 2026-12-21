# (중요) 경고 제거 설정 (반드시 import tnesorflow보다 위에 써야 한다.)
import os
import platform
import logging

# 이 코드에서만 적용될 운영체제 환경변수 정보를 임시 설정
# TF_CPP_MIN_LOG_LEVEL : "0"= 전부 표시, "1"= 정보 숨김, "2"= 에러만 표시, "3"= 전부 숨김
# TF_ENABLE_ONEDNN_OPTS : "0"=CPU 최적화(oneDNN) 안내 문구 제거 및 계산 결과를 일정하게 유지
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

# 앞으로 사용할 텐서플로우 import 코드
import tensorflow as tf

# 간단한 텐서 연산 테스트

# sample_array = np.array([1.0, 2.0, 3.0], dtype=tf.float32)
# sum_array = np.sum(sample_array)

sample_tensor = tf.constant([1.0, 2.0, 3.0])
sum_tensor = tf.reduce_sum(sample_tensor)
print(sum_tensor)
print(sum_tensor.numpy())
print("─"*30)

# 가장 작은 신경망 구조 구현 (학습 없이)
# - Tensorflow와 Keras의 기능을 사용하여 구조 구현
# - tf.keras.Sequential을 사용
model = tf.keras.models.Sequential([
    tf.keras.Input(shape=(2,)),     # 입력층 (특징 2개)
    tf.keras.layers.Dense(1),       # 출력층 (뉴런 1개)
])

# 생성된 모델의 정보 확인
# - OutPut Shape = (None, 1) : None은 유동적이란 뜻. 1은 출력이 1개라는 뜻.
# - Param = 3 : 사용된 가중치와 편향이 총 3개라는 뜻 (가중치=2개, 편향=1개)
model.summary()




