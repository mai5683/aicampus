"""
14번에서 사용했던 컬러표지판을 PyTorch로 분류합니다.

컬러 이미지도 Keras와 PyTorch가 사용하는 형식이 다릅니다.
- Keras : (N, height, width, channel)
- PyTorch : (N, channel, height, width)

현재 저장된 이미지(07_DL/signs_rgb.npz)는 형식이 Keras 용입니다.
PyTorch에서 쓰고 싶다면 데이터축을 서로 교체해야 합니다.
"""
import numpy as np
import torch
import torch.nn as nn
from pathlib import Path

torch.manual_seed(42)

# 경로 설정
base_dir = Path(__file__).resolve().parent
model_dir = base_dir / "models"
data_dir = base_dir / "data"

# 자료 준비
npz_data = np.load(data_dir / "signs_rgb.npz")
X = torch.tensor(npz_data["X"] / 255, dtype=torch.float32)
y = torch.tensor(npz_data["y"], dtype=torch.long)
print("<불러온 데이터의 형태>")
print(f"X = {X.shape}")
print(f"y = {y.shape}")

# permute
X = X.permute(0, 3, 1, 2)
print("<Permute 이후 데이터의 형태>")
print(f"X = {X.shape}")




