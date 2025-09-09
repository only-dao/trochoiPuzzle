import tkinter as tk
from tkinter import messagebox
import random
import time
import heapq
from PIL import Image, ImageTk, ImageDraw
import os
# =============================
#  Thuật toán và tiện ích chung
# =============================
class GiaiPuzzle:
    def __init__(self, trang_thai_dau):
        self.trang_thai_dau = trang_thai_dau  # tuple 9 phần tử
        self.trang_thai_dich = tuple(range(1, 9)) + (0,)
        self.kich_thuoc = 3

    def tim_o_trong(self, trang_thai):
        for i in range(self.kich_thuoc):
            for j in range(self.kich_thuoc):
                if trang_thai[i * self.kich_thuoc + j] == 0:
                    return i, j
        return None

    def lay_cac_o_ke(self, trang_thai):
        i_trong, j_trong = self.tim_o_trong(trang_thai)
        cac_o_ke = []
        cac_buoc_di = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # phải, xuống, trái, lên

        for di, dj in cac_buoc_di:
            i_moi, j_moi = i_trong + di, j_trong + dj
            if 0 <= i_moi < self.kich_thuoc and 0 <= j_moi < self.kich_thuoc:
                vi_tri_moi = i_moi * self.kich_thuoc + j_moi
                vi_tri_cu = i_trong * self.kich_thuoc + j_trong
                trang_thai_moi = list(trang_thai)
                trang_thai_moi[vi_tri_cu], trang_thai_moi[vi_tri_moi] = (
                    trang_thai_moi[vi_tri_moi],
                    trang_thai_moi[vi_tri_cu],
                )
                cac_o_ke.append(tuple(trang_thai_moi))
        return cac_o_ke

    def khoang_cach_manhattan(self, trang_thai):
        khoang_cach = 0
        for i in range(self.kich_thuoc):
            for j in range(self.kich_thuoc):
                gia_tri = trang_thai[i * self.kich_thuoc + j]
                if gia_tri != 0:
                    i_dich = (gia_tri - 1) // self.kich_thuoc
                    j_dich = (gia_tri - 1) % self.kich_thuoc
                    khoang_cach += abs(i - i_dich) + abs(j - j_dich)
        return khoang_cach
    def giai_a_sao(self):
        start = self.trang_thai_dau
        goal = self.trang_thai_dich

        # priority queue phần tử: (f, g, tie, state)
        pq = []
        tie = 0
        h0 = self.khoang_cach_manhattan(start)
        heapq.heappush(pq, (h0, 0, tie, start))

        parent = {start: None}
        gscore = {start: 0}
        closed = set()
        so_duyet = 0

        while pq:
            f, g, _, state = heapq.heappop(pq)
            if state in closed:
                continue
            closed.add(state)
            so_duyet += 1

            if state == goal:
                # reconstruct path (không gồm trạng thái đầu)
                path = []
                cur = state
                while parent[cur] is not None:
                    path.append(cur)
                    cur = parent[cur]
                path.reverse()
                return path, so_duyet

            for nb in self.lay_cac_o_ke(state):
                tentative_g = g + 1
                if nb in closed and tentative_g >= gscore.get(nb, 10**9):
                    continue
                if tentative_g < gscore.get(nb, 10**9):
                    gscore[nb] = tentative_g
                    parent[nb] = state
                    tie += 1
                    h = self.khoang_cach_manhattan(nb)
                    heapq.heappush(pq, (tentative_g + h, tentative_g, tie, nb))

        return None, so_duyet


def la_trang_thai_solvable(trang_thai):
    """Kiểm tra solvable cho 8-puzzle (3x3): số nghịch đảo phải chẵn."""
    arr = [x for x in trang_thai if x != 0]
    inv = 0
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] > arr[j]:
                inv += 1
    return inv % 2 == 0


