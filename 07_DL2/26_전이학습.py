"""
전이학습

남이 미리 공부시켜 둔 모델을 가져와서 마지막 층만 갈아끼우는 기법
- 사진 100만장 이상, 1,000가지 이상의 물건을 구분하도록 공부한 모델들이 많이 있습니다.
- 선, 모서리, 무늬 등은 이미 보는 방법을 알고 있으므로 마지막 구분시킬 물체만 가르치면 됩니다.

<가져다 쓸 수 있는 유명한 모델들>
- VGG16
- ResNet50
- MobileNetV2 : 2018년도에 만들어진 휴대폰에서도 돌아가도록 구성된 작고 빠른 모델 (가중치 약 350만 개)
- 그 외 AlexNet, GoogLeNet, EfficientNet, ViT 등...
- 전부다 분류 모델 (= 이 사진은 무엇에 대한 사진인가요? 를 맞추는 모델)

24번의 도형 이미지로 MobileNetV2를 써서 판정하는 예제
"""
from torchvision.models import mobilenet_v2
import torch
import torch.nn as nn

# -------------------------------------------------------------
# 모델 불러오기 (최초 실행 시 다운로드 진행)
# -------------------------------------------------------------
model = mobilenet_v2(weights="DEFAULT")
print("모델 불러오기 완료")

# 모델 커스터마이징
# - 모델에 존재하는 모든 가중치는 고치지 않도록 잠금 처리
for param in model.parameters():
    param.requires_grad = False

# - 마지막 층만 새것으로 교체
# model.classifier에는 최종 분류기의 정보가 있으며 이를 수정. 모델마다 마지막 분류기 층 이름이 다름
print("<교체 전>")
print(model.classifier)
model.classifier[1] = nn.Linear(1280, 3)
print("<교체 후>")
print(model.classifier)

