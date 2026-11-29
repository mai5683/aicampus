
import cv2
import pandas as pd
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import coin_core as cc


# ------------------------------------------------
# 이미지 관리 변수
# ------------------------------------------------
image_file_path = None  # 이미지 파일 경로
folder_path = None      # 선택한 폴더 경로
file_list = []          # 폴더 내 이미지 파일 목록
file_index = 0          # 현재 이미지의 인덱스

image_original = None   # 원본 이미지
image_result = None     # 판정 결과 이미지
image_tk = None         # Canvas 표시용 이미지

coin_list = []          # 검출된 동전 상세 정보


# ------------------------------------------------
# 일반 함수
# ------------------------------------------------
def show_image(image):
    global image_tk

    # OpenCV 이미지를 RGB로 변환
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    # Pillow 이미지로 변환
    image_pillow = Image.fromarray(image_rgb)
    # Canvas의 가로, 세로 크기 확인
    w = canvas.winfo_width()
    h = canvas.winfo_height()
    # 이미지 비율을 유지하면서 크기 조절
    image_pillow.thumbnail((w, h))
    # Tkinter 이미지로 변환
    image_tk = ImageTk.PhotoImage(image_pillow)
    # 기존 Canvas 내용 삭제
    canvas.delete("all")
    # Canvas 중앙에 이미지 표시
    canvas.create_image(w // 2, h // 2, image=image_tk)

def load_image(file_path):
    global image_file_path, image_original
    global image_result, coin_list

    image = cv2.imread(str(file_path))

    if image is None:
        messagebox.showerror("오류", "이미지를 읽을 수 없습니다.")
        return False

    image_file_path = Path(file_path)
    image_original = image
    image_result = None
    coin_list = []

    show_image(image_original)

    return True

def update_menu():
    # 현재 이미지 판정
    if image_original is None:
        menu_inspect.entryconfig("현재 이미지 판정", state="disabled")
    else:
        menu_inspect.entryconfig("현재 이미지 판정", state="normal")

    # 결과 저장
    if image_result is None:
        menu_file.entryconfig("결과 저장", state="disabled")
    else:
        menu_file.entryconfig("결과 저장", state="normal")

    # 전체 이미지 일괄 정산
    if folder_path is None:
        menu_inspect.entryconfig("전체 이미지 일괄 정산", state="disabled")
    else:
        menu_inspect.entryconfig("전체 이미지 일괄 정산", state="normal")

    # 정산 통계 조회 및 보고서 저장
    csv_path = Path("./coins.csv")
    if csv_path.exists():
        menu_analyze.entryconfig("정산 통계 조회", state="normal")
        menu_analyze.entryconfig("보고서 저장", state="normal")
    else:
        menu_analyze.entryconfig("정산 통계 조회", state="disabled")
        menu_analyze.entryconfig("보고서 저장", state="disabled")

def update_title():
    if folder_path is None:
        window.title(f"무인 동전 정산 시스템 - {image_file_path.name}")
    else:
        window.title(f"무인 동전 정산 시스템 - [{file_index + 1}/{len(file_list)}] {image_file_path.name}")

def check_filename(file_path):
    parts = file_path.stem.split("_")

    if len(parts) != 3:
        return False

    date = parts[0]
    machine = parts[1]
    number = parts[2]

    if len(date) != 8 or date.isdigit() == False:
        return False

    if machine not in ["A", "B", "C"]:
        return False

    if len(number) != 3 or number.isdigit() == False:
        return False

    return True

# ------------------------------------------------
# 콜백 함수
# ------------------------------------------------
def open_image(event=None):
    global folder_path, file_list, file_index

    file_path = filedialog.askopenfilename(
        parent=window,
        title="이미지 선택",
        filetypes=[
            ("이미지 파일", "*.jpg"),
            ("모든 파일", "*.*")
        ]
    )

    if file_path == "":
        return

    success = load_image(file_path)

    if success == True:
        folder_path = None
        file_list = []
        file_index = 0
        update_title()
        update_menu()

def open_folder(event=None):
    global folder_path, file_list, file_index

    path = filedialog.askdirectory(parent=window, title="폴더 선택")

    if path == "":
        return

    # 새로운 폴더 정보를 임시 변수에 저장
    new_folder_path = Path(path)
    new_file_list = cc.load_files(new_folder_path)

    # 새로운 폴더에 이미지가 있는지 확인
    if len(new_file_list) == 0:
        messagebox.showwarning("경고", "폴더에 이미지가 없습니다.")
        return

    # 첫 번째 이미지 불러오기
    file_path = new_file_list[0]
    success = load_image(file_path)

    # 이미지 불러오기에 성공하면 폴더 정보 변경
    if success == True:
        folder_path = new_folder_path
        file_list = new_file_list
        file_index = 0
        update_title()
        update_menu()

def next_image(event=None):
    global file_index

    if len(file_list) == 0:
        return

    # 다음 이미지 이동 제한
    if file_index >= len(file_list) - 1:
        return

    file_path = file_list[file_index + 1]
    success = load_image(file_path)

    if success == True:
        file_index += 1
        update_title()
        update_menu()

def previous_image(event=None):
    global file_index

    if len(file_list) == 0:
        return

    # 이전 이미지 이동 제한
    if file_index <= 0:
        return

    file_path = file_list[file_index - 1]
    success = load_image(file_path)

    if success == True:
        file_index -= 1
        update_title()
        update_menu()

def save_result(event=None):
    if image_result is None:
        messagebox.showwarning("경고", "먼저 이미지 판정을 진행해주세요.")
        return

    # 파일명 형식 확인
    if check_filename(image_file_path) == False:
        messagebox.showwarning("경고", "파일명 형식이 올바르지 않습니다.")
        return

    parts = image_file_path.stem.split("_")

    # 날짜 및 정산기 추출
    date = parts[0]
    machine = parts[1]

    # 결과 저장
    try:
        result_folder = Path("./results")
        result_folder.mkdir(exist_ok=True)

        save_path = result_folder / image_file_path.name
        success = cv2.imwrite(str(save_path), image_result)
    except Exception as e:
        messagebox.showerror("오류", f"결과 이미지 저장 실패\n{e}")
        return

    if success == False:
        messagebox.showerror("오류", "결과 이미지를 저장할 수 없습니다.")
        return

    for coin in coin_list:
        coin["filename"] = image_file_path.name
        coin["date"] = date
        coin["machine"] = machine

    csv_path = Path("./coins.csv")

    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path, encoding="utf-8-sig")
        except Exception as e:
            messagebox.showerror("오류", f"CSV 파일 읽기 실패\n{e}")
            return
    else:
        df = pd.DataFrame(columns=[
            "filename", "date", "machine", "coin_id",
            "center_x", "center_y", "width", "height",
            "area", "perimeter", "brightness",
            "brightness_std", "price"
        ])

    condition = df["filename"] != image_file_path.name
    df = df[condition]

    new_df = pd.DataFrame(coin_list, columns=[
                   "filename", "date", "machine", "coin_id",
                   "center_x", "center_y", "width", "height",
                   "area", "perimeter", "brightness",
                   "brightness_std", "price"
               ])

    df = pd.concat([df, new_df], ignore_index=True)

    try:
        df.to_csv(csv_path, encoding="utf-8-sig", index=False)
    except Exception as e:
        messagebox.showerror("오류", f"CSV 파일 저장 실패\n{e}")
        return

    update_menu()
    messagebox.showinfo("저장 완료", "결과 이미지 및 동전 정보가 저장되었습니다.")

