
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

    window.title(f"무인 동전 정산 시스템 - {image_file_path.name}")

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

def save_result(event=None):
    if image_result is None:
        messagebox.showwarning("경고", "먼저 이미지 판정을 진행해주세요.")
        return

    # 파일명 형식 확인
    parts = image_file_path.stem.split("_")

    if len(parts) != 3:
        messagebox.showwarning("경고", "파일명 형식이 올바르지 않습니다.")
        return

    # 날짜 및 정산기 추출
    date = parts[0]
    machine = parts[1]

    # 결과 저장
    result_folder = Path("./results")
    result_folder.mkdir(exist_ok=True)

    save_path = result_folder / image_file_path.name
    success = cv2.imwrite(str(save_path), image_result)

    if success == False:
        messagebox.showerror("오류", "결과 이미지를 저장할 수 없습니다.")
        return

    for coin in coin_list:
        coin["filename"] = image_file_path.name
        coin["date"] = date
        coin["machine"] = machine

    csv_path = Path("./coins.csv")

    if csv_path.exists():
        df = pd.read_csv(csv_path, encoding="utf-8-sig")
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
    df.to_csv(csv_path, encoding="utf-8-sig", index=False)
    messagebox.showinfo("저장 완료", "결과 이미지 및 동전 정보가 저장되었습니다.")

def close_window(event=None):
    window.destroy()

def inspect_image(event=None):
    global image_result, coin_list

    if image_original is None:
        messagebox.showwarning("경고", "먼저 이미지를 열어주세요.")
        return

    image_result, coin_list = cc.analyze_image(image_original)

    show_image(image_result)

def inspect_all_images(event=None):
    if folder_path is None:
        messagebox.showwarning("경고", "먼저 이미지 폴더를 열어주세요.")
        return

    result_folder = Path("./results")
    result_folder.mkdir(exist_ok=True)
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
        parts = file.stem.split("_")

        if len(parts) != 3:
            fail_count += 1
            continue

        date = parts[0]
        machine = parts[1]

        result, coins = cc.analyze_image(image)

        save_path = result_folder / file.name
        success = cv2.imwrite(str(save_path), result)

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
        df = pd.read_csv(csv_path, encoding="utf-8-sig")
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
    df.to_csv(csv_path, encoding="utf-8-sig", index=False)

    messagebox.showinfo(
        title="일괄 정산 완료",
        message=f"전체 이미지 : {len(file_list)}장\n"
                f"정산 성공 : {success_count}장\n"
                f"정산 실패 : {fail_count}장"
    )

def show_statistics(event=None):
    pass

def save_report(event=None):
    pass


# ------------------------------------------------
# 폰트 설정
# ------------------------------------------------
font_title = ("Malgun Gothic", 16, "bold")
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


window.mainloop()