# =============================
#  Giao diện trò chơi
# =============================
class TroChoiPuzzle:
    def __init__(self, cua_so):
        self.cua_so = cua_so
        self.cua_so.title("Puzzle Game")
        self.cua_so.geometry("800x700")
        self.cua_so.resizable(False, False)
        self.nen = None

        # Tạo thư mục assets nếu chưa tồn tại
        if not os.path.exists("assets"):
            os.makedirs("assets")

        # Tạo hình nền mặc định nếu thiếu
        self.tao_hinh_nen_mac_dinh()

        # Tải hình nền
        self.hinh_nen = {
            "trang_chu": self.tai_hinh_nen("home_bg.png"),
            "choi_game": self.tai_hinh_nen("game_bg.png"),
            "giai_puzzle": self.tai_hinh_nen("solve_bg.png"),
        }

        self.hien_thi_trang_chu()

    # --------- Nền ---------
    def tao_hinh_nen_mac_dinh(self):
        mau_nen = {
            "home_bg.png": ("#2C3E50", "#4CA1AF"),
            "game_bg.png": ("#3498DB", "#2C3E50"),
            "solve_bg.png": ("#8E44AD", "#3498DB"),
        }
        for ten_file, mau in mau_nen.items():
            duong_dan = os.path.join("assets", ten_file)
            if not os.path.exists(duong_dan):
                anh = Image.new("RGB", (800, 700), color=mau[0])
                ve = ImageDraw.Draw(anh)
                for i in range(700):
                    r = int(i / 700 * (int(mau[1][1:3], 16) - int(mau[0][1:3], 16)) + int(mau[0][1:3], 16))
                    g = int(i / 700 * (int(mau[1][3:5], 16) - int(mau[0][3:5], 16)) + int(mau[0][3:5], 16))
                    b = int(i / 700 * (int(mau[1][5:7], 16) - int(mau[0][5:7], 16)) + int(mau[0][5:7], 16))
                    ve.line([(0, i), (800, i)], fill=(r, g, b))
                anh.save(duong_dan)

    def tai_hinh_nen(self, ten_file):
        try:
            duong_dan = os.path.join("assets", ten_file)
            anh = Image.open(duong_dan)
            anh = anh.resize((800, 700), Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(anh)
        except Exception:
            return None

    def dat_hinh_nen(self, loai_nen):
        # Hủy nền cũ nếu có để tránh chồng lớp
        if self.nen is not None:
            try:
                self.nen.destroy()
            except Exception:
                pass
        if self.hinh_nen.get(loai_nen):
            self.nen = tk.Label(self.cua_so, image=self.hinh_nen[loai_nen])
            self.nen.place(x=0, y=0, relwidth=1, relheight=1)
            self.nen.lower()

    def clear_widgets(self):
        for widget in self.cua_so.winfo_children():
            # giữ lại self.nen vì sẽ dùng lại
            if widget is not self.nen:
                widget.destroy()

    # --------- Màn hình ---------
    def hien_thi_trang_chu(self):
        self.clear_widgets()
        self.dat_hinh_nen("trang_chu")

        frame_chinh = tk.Frame(self.cua_so, bg="white", relief="raised", bd=2)
        frame_chinh.place(relx=0.5, rely=0.5, anchor="center", width=400, height=400)

        tieu_de = tk.Label(
            frame_chinh,
            text="🎮 Puzzle Game",
            font=("Arial", 24, "bold"),
            bg="white",
            fg="#2C3E50",
        )
        tieu_de.pack(pady=30)

        frame_nut = tk.Frame(frame_chinh, bg="white")
        frame_nut.pack(pady=30)

        tk.Button(
            frame_nut,
            text="🎯 Chơi Game",
            font=("Arial", 14),
            width=15,
            height=2,
            command=self.hien_thi_man_choi,
            bg="#3498DB",
            fg="white",
            relief="raised",
            bd=3,
        ).pack(pady=10)

        tk.Button(
            frame_nut,
            text="🧩 Giải Puzzle",
            font=("Arial", 14),
            width=15,
            height=2,
            command=self.hien_thi_man_giai,
            bg="#8E44AD",
            fg="white",
            relief="raised",
            bd=3,
        ).pack(pady=10)

        tk.Button(
            frame_nut,
            text="🚪 Thoát",
            font=("Arial", 14),
            width=15,
            height=2,
            command=self.cua_so.quit,
            bg="#E74C3C",
            fg="white",
            relief="raised",
            bd=3,
        ).pack(pady=10)

    def hien_thi_man_choi(self):
        self.clear_widgets()
        self.dat_hinh_nen("choi_game")

        self.kich_thuoc_bang = 3
        self.vi_tri_trong = (self.kich_thuoc_bang - 1, self.kich_thuoc_bang - 1)
        self.so_buoc = 0
        self.thoi_gian_bat_dau = time.time()
        self.thang = False

        frame_chinh = tk.Frame(self.cua_so, bg="white", relief="raised", bd=2)
        frame_chinh.place(relx=0.5, rely=0.5, anchor="center", width=520, height=540)

        tieu_de = tk.Label(
            frame_chinh,
            text="🎯 Chơi Puzzle",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#2C3E50",
        )
        tieu_de.pack(pady=10)

        frame_thong_tin = tk.Frame(frame_chinh, bg="white")
        frame_thong_tin.pack(pady=5)
        self.nhan_so_buoc = tk.Label(frame_thong_tin, text="📊 Bước: 0", font=("Arial", 12), bg="white")
        self.nhan_so_buoc.pack(side=tk.LEFT, padx=20)
        self.nhan_thoi_gian = tk.Label(frame_thong_tin, text="⏱️ Thời gian: 0s", font=("Arial", 12), bg="white")
        self.nhan_thoi_gian.pack(side=tk.LEFT, padx=20)

        # Bảng 3x3
        self.cac_o = []
        self.tao_bang(frame_chinh)

        frame_nut = tk.Frame(frame_chinh, bg="white")
        frame_nut.pack(pady=10)

        tk.Button(
            frame_nut,
            text="🔀 Trộn",
            font=("Arial", 12),
            command=self.tron_cac_o,
            bg="#F39C12",
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            frame_nut,
            text="🤖 Giải trạng thái",
            font=("Arial", 12),
            command=self.giai_trang_thai_hien_tai,
            bg="#27AE60",
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            frame_nut,
            text="🏠 Trang chủ",
            font=("Arial", 12),
            command=self.hien_thi_trang_chu,
            bg="#95A5A6",
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        # Khởi tạo mặc định (đã sắp xếp)
        for i in range(self.kich_thuoc_bang):
            for j in range(self.kich_thuoc_bang):
                if i == 2 and j == 2:
                    self.cac_o[i][j].config(text="", bg="#BDC3C7")
                else:
                    self.cac_o[i][j].config(text=str(i * 3 + j + 1), bg="#3498DB", fg="white")

        self.cap_nhat_thoi_gian()

    def tao_bang(self, parent):
        self.frame_bang = tk.Frame(parent, bg="white")
        self.frame_bang.pack(pady=10)
        for i in range(self.kich_thuoc_bang):
            hang = []
            for j in range(self.kich_thuoc_bang):
                # LUÔN gán sự kiện click cho cả 9 label để sửa lỗi ô thứ 9 không click được
                nhan = tk.Label(
                    self.frame_bang,
                    text="",
                    width=4,
                    height=2,
                    borderwidth=2,
                    relief="solid",
                    bg="#BDC3C7" if (i == self.kich_thuoc_bang - 1 and j == self.kich_thuoc_bang - 1) else "#3498DB",
                    fg="white" if not (i == self.kich_thuoc_bang - 1 and j == self.kich_thuoc_bang - 1) else "black",
                    font=("Arial", 16, "bold"),
                )
                nhan.bind("<Button-1>", self.khi_nhan_o)

                if not (i == self.kich_thuoc_bang - 1 and j == self.kich_thuoc_bang - 1):
                    nhan.config(text=str(i * self.kich_thuoc_bang + j + 1))

                nhan.grid(row=i, column=j, padx=2, pady=2)
                hang.append(nhan)
            self.cac_o.append(hang)

    def khi_nhan_o(self, event):
        if self.thang:
            return
        nhan_duoc_nhan = event.widget
        vi_tri_nhan = None
        for i in range(self.kich_thuoc_bang):
            for j in range(self.kich_thuoc_bang):
                if self.cac_o[i][j] == nhan_duoc_nhan:
                    vi_tri_nhan = (i, j)
                    break
            if vi_tri_nhan:
                break
        # Không làm gì nếu click vào chính ô trống
        if vi_tri_nhan == self.vi_tri_trong:
            return
        if self.co_the_di_chuyen(vi_tri_nhan):
            self.di_chuyen_o(vi_tri_nhan)
            self.so_buoc += 1
            self.nhan_so_buoc.config(text=f"📊 Bước: {self.so_buoc}")
            if self.kiem_tra_thang():
                self.thang = True
                thoi_gian_choi = int(time.time() - self.thoi_gian_bat_dau)
                messagebox.showinfo(
                    "Chúc mừng",
                    f"🎉 Bạn đã hoàn thành puzzle!\n📊 Số bước: {self.so_buoc}\n⏱️ Thời gian: {thoi_gian_choi}s",
                )

    def co_the_di_chuyen(self, vi_tri):
        i, j = vi_tri
        i_trong, j_trong = self.vi_tri_trong
        return (abs(i - i_trong) == 1 and j == j_trong) or (abs(j - j_trong) == 1 and i == i_trong)

    def di_chuyen_o(self, vi_tri):
        i, j = vi_tri
        i_trong, j_trong = self.vi_tri_trong
        # chuyển text/màu
        self.cac_o[i_trong][j_trong].config(text=self.cac_o[i][j].cget("text"), bg="#3498DB", fg="white")
        self.cac_o[i][j].config(text="", bg="#BDC3C7", fg="black")
        self.vi_tri_trong = (i, j)

    def lay_trang_thai_hien_tai(self):
        arr = []
        for i in range(3):
            for j in range(3):
                t = self.cac_o[i][j].cget("text")
                if t == "":
                    arr.append(0)
                else:
                    arr.append(int(t))
        return arr

    def tron_cac_o(self):
        self.thang = False
        self.so_buoc = 0
        self.nhan_so_buoc.config(text="📊 Bước: 0")
        self.thoi_gian_bat_dau = time.time()

        # Tạo một trạng thái ngẫu nhiên hợp lệ (solvable)
        while True:
            cac_so = list(range(1, 9)) + [0]
            random.shuffle(cac_so)
            if la_trang_thai_solvable(cac_so):
                break

        # Gán lên board
        idx = 0
        for i in range(3):
            for j in range(3):
                val = cac_so[idx]
                if val == 0:
                    self.cac_o[i][j].config(text="", bg="#BDC3C7", fg="black")
                    self.vi_tri_trong = (i, j)
                else:
                    self.cac_o[i][j].config(text=str(val), bg="#3498DB", fg="white")
                idx += 1

    def kiem_tra_thang(self):
        so = 1
        for i in range(3):
            for j in range(3):
                if i == 2 and j == 2:
                    if self.cac_o[i][j].cget("text") != "":
                        return False
                else:
                    if self.cac_o[i][j].cget("text") != str(so):
                        return False
                    so += 1
        return True

    def cap_nhat_thoi_gian(self):
        if not self.thang:
            thoi_gian_choi = int(time.time() - self.thoi_gian_bat_dau)
            self.nhan_thoi_gian.config(text=f"⏱️ Thời gian: {thoi_gian_choi}s")
            self.cua_so.after(1000, self.cap_nhat_thoi_gian)

    def hien_thi_man_giai(self):
        self.clear_widgets()
        self.dat_hinh_nen("giai_puzzle")

        frame_chinh = tk.Frame(self.cua_so, bg="white", relief="raised", bd=2)
        frame_chinh.place(relx=0.5, rely=0.5, anchor="center", width=700, height=650)

        tk.Label(
            frame_chinh,
            text="🧩 GIẢI PUZZLE",
            font=("Arial", 20, "bold"),
            bg="white",
            fg="#2C3E50",
        ).pack(pady=15)

        tk.Label(
            frame_chinh, text="Nhập trạng thái puzzle (0 cho ô trống):", font=("Arial", 12), bg="white"
        ).pack(pady=5)

        frame_nhap = tk.Frame(frame_chinh, bg="white")
        frame_nhap.pack(pady=15)

        self.cac_o_nhap = []
        for i in range(3):
            hang = []
            for j in range(3):
                frame_o = tk.Frame(frame_nhap, bg="white", relief="solid", bd=1)
                frame_o.grid(row=i, column=j, padx=3, pady=3)
                o_nhap = tk.Entry(frame_o, width=4, font=("Arial", 18, "bold"), justify="center", bg="#ECF0F1", relief="flat")
                o_nhap.pack(padx=8, pady=8)
                hang.append(o_nhap)
            self.cac_o_nhap.append(hang)

        self.dat_gia_tri_mac_dinh()

        frame_nut = tk.Frame(frame_chinh, bg="white")
        frame_nut.pack(pady=15)

        tk.Button(
            frame_nut,
            text="GIẢI",
            font=("Arial", 14, "bold"),
            command=self.giai_puzzle,
            bg="#27AE60",
            fg="white",
            width=10,
            height=1,
            relief="raised",
            bd=3,
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            frame_nut,
            text="THOÁT",
            font=("Arial", 14, "bold"),
            command=self.hien_thi_trang_chu,
            bg="#E74C3C",
            fg="white",
            width=10,
            height=1,
            relief="raised",
            bd=3,
        ).pack(side=tk.LEFT, padx=10)

        frame_ket_qua = tk.Frame(frame_chinh, bg="white")
        frame_ket_qua.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        tk.Label(frame_ket_qua, text="📋 KẾT QUẢ GIẢI:", font=("Arial", 12, "bold"), bg="white").pack(
            anchor=tk.W, pady=(0, 5)
        )

        frame_van_ban = tk.Frame(frame_ket_qua)
        frame_van_ban.pack(fill=tk.BOTH, expand=True)
        self.van_ban_ket_qua = tk.Text(
            frame_van_ban,
            height=15,
            width=60,
            font=("Courier New", 10),
            bg="#F8F9F9",
            relief="solid",
            bd=1,
            wrap=tk.WORD,
        )
        thanh_cuon = tk.Scrollbar(frame_van_ban, orient=tk.VERTICAL, command=self.van_ban_ket_qua.yview)
        self.van_ban_ket_qua.configure(yscrollcommand=thanh_cuon.set)
        self.van_ban_ket_qua.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        thanh_cuon.pack(side=tk.RIGHT, fill=tk.Y)

        self.van_ban_ket_qua.insert(tk.END, "👉 Nhập trạng thái puzzle vào bảng trên\n")
        self.van_ban_ket_qua.insert(tk.END, "👉 Nhấn nút 'GIẢI' để xem các bước giải\n")
        self.van_ban_ket_qua.insert(tk.END, "👉 Nhấn 'THOÁT' để quay về trang chủ\n\n")
        self.van_ban_ket_qua.insert(tk.END, "💡 Gợi ý: Ví dụ khó [2,8,3,1,6,4,7,0,5]")

    def dat_gia_tri_mac_dinh(self):
        mac_dinh = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]
        for i in range(3):
            for j in range(3):
                self.cac_o_nhap[i][j].delete(0, tk.END)
                self.cac_o_nhap[i][j].insert(0, str(mac_dinh[i][j]))

    # ---------- Chức năng giải ----------
    def giai_puzzle(self):
        try:
            trang_thai_puzzle = []
            for i in range(3):
                for j in range(3):
                    gia_tri = self.cac_o_nhap[i][j].get().strip()
                    if gia_tri == "":
                        gia_tri = "0"
                    trang_thai_puzzle.append(int(gia_tri))

            if sorted(trang_thai_puzzle) != list(range(9)):
                messagebox.showerror("Lỗi", "Puzzle không hợp lệ! Cần đủ các số từ 0 đến 8, mỗi số một lần.")
                return

            if not la_trang_thai_solvable(trang_thai_puzzle):
                messagebox.showerror("Lỗi", "Puzzle này không có lời giải (unsolvable)!")
                return

            self.van_ban_ket_qua.delete(1.0, tk.END)
            self.van_ban_ket_qua.insert(tk.END, "🔄 Đang giải puzzle...\n")
            self.cua_so.update()

            giai = GiaiPuzzle(tuple(trang_thai_puzzle))
            t0 = time.time()
            loi_giai, so_duyet = giai.giai_a_sao()
            t1 = time.time()

            if loi_giai is not None:
                self.van_ban_ket_qua.delete(1.0, tk.END)
                self.van_ban_ket_qua.insert(tk.END, "✅ GIẢI THÀNH CÔNG!\n")
                self.van_ban_ket_qua.insert(tk.END, f"📊 Tổng số bước: {len(loi_giai)}\n")
                self.van_ban_ket_qua.insert(tk.END, f"🔎 Số trạng thái duyệt: {so_duyet}\n")
                self.van_ban_ket_qua.insert(tk.END, f"⏱️ Thời gian giải: {t1 - t0:.3f} giây\n\n")
                self.van_ban_ket_qua.insert(tk.END, "🔢 TRẠNG THÁI BAN ĐẦU:\n")
                self.hien_thi_trang_thai(trang_thai_puzzle)
                self.van_ban_ket_qua.insert(tk.END, "\n📋 CÁC BƯỚC GIẢI:\n")
                self.van_ban_ket_qua.insert(tk.END, "=" * 40 + "\n")
                for buoc, trang_thai in enumerate(loi_giai):
                    self.van_ban_ket_qua.insert(tk.END, f"\nBƯỚC {buoc + 1}:\n")
                    self.hien_thi_trang_thai(trang_thai)
                self.van_ban_ket_qua.insert(tk.END, "\n🎉 HOÀN THÀNH! Puzzle đã được giải.\n")
            else:
                self.van_ban_ket_qua.insert(tk.END, "❌ KHÔNG TÌM THẤY GIẢI PHÁP!\n")
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập số nguyên hợp lệ (0-8)!")

    def hien_thi_trang_thai(self, trang_thai):
        for i in range(3):
            hang = trang_thai[i * 3 : (i + 1) * 3]
            self.van_ban_ket_qua.insert(tk.END, "┌─────┬─────┬─────┐\n" if i == 0 else "├─────┼─────┼─────┤\n")
            self.van_ban_ket_qua.insert(tk.END, "│  ")
            for j, so in enumerate(hang):
                if so == 0:
                    self.van_ban_ket_qua.insert(tk.END, "   │  ")
                else:
                    self.van_ban_ket_qua.insert(tk.END, f"{so}  │  ")
            self.van_ban_ket_qua.insert(tk.END, "\n")
        self.van_ban_ket_qua.insert(tk.END, "└─────┴─────┴─────┘\n")

    # ---------- Giải trạng thái hiện tại ở màn chơi ----------
    def giai_trang_thai_hien_tai(self):
        trang_thai = self.lay_trang_thai_hien_tai()
        if not la_trang_thai_solvable(trang_thai):
            messagebox.showerror("Lỗi", "Trạng thái hiện tại không có lời giải (unsolvable)!")
            return
        giai = GiaiPuzzle(tuple(trang_thai))
        t0 = time.time()
        loi_giai, so_duyet = giai.giai_a_sao()
        t1 = time.time()
        if loi_giai is None:
            messagebox.showerror("Lỗi", "Không tìm thấy lời giải!")
            return
        # Thực hiện các bước di chuyển tự động (animate đơn giản)
        for tt in loi_giai:
            idx = 0
            for i in range(3):
                for j in range(3):
                    val = tt[idx]
                    if val == 0:
                        self.cac_o[i][j].config(text="", bg="#BDC3C7", fg="black")
                        self.vi_tri_trong = (i, j)
                    else:
                        self.cac_o[i][j].config(text=str(val), bg="#3498DB", fg="white")
                    idx += 1
            self.cua_so.update()
            time.sleep(0.05)  # tốc độ animate
        self.thang = True
        thoi_gian_choi = int(time.time() - self.thoi_gian_bat_dau)
        messagebox.showinfo(
            "Đã giải xong",
            f"Tự động giải hoàn tất!\n📊 Bước: {len(loi_giai)}\n🔎 Duyệt: {so_duyet}\n⏱️ A*: {t1 - t0:.3f}s\n⏱️ Bạn chơi: {thoi_gian_choi}s",
        )


if __name__ == "__main__":
    cua_so = tk.Tk()
    tro_choi = TroChoiPuzzle(cua_so)
    cua_so.mainloop()