def close_window(event=None):
    window.destroy()

def inspect_image(event=None):
    global image_result, coin_list

    if image_original is None:
        messagebox.showwarning("경고", "먼저 이미지를 열어주세요.")
        return

    try:
        image_result, coin_list = cc.analyze_image(image_original)
        show_image(image_result)
    except Exception as e:
        messagebox.showerror("오류", f"이미지 판정 실패\n{e}")
        return

    update_menu()

def inspect_all_images(event=None):
    if folder_path is None:
        messagebox.showwarning("경고", "먼저 이미지 폴더를 열어주세요.")
        return

    try:
        result_folder = Path("./results")
        result_folder.mkdir(exist_ok=True)
    except Exception as e:
        messagebox.showerror("오류", f"결과 폴더 생성 실패\n{e}")
        return

    all_coins = []
    success_files = []
    success_count = 0
    fail_count = 0

    for file in file_list:
        file_path = str(file)
        image = cv2.imread(file_path)
        if image is None:
            fail_count += 1
            continue

        # 파일명 형식 확인
        if check_filename(file) == False:
            fail_count += 1
            continue

        parts = file.stem.split("_")

        date = parts[0]
        machine = parts[1]

        try:
            result, coins = cc.analyze_image(image)

            save_path = result_folder / file.name
            success = cv2.imwrite(str(save_path), result)
        except Exception as e:
            print(f"{file.name} 정산 실패 : {e}")
            fail_count += 1
            continue

        if success == False:
            fail_count += 1
            continue

        # 동전 정보 수집
        for coin in coins:
            coin["filename"] = file.name
            coin["date"] = date
            coin["machine"] = machine
            all_coins.append(coin)

        success_files.append(file.name)
        success_count += 1

    if success_count == 0:
        messagebox.showwarning("경고", "모든 이미지의 정산에 실패했습니다.")
        return

    csv_path = Path("./coins.csv")

    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path, encoding="utf-8-sig")
        except Exception as e:
            messagebox.showerror("오류", f"CSV 파일 읽기 실패\n{e}")
            return
    else:
        df = pd.DataFrame(columns=[
            "filename", "date", "machine", "coin_id",
            "center_x", "center_y", "width", "height",
            "area", "perimeter", "brightness",
            "brightness_std", "price"
        ])

    # 기존 중복 데이터 제거
    for filename in success_files:
        condition = df["filename"] != filename
        df = df[condition]

    # 새로운 동전 정보 데이터프레임 생성
    new_df = pd.DataFrame(all_coins, columns=[
            "filename", "date", "machine", "coin_id",
            "center_x", "center_y", "width", "height",
            "area", "perimeter", "brightness",
            "brightness_std", "price"
    ])

    # 기존 데이터와 새로운 데이터 합치기
    df = pd.concat([df, new_df], ignore_index=True)

    # CSV 파일 저장
    try:
        df.to_csv(csv_path, encoding="utf-8-sig", index=False)
    except Exception as e:
        messagebox.showerror("오류", f"CSV 파일 저장 실패\n{e}")
        return
    update_menu()

    messagebox.showinfo(
        title="일괄 정산 완료",
        message=f"전체 이미지 : {len(file_list)}장\n"
                f"정산 성공 : {success_count}장\n"
                f"정산 실패 : {fail_count}장"
    )

