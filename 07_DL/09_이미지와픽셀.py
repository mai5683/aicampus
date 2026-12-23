"""
이미지와 픽셀에 대한 학습 / 검증 / 테스트 분리 처리 및 저장

- 사이킷런의 load_digits 세트를 이용해서 딥러닝으로 학습하기 위한 전처리 수행
- 데이터를 학습에 64%, 검증에 16%, 테스트에 20% 정답비율 유지하여 할당
- 픽셀을 0~255가 아니라 0~15로 표현하는 예제
- 두 가지 방법(Dense, CNN)으로 학습하여 비교
"""
from pathlib import Path

import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

# 전처리 후 저장까지 구현

# 경로 준비
root_folder = Path(__file__).resolve().parent
data_folder = root_folder / "data"
data_folder.mkdir(exist_ok=True)
output_folder = root_folder / "outputs"
output_folder.mkdir(exist_ok=True)

# 데이터셋을 불러와서 학습(64%) / 검증(16%) / 테스트(20%)로 분리
# → 한 번에 나눠주는 명령이 있는가? 예를 들면 train_validation_test_split() 같은? ... → 없음
# → train_test_split을 두 번 사용한다.

digits = load_digits()
images = digits.images.astype(np.float32)   # 이미지 추출
labels = digits.target.astype(np.int64)     # 정답 : 0~9
# print(labels)
print(f"이미지 = {images.shape}, 정답 = {labels.shape}")

# 전체를 나누기보다 인덱스만 얻어낸 뒤 필터링하여 사용
# [1] 인덱스만 먼저 추출 (0 ~ 1796)
indices = np.arange(len(images))
print(f"생성된 인덱스 = {indices}")
# [2] indices를 80% / 20% 로 분리 (정답지 labels가 균일하게 들어가도록 인덱스를 분배)
train_val_idx, test_idx = train_test_split(
    indices, test_size=0.2, random_state=42, stratify=labels
)
# [3] train_val_idx를 다시 80% / 20% 로 분리 (전체에서 보면 64% / 16%)
train_idx, val_idx = train_test_split(
    train_val_idx, test_size=0.2, random_state=42,
    stratify=labels[train_val_idx]      # 학습+검증용 정답 중에서
)
# [4] 계산된 인덱스들로 학습(train), 검증(validation), 테스트(test)용 데이터셋을 분리
X_train, y_train = images[train_idx], labels[train_idx]
X_val, y_val = images[val_idx], labels[val_idx]
X_test, y_test = images[test_idx], labels[test_idx]

# 분리한 데이터들에 이름(key)을 붙여서 저장해 두기 (joblib와 비슷한 개념)
# - .npy : numpy 배열 1개만 저장할 때 사용 (np.save)
# - .npz : numpy 배열 여러 개를 묶어서 저장할 때 사용 (np.savez / np.savez_compressed)
# - csv는 2차원만 저장이 가능하지만 npy, npz는 모든 차원이 저장 가능하다.
npz_path = data_folder / "digits.npz"
np.savez_compressed(
    npz_path,   # 저장 위치
    # 원하는 데이터들을 이름을 붙여서 저장
    X_train=X_train,     y_train=y_train,
    X_val=X_val,         y_val=y_val,
    X_test=X_test,       y_test=y_test,
    train_idx=train_idx, val_idx=val_idx, test_idx=test_idx
)
print("npz 저장 완료")


