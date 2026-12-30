from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# 1. 데이터 불러오기
base_dir = Path(__file__).resolve().parent
data_path = base_dir / "data" / "gauges.npz"
if not data_path.is_file():
    raise SystemExit(f"파일이 없습니다: {data_path}")

data = np.load(data_path)
X = data["X"]          # (600, 32, 32)
y = data["y"]          # (600,)
new_X = data["new_X"]  # (4, 32, 32)

print(f"X     : {X.shape}, 밝기 {X.min()}~{X.max()}")
print(f"y     : {y.shape}, 압력 {y.min():.1f}~{y.max():.1f}")
print(f"new_X : {new_X.shape}")

# 공통 스타일
sns.set_theme(style="white", font="Binggrae Taom")
plt.rcParams["axes.unicode_minus"] = False

# 2. 압력 오름차순으로 균등하게 10장 뽑아서 보기 (바늘 회전 흐름 확인)
order = np.argsort(y)
sample_idx = order[np.linspace(0, len(order) - 1, 10, dtype=int)]

fig, axes = plt.subplots(2, 5, figsize=(12, 5))
fig.suptitle("계기판 학습 데이터 샘플 (압력 0 → 100 순서)", fontsize=15, fontweight="bold")

for ax, idx in zip(axes.flat, sample_idx):
    ax.imshow(X[idx], cmap="gray", vmin=0, vmax=255)
    ax.set_title(f"#{idx} | 압력 {y[idx]:.1f}")
    ax.axis("off")

plt.tight_layout()
plt.show()

# 3. 압력을 모르는 새 계기판 사진 4장 (new_X) 보기
fig, axes = plt.subplots(1, len(new_X), figsize=(10, 3))
fig.suptitle("예측용 새 계기판 사진 (new_X)", fontsize=14, fontweight="bold")

for i, ax in enumerate(axes):
    ax.imshow(new_X[i], cmap="gray", vmin=0, vmax=255)
    ax.set_title(f"new_X[{i}] (압력 ?)")
    ax.axis("off")

plt.tight_layout()
plt.show()


