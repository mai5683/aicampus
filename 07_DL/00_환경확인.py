"""
딥러닝(DeepLearning)

구글에서 만든 Tensorflow라는 프레임워크를 이용해서 딥러닝을 배운다.

이 파일에서는 Tensorflow가 작동 가능한지 검사하는 코드를 작성할 예정이다.

[핵심 용어]
- Tensorflow : 구글이 개발한 딥러닝 프레임워크
- Keras : Tensorflow 안에서 신경망을 레고 블럭처럼 쉽게 조립할 수 있도록 해주는 고수준 API
- Tensor : Numpy array와 유사하지만 딥러닝 연산 (자동미분, CPU/GPU 가속)에 최적화된 숫자 배열
- Dense(1) : 이전 층의 모든 입력과 연결되는 기본 뉴런 층 (뉴런 1개)

[학습에 참고할 내용]
Tensorflow + Keras는 최종 기술이 아니지만, Scikit-learn과 유사한 형태를 사용하여 진입 장벽이 낮음
현재 대세는 PyTorch이며, 후반부부터 살펴볼 예정

[설치]
pip install tensorflow  / 안 되면 python -m pip install tensorflow
"""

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

print("<버전 확인>")
print(f"python version: {platform.python_version()}")
print(f"Tensorflow: {tf.__version__}")

# 사용 가능한 CPU와 GPU 장치 목록 확인
print(f"CPU 장치 : {tf.config.list_physical_devices("CPU")}")
print(f"GPU 장치 : {tf.config.list_physical_devices("GPU")}")



