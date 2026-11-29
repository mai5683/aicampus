
import pandas as pd
from pathlib import Path
import coin_core as cc


# ------------------------------------------------
# Pandas 출력 설정
# ------------------------------------------------
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)
pd.set_option("display.float_format", "{:,.2f}".format)


# ------------------------------------------------
# 이미지 일괄 분석 및 CSV 저장
# ------------------------------------------------
folder = Path("./images/coins")
file_list = cc.load_files(folder)

# 결과 저장 폴더 설정
result_folder = Path("./results")

# 이미지 일괄 분석
all_coins = cc.analyze_all_images(file_list, result_folder)

# 동전 상세 정보 CSV 저장
df = cc.save_csv(all_coins, "coins.csv")

print("〓" * 70)


# ------------------------------------------------
# 데이터 검사
# ------------------------------------------------
df = pd.read_csv("coins.csv", encoding="utf-8-sig")

# 데이터 기본 정보 확인
print(df.head())
print(df.shape)
print(df.dtypes)
print(df.isna().sum())

# 중복 데이터 검사
condition = df.duplicated(subset=["filename", "coin_id"])
print(f"중복 데이터 개수: {condition.sum()}개")
print(df[condition])

# 동전 금액 검사
condition = (
        (df["price"] != 10) & (df["price"] != 50) &
        (df["price"] != 100) & (df["price"] != 500)
)
print(f"비정상 동전 금액 개수: {condition.sum()}개")
print(df[condition])

# 정산기 번호 검사
condition = (df["machine"] != "A") & (df["machine"] != "B") & (df["machine"] != "C")
print(f"비정상 정산기 번호 개수: {condition.sum()}개")
print(df[condition])

# 크기, 면적, 둘레 검사
condition = (
        (df["width"] <= 0) | (df["height"] <= 0) |
        (df["area"] <= 0) | (df["perimeter"] <= 0)
)
print(f"비정상 크기 및 면적, 둘레 데이터 개수: {condition.sum()}개")
print(df[condition])

# 평균 밝기 검사
condition = (df["brightness"] < 0) | (df["brightness"] > 255)
print(f"비정상 평균 밝기 데이터 개수: {condition.sum()}개")
print(df[condition])

# 밝기 표준편차 검사
condition = df["brightness_std"] < 0
print(f"비정상 밝기 표준편차 데이터 개수: {condition.sum()}개")
print(df[condition])

# 전체 이미지 및 동전 개수 출력
print(f"전체 이미지 개수 : {len(file_list)}개")
print(f"검출한 전체 동전 개수 : {len(all_coins)}개")

print("〓" * 70)


# ------------------------------------------------
# Pandas 정산 통계 분석
# ------------------------------------------------
statistics = cc.analyze_statistics(df)

# 1. 전체 동전의 개수
print("\n<전체 동전 개수>")
print(f"{statistics['total_count']:,}개")

# 2. 전체 정산 금액
print("\n<전체 정산 금액>")
print(f"{statistics['total_price']:,}원")

# 3. 동전 종류별 개수
print("\n<동전 종류별 개수>")
print(statistics["coin_counts"])

# 4. 동전 종류별 합계 금액
print("\n<동전 종류별 합계 금액>")
print(statistics["coin_prices"].map("{:,}원".format))

# 5. 날짜별 동전 개수와 합계 금액
print("\n<날짜별 동전 개수>")
print(statistics["date_counts"])

print("\n<날짜별 합계 금액>")
print(statistics["date_prices"].map("{:,}원".format))

# 6. 정산기별 동전 개수와 합계 금액
print("\n<정산기별 동전 개수>")
print(statistics["machine_counts"])

print("\n<정산기별 합계 금액>")
print(statistics["machine_prices"].map("{:,}원".format))

# 7. 날짜와 정산기별 동전 개수와 합계 금액
print("\n<날짜 및 정산기별 동전 개수>")
print(statistics["date_machine_counts"])

print("\n<날짜 및 정산기별 합계 금액>")
print(statistics["date_machine_prices"].map("{:,}원".format))

# 8. 정산 금액이 가장 높은 날짜
print("\n<최고 정산 날짜>")
print(statistics["max_date"].map("{:,}원".format))

# 9. 정산 금액이 가장 높은 정산기
print("\n<최고 정산기>")
print(statistics["max_machine"].map("{:,}원".format))

# 10. 가장 많이 투입된 동전의 종류
print("\n<최다 검출 동전>")
print(statistics["max_coin"])

# 11. 동전 종류별 평균 면적
print("\n<동전 종류별 평균 면적>")
print(statistics["coin_area_mean"].round(2))

# 12. 동전 종류별 면적의 표준편차
print("\n<동전 종류별 면적 표준편차>")
print(statistics["coin_area_std"].round(2))

# 13. 정산기별 금액 비율
print("\n<정산기별 금액 비율(%)>")
print(statistics["machine_ratio"].round(2))

# 14. 이미지별 정산 금액 내림차순
print("\n<이미지별 정산 금액>")
print(statistics["image_prices"].map("{:,}원".format))

# 15. 금액이 100원 이상인 동전 정보
print("\n<100원 이상 동전 상세 정보>")
print(statistics["coins_100up"])

print("〓" * 70)


# ------------------------------------------------
# 엑셀 보고서 생성
# ------------------------------------------------
cc.save_report(statistics, "report.xlsx")