def show_statistics(event=None):
    csv_path = Path("./coins.csv")
    if csv_path.exists() == False:
        messagebox.showwarning("경고", "파일이 존재하지 않습니다.")
        return

    try:
        df = pd.read_csv(csv_path, encoding="utf-8-sig")
    except Exception as e:
        messagebox.showerror("오류", f"CSV 파일 읽기 실패\n{e}")
        return

    if len(df) == 0:
        messagebox.showwarning("경고", "정산 데이터가 없습니다.")
        return

    statistics = cc.analyze_statistics(df)

    # 통계 조회용 창 생성
    statistics_window = tk.Toplevel(window)
    statistics_window.title("정산 통계 조회")
    statistics_window.geometry("600x700")

    text_statistics = tk.Text(statistics_window, font=font_main)

    scrollbar = tk.Scrollbar(statistics_window, command=text_statistics.yview, width=25)
    scrollbar.pack(side="right", fill="y")

    text_statistics.pack(side="left", fill="both", expand=True)
    text_statistics.config(yscrollcommand=scrollbar.set)

    text_statistics.insert("end",
                           "<전체 정산 현황>\n"
                           f"전체 동전 개수 : {statistics["total_count"]}개\n"
                           f"전체 정산 금액 : {statistics["total_price"]:,}원\n")

    text_statistics.insert("end", "\n<동전 종류별 현황>\n")
    for price in [10, 50, 100, 500]:
        count = statistics["coin_counts"].get(price,0)
        total = statistics["coin_prices"].get(price,0)
        text_statistics.insert("end", f"{price}원 : {count}개 / {total:,}원\n")

    text_statistics.insert("end", "\n<날짜별 현황>\n")
    for date in statistics["date_counts"].index:
        count = statistics["date_counts"].get(date,0)
        total = statistics["date_prices"].get(date,0)
        text_statistics.insert("end", f"{date} : {count}개 / {total:,}원\n")

    text_statistics.insert("end", "\n<정산기별 현황>\n")
    for machine in ["A", "B", "C"]:
        count = statistics["machine_counts"].get(machine,0)
        total = statistics["machine_prices"].get(machine,0)
        text_statistics.insert("end", f"{machine} 정산기 : {count}개 / {total:,}원\n")

    text_statistics.insert("end", "\n<날짜 및 정산기별 현황>\n")
    for date, machine in statistics["date_machine_counts"].index:
        count = statistics["date_machine_counts"].get((date, machine), 0)
        total = statistics["date_machine_prices"].get((date, machine), 0)
        text_statistics.insert("end", f"{date} / {machine} 정산기 : {count}개 / {total:,}원\n")

    text_statistics.insert("end", "\n<동전 종류별 특징>\n")
    for price in [10, 50, 100, 500]:
        area_mean = statistics["coin_area_mean"].get(price,0)
        area_std = statistics["coin_area_std"].get(price,0)
        text_statistics.insert("end",
                               f"{price}원 : 평균 면적 {area_mean:,.2f} / 면적 표준편차 {area_std:,.2f}\n")

    text_statistics.insert("end", "\n<정산기별 금액 비율>\n")
    for machine in ["A", "B", "C"]:
        ratio = statistics["machine_ratio"].get(machine,0)
        text_statistics.insert("end",
                               f"{machine} 정산기 : {ratio:.2f}%\n")

    text_statistics.insert("end", "\n<최대 정산 통계>\n")
    # 최고 정산 날짜
    for date in statistics["max_date"].index:
        total = statistics["max_date"].get(date, 0)
        text_statistics.insert("end",
                               f"최고 정산 날짜 : {date} / {total:,}원\n")
    # 최고 정산기
    for machine in statistics["max_machine"].index:
        total = statistics["max_machine"].get(machine, 0)
        text_statistics.insert("end",
                               f"최고 정산기 : {machine} 정산기 / {total:,}원\n")
    # 최다 검출 동전
    for price in statistics["max_coin"].index:
        count = statistics["max_coin"].get(price, 0)
        text_statistics.insert("end",
                               f"최다 검출 동전 : {price}원 / {count}개\n")

    text_statistics.insert("end", "\n<이미지별 정산 금액>\n")
    for filename in statistics["image_prices"].index:
        total = statistics["image_prices"].get(filename, 0)
        text_statistics.insert("end", f"{filename} : {total:,}원\n")

    text_statistics.insert("end", "\n<고액 동전 현황>\n")
    coins_100up = statistics["coins_100up"]
    text_statistics.insert("end",
                           f"100원 이상 동전 개수 : {len(coins_100up)}개\n"
                           f"100원 이상 동전 합계 : {coins_100up['price'].sum():,}원\n")

    text_statistics.config(state="disabled")

