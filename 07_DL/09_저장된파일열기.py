"""
앞선 예제에서 저장한 `data/digits.npz` 파일을 불러와 내용을 확인하는 예제
"""

import numpy as np
from pathlib import Path

# 경로 설정
data_folder = Path(__file__).resolve().parent / "data"
npz_path = data_folder / "digits.npz"

# 안전 장치
if not npz_path.exists():
    raise SystemExit("npz 파일을 먼저 생성해야 합니다.")

# 파일 내용 불러오기
package = np.load(npz_path)
print("npz 파일을 불러왔습니다.")
print("구성요소", package.files, "\n")

# 데이터 추출
X_train, y_train = package["X_train"], package["y_train"]
X_val, y_val = package["X_val"], package["y_val"]
X_test, y_test = package["X_test"], package["y_test"]

# 형태 확인
print(f"학습 : X = {X_train.shape}, y = {y_train.shape}")
print(f"검증 : X = {X_val.shape}, y = {y_val.shape}")
print(f"테스트 : X = {X_test.shape}, y = {y_test.shape}")
print()

# stratify 옵션이 잘 적용되었는지 확인
# - np.bincount()를 쓰면 0부터 순서대로 몇 개씩 들어있는지 세어서 배열을 반환한다.
# - (예) print(np.bincount([1, 1, 2, 2, 5])) → [0, 2, 2, 0, 0, 1] 로 출력됨
#                                           => 0이 1개, 1이 2개, 3이 0개, 4가 0개, 5가 1개
print("<데이터 분포 확인>")
print(f"학습 : {np.bincount(y_train)}")
print(f"검증 : {np.bincount(y_val)}")
print(f"테스트 : {np.bincount(y_test)}")
print()


