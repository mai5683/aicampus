"""
npz가 아닌 실제 이미지를 읽어오기

폴더의 구조를 다음과 같이 맞춰야 합니다.
data
    /shapes
        /train
            /circle - 000.png , 001.png , ...
            /rectangle - 000.png , 001.png , ...
            /triangle - 000.png , 001.png , ...
        /val
            /circle - 000.png , 001.png , ...
            /rectangle - 000.png , 001.png , ...
            /triangle - 000.png , 001.png , ...
        /test
            /circle - 000.png , 001.png , ...
            /rectangle - 000.png , 001.png , ...
            /triangle - 000.png , 001.png , ...
"""

# 경로 설정
from pathlib import Path

from torch.utils.data import DataLoader
from torchvision import transforms
from torchvision.datasets import ImageFolder

root_dir = Path(__file__).resolve().parent
shape_dir = root_dir / "data" / "shapes"

# 이미지를 읽으면서 할 일을 정의
# [1] 이미지를 읽어와서 Tensor에 어울리는 형태로 만들어줘!
#       = 나누기 255 → reshape() + permute()
to_tensor = transforms.ToTensor()

# [2] 필요한 데이터 증강 처리를 해줘!
train_transform = transforms.Compose([
    transforms.RandomRotation(15),              # ±15도 안에서 회전
    transforms.ColorJitter(brightness=0.5),     # 밝기를 ±0.5배 변화
    transforms.ToTensor() # 마지막은 항상 이걸로!
])

# 이미지를 읽어오도록 처리 (주의 : 흑백도 3채널로 읽음)
# train_data = ImageFolder(경로, transform=할일)
# train_data = ImageFolder(shape_dir / "train", transform=to_tensor) # 그냥 읽기
train_data = ImageFolder(shape_dir / "train", transform=train_transform) # 파이프라인 사용

print(train_data)
print(type(train_data))
print(f"정답 : {train_data.classes}") # 정답은 알파벳순서대로 나옴

# 데이터 추출 : 그냥 추출 or DataLoader 사용
# [1] 그냥 추출
image, label = train_data[0]
print(f"이미지 = {image.shape} , 정답 = {train_data.classes[label]}")

# [2] 배치 사용 (DataLoader)
train_loader = DataLoader(train_data, batch_size=32, shuffle=True)

# --------------------------------------------------
# [증강 명령 모음] 앞에 transforms.을 붙여 Compose 안에 넣습니다.
# p는 바꿀 확률입니다. p=0.5면 두 번에 한 번꼴로 바뀝니다.
#
# 1. 위치와 모양 바꾸기
#     RandomRotation(18)                         ±18도 안에서 회전
#     RandomHorizontalFlip(p=0.5)                좌우 뒤집기
#     RandomVerticalFlip(p=0.5)                  위아래 뒤집기
#     RandomAffine(0, translate=(0.1, 0.1))      가로세로 10%까지 옮기기 (맨 앞의 0은 회전 안 함)
#     RandomAffine(0, scale=(0.8, 1.2))          0.8~1.2배로 줄이거나 키우기
#     RandomAffine(0, shear=10)                  ±10도 안에서 옆으로 기울이기
#     RandomResizedCrop(64, scale=(0.8, 1.0))    사진의 80~100%만 잘라 64×64로 맞추기
#     RandomCrop(64, padding=8)                  둘레를 8칸 넓힌 뒤 64×64로 자르기
#     RandomPerspective(distortion_scale=0.3)    비스듬히 찍은 것처럼 만들기
#     ElasticTransform(alpha=50.0)               물결처럼 구불구불하게 (손글씨에 어울림)
#
# 2. 밝기와 색 바꾸기
#     ColorJitter(brightness=0.5)                밝기 0.5~1.5배
#     ColorJitter(contrast=0.5)                  대비 0.5~1.5배 (밝고 어두운 차이)
#     ColorJitter(saturation=0.5)                채도 0.5~1.5배 (색의 진하기)
#     ColorJitter(hue=0.1)                       색조 조금 바꾸기 (빨강 -> 주황)
#     RandomGrayscale(p=0.1)                     가끔 흑백으로
#     RandomAutocontrast()                       가끔 대비를 자동으로 맞추기
#     RandomEqualize()                           가끔 밝기를 고르게 펴기
#     RandomInvert(p=0.1)                        가끔 밝고 어두움을 뒤집기
#     RandomPosterize(bits=3)                    가끔 색의 단계를 줄이기
#     RandomSolarize(threshold=128)              가끔 128 이상 밝은 곳만 뒤집기
#
# 3. 흐리게 하거나 가리기
#     GaussianBlur(3)                            초점이 안 맞은 것처럼 흐리게
#     RandomAdjustSharpness(2)                   가끔 더 또렷하게
#     RandomErasing(p=0.5)                       네모로 일부를 지우기 (이것만 ToTensor() 뒤에 넣음)
#
# 4. 알아서 골라 주기 (위의 여러 가지를 섞어 줌. 하나만 골라 씀)
#     TrivialAugmentWide()                       한 가지를 골라 아무 세기로 (가장 간단함)
#     RandAugment()                              두 가지를 골라 차례로
#     AutoAugment()                              미리 찾아 둔 좋은 조합 중에서 고르기
#     AugMix()                                   여러 가지로 바꾼 사진을 겹치기
#
# [고르는 요령]
# - 처음에는 회전, 옮기기, 밝기 2~3개면 충분합니다. 다 넣으면 사람도 못 알아보는 사진이 됩니다.
# - 정답이 바뀌는 명령은 빼세요. 좌회전 표지판의 좌우 뒤집기, 숫자 6과 9의 위아래 뒤집기가 그렇습니다.
# - 색으로 구분하는 문제에는 색조와 흑백을 빼세요. (빨간불과 초록불)
# - 이 도형 사진은 흑백이라 채도와 색조를 바꿔도 달라지지 않습니다.
# --------------------------------------------------