def save_report(event=None):
    csv_path = Path("./coins.csv")
    if csv_path.exists() == False:
        messagebox.showwarning("경고", "파일이 존재하지 않습니다.")
        return

    try:
        df = pd.read_csv(csv_path, encoding="utf-8-sig")
    except Exception as e:
        messagebox.showerror("오류", f"CSV 파일 읽기 실패\n{e}")
        return

    if len(df) == 0:
        messagebox.showwarning("경고", "정산 데이터가 없습니다.")
        return

    statistics = cc.analyze_statistics(df)

    # 보고서 저장 위치 선택
    excel_path = filedialog.asksaveasfilename(
        parent=window,
        title="엑셀 보고서 저장",
        filetypes=[("엑셀 파일", "*.xlsx")]
    )

    if excel_path == "":
        return

    # 엑셀 보고서 저장
    try:
        cc.save_report(statistics, excel_path)
        messagebox.showinfo("저장 완료", "엑셀 보고서가 저장되었습니다.")
    except Exception as e:
        messagebox.showerror("오류", f"엑셀 보고서 저장 실패\n{e}")


# ------------------------------------------------
# 폰트 설정
# ------------------------------------------------
font_main = ("Malgun Gothic", 12)
font_menu = ("Malgun Gothic", 10)


# ------------------------------------------------
# 화면 배치
# ------------------------------------------------
window = tk.Tk()
window.title("무인 동전 정산 시스템")
window.geometry("1000x700")


# ------------------------------------------------
# 이미지 표시 영역 생성
# ------------------------------------------------
canvas = tk.Canvas(window, bg="white")
canvas.pack(fill="both", expand=True)


# ------------------------------------------------
# 메뉴바 생성
# ------------------------------------------------
menubar = tk.Menu(window, font=font_menu)

menu_file = tk.Menu(menubar, tearoff=False, font=font_menu)
menu_inspect = tk.Menu(menubar, tearoff=False, font=font_menu)
menu_analyze = tk.Menu(menubar, tearoff=False, font=font_menu)

menubar.add_cascade(label="파일", menu=menu_file)
menubar.add_cascade(label="검사", menu=menu_inspect)
menubar.add_cascade(label="분석", menu=menu_analyze)

window.config(menu=menubar)


#------------------------------------------------
# 하위 메뉴 설정
#------------------------------------------------
menu_file.add_command(label="이미지 열기", command=open_image, accelerator="Ctrl+O")
menu_file.add_command(label="폴더 열기", command=open_folder, accelerator="Ctrl+Shift+O")
menu_file.add_command(label="결과 저장", command=save_result, accelerator="Ctrl+S")
menu_file.add_separator()
menu_file.add_command(label="종료", command=close_window, accelerator="Ctrl+Q")

menu_inspect.add_command(label="현재 이미지 판정", command=inspect_image, accelerator="F5")
menu_inspect.add_command(label="전체 이미지 일괄 정산", command=inspect_all_images, accelerator="F6")

menu_analyze.add_command(label="정산 통계 조회", command=show_statistics, accelerator="F7")
menu_analyze.add_command(label="보고서 저장", command=save_report, accelerator="F8")


# ------------------------------------------------
# 단축키 설정
# ------------------------------------------------
window.bind("<Control-o>", open_image)
window.bind("<Control-Shift-O>", open_folder)
window.bind("<Right>", next_image)
window.bind("<Left>", previous_image)
window.bind("<Control-s>", save_result)
window.bind("<Control-q>", close_window)

window.bind("<F5>", inspect_image)
window.bind("<F6>", inspect_all_images)

window.bind("<F7>", show_statistics)
window.bind("<F8>", save_report)


update_menu()
window.mainloop()


