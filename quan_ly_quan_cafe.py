import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime
import hashlib
import winsound

class FlashScreen:
    def __init__(self, root, vai_tro, callback):
        self.root = root
        self.vai_tro = vai_tro
        self.callback = callback

        # Full màn hình, không viền
        self.root.overrideredirect(True)
        self.root.configure(bg="#1a0033")

        # Căn giữa màn hình
        self.root.update_idletasks()
        w = self.root.winfo_screenwidth()
        h = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+0+0")

        # Logo H + chữ HUY COFFEE siêu to
        frame = tk.Frame(self.root, bg="#1a0033")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(frame, text="H", font=("Helvetica", 180, "bold"), fg="#FFD700", bg="#1a0033").pack()

        tk.Label(frame, text="HUY COFFEE", font=("Brush Script MT", 120, "italic"), 
                 fg="#FFD700", bg="#1a0033").pack(pady=20)

        tk.Label(frame, text="58/22 Trần Hưng Đạo • Mỹ Thới • Long Xuyên • An Giang", 
                 font=("Arial", 24), fg="#ffffff", bg="#1a0033").pack(pady=10)

        tk.Label(frame, text=f"Chào mừng {vai_tro.upper()} đăng nhập hệ thống", 
                 font=("Arial", 20, "italic"), fg="#ff9999", bg="#1a0033").pack(pady=40)

        # Hiệu ứng nhấp nháy nhẹ
        self.blink_label = tk.Label(frame, text="● ● ●", font=("Arial", 30), fg="#FFD700", bg="#1a0033")
        self.blink_label.pack(pady=20)
        self.blink()

        # Tự động đóng sau 3.5 giây
        self.root.after(3500, self.close_flash)

    def blink(self):
        current_color = self.blink_label.cget("foreground")
        new_color = "white" if current_color == "#FFD700" else "#FFD700"
        self.blink_label.config(foreground=new_color)
        self.root.after(600, self.blink)

    def close_flash(self):
        self.root.destroy()
        # Tạo cửa sổ chính sau khi flash kết thúc
        main_root = tk.Tk()
        self.callback(main_root, self.vai_tro)
        main_root.mainloop()
class LoginWindow:
    def __init__(self, root, callback):
        self.root = root
        self.callback = callback
        self.root.title("Đăng nhập - Huy Coffee")
        self.root.geometry("400x500")
        self.root.resizable(False, False)
        self.root.configure(bg="#fff3e0")

        tk.Label(self.root, text="Huy Coffee", font=("Arial", 32, "bold"), bg="#fff3e0", fg="#cbe428").pack(pady=50)
        tk.Label(self.root, text="ĐĂNG NHẬP HỆ THỐNG", font=("Arial", 16), bg="#fff3e0").pack(pady=20)

        frame = tk.Frame(self.root, bg="#fff3e0")
        frame.pack(pady=20)

        tk.Label(frame, text="Tên đăng nhập:", bg="#fff3e0", font=("Arial", 12)).pack(anchor="w")
        self.entry_user = tk.Entry(frame, font=("Arial", 12), width=30)
        self.entry_user.pack(pady=5)
        self.entry_user.insert(0, "phucvu")

        tk.Label(frame, text="Mật khẩu:", bg="#fff3e0", font=("Arial", 12)).pack(anchor="w", pady=(15,0))
        self.entry_pass = tk.Entry(frame, font=("Arial", 12), width=30, show="*")
        self.entry_pass.pack(pady=5)

        tk.Button(frame, text="Đăng nhập", bg="#cbec0f", fg="white", font=("Arial", 14, "bold"),
                  width=20, height=2, command=self.dang_nhap).pack(pady=30)

        self.tao_tai_khoan_mac_dinh()

    def tao_tai_khoan_mac_dinh(self):
        conn = sqlite3.connect("cafe.db")
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS tai_khoan (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            vai_tro TEXT NOT NULL
        )''')
        default = [
            ("admin", hashlib.sha256("admin123".encode()).hexdigest(), "admin"),
            ("thungan", hashlib.sha256("123456".encode()).hexdigest(), "thungan"),
            ("phucvu", hashlib.sha256("phucvu".encode()).hexdigest(), "phucvu"),
        ]
        c.executemany("INSERT OR IGNORE INTO tai_khoan VALUES (?,?,?)", default)
        conn.commit()
        conn.close()

    def dang_nhap(self):
        user = self.entry_user.get().strip()
        pwd = hashlib.sha256(self.entry_pass.get().encode()).hexdigest()
        conn = sqlite3.connect("cafe.db")
        c = conn.cursor()
        c.execute("SELECT vai_tro FROM tai_khoan WHERE username=? AND password=?", (user, pwd))
        row = c.fetchone()
        conn.close()

        if row:
            self.root.destroy()  # Đóng login

            # Tạo flash screen
            flash_root = tk.Tk()
            FlashScreen(flash_root, row[0], lambda root, role: QuanLyQuanCafe(root, role))
        else:
            messagebox.showerror("Lỗi", "Sai tài khoản hoặc mật khẩu!")
class QuanLyQuanCafe:
    def __init__(self, root, vai_tro):
        self.root = root
        self.vai_tro = vai_tro
        self.root.title(f"Huy Coffee - [{vai_tro.upper()}]")
        self.root.geometry("1280x720")
        self.root.configure(bg="#fff3e0")

        self.conn = sqlite3.connect("cafe.db")
        self.create_tables()

        self.ban_hien_tai = None
        self.tong_truoc_giam = 0

        self.setup_ui()
        self.load_menu()
        self.cap_nhat_trang_thai_ban()

        if vai_tro != "admin":
            self.btn_admin.place_forget()
        if vai_tro == "phucvu":
            self.btn_thanh_toan.config(state="disabled", bg="#888888", fg="#cccccc", text="Thanh toán\n(Chỉ thu ngân)")
    def create_tables(self):
        c = self.conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS mon_an (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_mon TEXT NOT NULL,
            gia REAL NOT NULL,
            danh_muc TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS danh_muc (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_danh_muc TEXT UNIQUE NOT NULL
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS ban (
            so_ban INTEGER PRIMARY KEY,
            ghi_chu TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS hoa_don_tam (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ban_so INTEGER,
            ten_mon TEXT,
            gia REAL,
            so_luong INTEGER,
            thanh_tien REAL,
            thoi_gian TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS hoa_don_da_thanh_toan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ban_so INTEGER,
            tong_tien REAL,
            giam_gia REAL,
            khach_tra REAL,
            ngay_checkin TEXT,
            ngay_checkout TEXT
        )''')
        self.conn.commit()

        danh_muc_default = ["Cà phê", "Trà sữa", "Trà trái cây", "Sinh tố", "Nước ép", "Hải sản", "Món ăn", "Nước ngọt"]
        c.executemany("INSERT OR IGNORE INTO danh_muc (ten_danh_muc) VALUES (?)", [(x,) for x in danh_muc_default])
        for i in range(1, 9):
            c.execute("INSERT OR IGNORE INTO ban (so_ban) VALUES (?)", (i,))

        if c.execute("SELECT COUNT(*) FROM mon_an").fetchone()[0] == 0:
            mon_mau = [
                ("Cà phê đen", 25000, "Cà phê"), ("Cà phê sữa", 30000, "Cà phê"), ("Bạc xỉu", 35000, "Cà phê"),
                ("Trà sữa trân châu", 45000, "Trà sữa"), ("Trà đào cam sả", 50000, "Trà trái cây"),
                ("Sinh tố dâu", 55000, "Sinh tố"), ("Nước ép cam", 40000, "Nước ép"),
                ("Mực một nắng", 200000, "Hải sản"), ("Bò né", 85000, "Món ăn"), ("7up", 12000, "Nước ngọt")
            ]
            c.executemany("INSERT INTO mon_an (ten_mon, gia, danh_muc) VALUES (?, ?, ?)", mon_mau)
        self.conn.commit()

    def setup_ui(self):
        # === TRÁI: Các bàn ===
        frame_trai = tk.Frame(self.root, bg="#fff3e0")
        frame_trai.pack(side=tk.LEFT, padx=20, pady=60)
        self.ban_buttons = {}
        for i in range(1, 9):
            r, c = (i-1)//4, (i-1)%4
            btn = tk.Button(frame_trai, text=f"Bàn {i}\nTrống", bg="#00bcd4", fg="black",
                            width=12, height=5, font=("Arial", 11, "bold"),
                            command=lambda x=i: self.chon_ban(x))
            btn.grid(row=r, column=c, padx=12, pady=12)
            self.ban_buttons[i] = btn

        # === GIỮA: Đặt món ===
        frame_giua = tk.Frame(self.root, bg="#fff3e0")
        frame_giua.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        tk.Label(frame_giua, text="Danh mục", bg="#fff3e0", font=("Arial", 12)).pack(anchor="w", pady=(0,5))
        self.cb_danh_muc = ttk.Combobox(frame_giua, state="readonly", width=30)
        self.cb_danh_muc.pack(anchor="w", pady=5)
        self.cb_danh_muc.bind("<<ComboboxSelected>>", self.loc_mon_theo_danh_muc)

        self.cb_mon = ttk.Combobox(frame_giua, state="readonly", width=50)
        self.cb_mon.pack(anchor="w", pady=5)

        frame_add = tk.Frame(frame_giua, bg="#fff3e0")
        frame_add.pack(anchor="w", pady=10)
        tk.Button(frame_add, text="Thêm món", bg="#4caf50", fg="white", command=self.them_mon_vao_ban).pack(side=tk.LEFT)
        self.spin_sl = tk.Spinbox(frame_add, from_=1, to=99, width=6)
        self.spin_sl.pack(side=tk.LEFT, padx=10)
        self.spin_sl.delete(0, "end"); self.spin_sl.insert(0, "1")

        cols = ("ten_mon", "gia", "so_luong", "thanh_tien")
        self.tree = ttk.Treeview(frame_giua, columns=cols, show="headings", height=20)
        self.tree.heading("ten_mon", text="Tên món"); self.tree.heading("gia", text="Giá")
        self.tree.heading("so_luong", text="SL"); self.tree.heading("thanh_tien", text="Thành tiền")
        self.tree.column("ten_mon", width=300); self.tree.column("gia", width=100, anchor="e")
        self.tree.column("so_luong", width=80, anchor="center"); self.tree.column("thanh_tien", width=130, anchor="e")
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)

        # === PHẢI: Thanh toán ===
        frame_phai = tk.Frame(self.root, bg="#fff3e0", width=280)
        frame_phai.pack(side=tk.RIGHT, fill=tk.Y, padx=20, pady=60)
        frame_phai.pack_propagate(False)

        tk.Label(frame_phai, text="H", font=("Arial", 90, "bold"), bg="#e0f710", fg="white", width=4, height=2).pack(pady=20)
        tk.Button(frame_phai, text="Chuyển bàn", bg="#2196f3", fg="white", height=2, width=18, command=self.chuyen_ban).pack(pady=10)
        self.cb_ban_moi = ttk.Combobox(frame_phai, values=[f"Bàn {i}" for i in range(1,9)], state="readonly", width=15)
        self.cb_ban_moi.pack(pady=5)

        self.btn_thanh_toan = tk.Button(frame_phai, text="Thanh toán", bg="#ff5722", fg="white",
                                        font=("Arial", 16, "bold"), height=2, width=18, command=self.thanh_toan)
        self.btn_thanh_toan.pack(pady=30)

        tk.Label(frame_phai, text="Giảm giá (số tiền hoặc %)", bg="#fff3e0").pack()
        self.entry_giam_gia = tk.Entry(frame_phai, font=("Arial", 14), width=16, justify="right")
        self.entry_giam_gia.pack(pady=8)
        self.entry_giam_gia.insert(0, "0")
        self.entry_giam_gia.bind('<KeyRelease>', self.cap_nhat_tong_tien_sau_giam)

       

        # Nút Admin - chỉ hiện cho admin
        self.btn_admin = tk.Button(self.root, text="Admin", bg="#949a1b", fg="white", font=("Arial", 14, "bold"),
                                   command=self.mo_admin)
        if self.vai_tro == "admin":
            self.btn_admin.place(x=15, y=15)
        

    # ==================== CÁC HÀM BÁN HÀNG ====================
    def load_menu(self):
        c = self.conn.cursor()
        c.execute("SELECT ten_danh_muc FROM danh_muc ORDER BY ten_danh_muc")
        dm = [r[0] for r in c.fetchall()]
        self.cb_danh_muc['values'] = dm
        if dm:
            self.cb_danh_muc.current(0)
            self.loc_mon_theo_danh_muc(None)

    def loc_mon_theo_danh_muc(self, event):
        dm = self.cb_danh_muc.get()
        c = self.conn.cursor()
        c.execute("SELECT ten_mon FROM mon_an WHERE danh_muc=?", (dm,))
        self.cb_mon['values'] = [r[0] for r in c.fetchall()]
        if self.cb_mon['values']:
            self.cb_mon.current(0)

    def chon_ban(self, so_ban):
        self.ban_hien_tai = so_ban
        for i, btn in self.ban_buttons.items():
            btn.configure(relief="sunken" if i == so_ban else "raised", bd=6 if i == so_ban else 3)
        self.hien_thi_hoa_don_tam(so_ban)
        self.cb_ban_moi.set(f"Bàn {so_ban}")

    def them_mon_vao_ban(self):
        if not self.ban_hien_tai:
            messagebox.showwarning("Lỗi", "Chọn bàn trước!")
            return
        ten = self.cb_mon.get()
        if not ten: return
        c = self.conn.cursor()
        c.execute("SELECT gia FROM mon_an WHERE ten_mon=?", (ten,))
        gia = c.fetchone()[0]
        sl = int(self.spin_sl.get())
        tt = gia * sl
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO hoa_don_tam (ban_so, ten_mon, gia, so_luong, thanh_tien, thoi_gian) VALUES (?,?,?,?,?,?)",
                  (self.ban_hien_tai, ten, gia, sl, tt, now))
        self.conn.commit()
        self.cap_nhat_trang_thai_ban()
        self.hien_thi_hoa_don_tam(self.ban_hien_tai)

    def hien_thi_hoa_don_tam(self, ban_so):
        for i in self.tree.get_children():
            self.tree.delete(i)
        c = self.conn.cursor()
        c.execute("SELECT ten_mon, gia, so_luong, thanh_tien FROM hoa_don_tam WHERE ban_so=?", (ban_so,))
        tong = 0
        for row in c.fetchall():
            self.tree.insert("", "end", values=row)
            tong += row[3]
        self.tong_truoc_giam = tong
        self.cap_nhat_tong_tien_sau_giam()

    def cap_nhat_tong_tien_sau_giam(self, event=None):
        try:
            txt = self.entry_giam_gia.get().strip()
            if txt.endswith('%'):
                giam = self.tong_truoc_giam * float(txt[:-1]) / 100
            else:
                giam = float(txt or 0)
            tong_sau = max(0, self.tong_truoc_giam - giam)
            self.label_tong_tien.config(text=f"{int(tong_sau):,} đ".replace(",", "."))
        except:
            pass

    def chuyen_ban(self):
        if not self.ban_hien_tai: return
        ban_moi = self.cb_ban_moi.get()
        if not ban_moi: return
        ban_moi_no = int(ban_moi.split()[1])
        if ban_moi_no == self.ban_hien_tai: return
        c = self.conn.cursor()
        c.execute("UPDATE hoa_don_tam SET ban_so=? WHERE ban_so=?", (ban_moi_no, self.ban_hien_tai))
        self.conn.commit()
        messagebox.showinfo("OK", f"Đã chuyển sang {ban_moi}")
        self.cap_nhat_trang_thai_ban()
        self.chon_ban(ban_moi_no)

    def thanh_toan(self):
        if self.vai_tro == "phucvu":
            messagebox.showwarning("Không có quyền", "Chỉ thu ngân hoặc admin mới được thanh toán!")
            return
        if not self.ban_hien_tai: return
        tong_truoc = self.tong_truoc_giam
        txt = self.entry_giam_gia.get().strip()
        giam = tong_truoc * float(txt[:-1])/100 if txt.endswith('%') else float(txt or 0)
        khach_tra = max(0, tong_truoc - giam)
        now = datetime.now().strftime("%d/%m/%Y %H:%M")
        if messagebox.askyesno("Thanh toán", f"Khách trả: {int(khach_tra):,} đ".replace(",", ".")):
            c = self.conn.cursor()
            c.execute("INSERT INTO hoa_don_da_thanh_toan (ban_so, tong_tien, giam_gia, khach_tra, ngay_checkin, ngay_checkout) VALUES (?,?,?,?,?,?)",
                      (self.ban_hien_tai, tong_truoc, giam, khach_tra, now, now))
            c.execute("DELETE FROM hoa_don_tam WHERE ban_so=?", (self.ban_hien_tai,))
            self.conn.commit()
            self.hien_thi_hoa_don_tam(self.ban_hien_tai)
            self.cap_nhat_trang_thai_ban()
            self.entry_giam_gia.delete(0, "end")
            self.entry_giam_gia.insert(0, "0")
            messagebox.showinfo("Thành công", "Thanh toán xong!")

    def cap_nhat_trang_thai_ban(self):
        c = self.conn.cursor()
        for i in range(1,9):
            c.execute("SELECT COUNT(*) FROM hoa_don_tam WHERE ban_so=?", (i,))
            co_khach = c.fetchone()[0] > 0
            btn = self.ban_buttons[i]
            btn.configure(text=f"Bàn {i}\nCó khách" if co_khach else f"Bàn {i}\nTrống",
                          bg="#9c27b0" if co_khach else "#00bcd4", fg="white" if co_khach else "black")

    def mo_admin(self):
        if self.vai_tro != "admin":
            messagebox.showwarning("Không có quyền", "Chỉ Admin mới vào được!")
            return
        AdminWindow(self.conn, self.load_menu)

    def cap_nhat_menu_sau_khi_thay_doi_danh_muc(self):
        self.load_menu()
        # ==================== QUẢN LÝ GIAO HÀNG ====================
   
class AdminWindow:
    
    def __init__(self, conn, callback):
        self.conn = conn
        self.callback = callback
        self.window = tk.Toplevel()
        self.window.title("Admin - Quản lý quán")
        self.window.geometry("1200x700")
        self.window.configure(bg="#f5f5f5")

        self.notebook = ttk.Notebook(self.window)
        self.tab_doanh_thu = ttk.Frame(self.notebook)
        self.tab_mon_an = ttk.Frame(self.notebook)
        self.tab_ban = ttk.Frame(self.notebook)
        self.tab_danh_muc = ttk.Frame(self.notebook)
        self.tab_tai_khoan = ttk.Frame(self.notebook)  # TAB MỚI

        self.notebook.add(self.tab_doanh_thu, text="   Doanh thu   ")
        self.notebook.add(self.tab_mon_an, text="   Món ăn   ")
        self.notebook.add(self.tab_ban, text="   Quản lý Bàn   ")
        self.notebook.add(self.tab_danh_muc, text="   Danh mục   ")
        self.notebook.add(self.tab_tai_khoan, text="   Tài khoản   ")  # TAB MỚI
        self.notebook.pack(expand=1, fill="both", padx=10, pady=10)

        self.setup_doanh_thu()
        self.setup_mon_an()
        self.setup_quan_ly_ban()
        self.setup_quan_ly_danh_muc()
        self.setup_quan_ly_tai_khoan()

    def setup_quan_ly_tai_khoan(self):
        frame_top = tk.Frame(self.tab_tai_khoan, bg="#f5f5f5")
        frame_top.pack(fill=tk.X, pady=10, padx=20)

        tk.Button(frame_top, text="Thêm tài khoản", bg="#4caf50", fg="white", command=self.them_tai_khoan).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_top, text="Đổi mật khẩu", bg="#ff9800", fg="white", command=self.doi_mat_khau).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_top, text="Thay đổi quyền", bg="#2196f3", fg="white", command=self.thay_doi_quyen).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_top, text="Xóa tài khoản", bg="#f44336", fg="white", command=self.xoa_tai_khoan).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_top, text="Làm mới", bg="#607d8b", fg="white", command=self.hien_tai_khoan).pack(side=tk.LEFT, padx=20)

        cols = ("username", "vai_tro")
        self.tree_tk = ttk.Treeview(self.tab_tai_khoan, columns=cols, show="headings", height=25)
        self.tree_tk.heading("username", text="Tên đăng nhập")
        self.tree_tk.heading("vai_tro", text="Quyền hạn")
        self.tree_tk.column("username", width=300, anchor="w")
        self.tree_tk.column("vai_tro", width=200, anchor="center")
        self.tree_tk.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.hien_tai_khoan()

    def hien_tai_khoan(self):
        for i in self.tree_tk.get_children():
            self.tree_tk.delete(i)
        c = self.conn.cursor()
        c.execute("SELECT username, vai_tro FROM tai_khoan ORDER BY username")
        for user, role in c.fetchall():
            color = "#d32f2f" if user == "admin" else "black"
            self.tree_tk.insert("", "end", values=(user, role.upper()), tags=(user,))
            self.tree_tk.tag_configure(user, foreground=color)

    def them_tai_khoan(self):
        # Tạo cửa sổ popup đẹp
        popup = tk.Toplevel(self.window)
        popup.title("Thêm tài khoản mới")
        popup.geometry("380x280")
        popup.resizable(False, False)
        popup.configure(bg="#f0f0f0")
        popup.grab_set()  # khóa cửa sổ chính cho đến khi đóng popup

        # Căn giữa cửa sổ
        popup.transient(self.window)
        popup.geometry("+%d+%d" % (self.window.winfo_rootx() + 200, self.window.winfo_rooty() + 100))

        tk.Label(popup, text="THÊM TÀI KHOẢN MỚI", font=("Arial", 16, "bold"), bg="#f0f0f0", fg="#1976d2").pack(pady=15)

        frame = tk.Frame(popup, bg="#f0f0f0")
        frame.pack(pady=10, padx=30)

        # Tên đăng nhập
        tk.Label(frame, text="Tên đăng nhập:", bg="#f0f0f0", font=("Arial", 11)).grid(row=0, column=0, sticky="w", pady=8)
        entry_user = tk.Entry(frame, font=("Arial", 11), width=28)
        entry_user.grid(row=0, column=1, pady=8)

        # Mật khẩu
        tk.Label(frame, text="Mật khẩu:", bg="#f0f0f0", font=("Arial", 11)).grid(row=1, column=0, sticky="w", pady=8)
        entry_pass = tk.Entry(frame, font=("Arial", 11), width=28, show="*")
        entry_pass.grid(row=1, column=1, pady=8)

        # Quyền hạn
        tk.Label(frame, text="Quyền hạn:", bg="#f0f0f0", font=("Arial", 11)).grid(row=2, column=0, sticky="w", pady=8)
        cb_role = ttk.Combobox(frame, values=["phucvu", "thungan", "admin"], state="readonly", width=25, font=("Arial", 11))
        cb_role.grid(row=2, column=1, pady=8)
        cb_role.set("phucvu")  # mặc định

        def luu_tai_khoan():
            username = entry_user.get().strip().lower()
            password = entry_pass.get()
            role = cb_role.get()

            if not username or not password:
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!", parent=popup)
                return
            if len(username) < 3:
                messagebox.showerror("Lỗi", "Tên đăng nhập phải từ 3 ký tự!", parent=popup)
                return
            if len(password) < 4:
                messagebox.showerror("Lỗi", "Mật khẩu phải từ 4 ký tự!", parent=popup)
                return

            # Kiểm tra trùng
            c = self.conn.cursor()
            c.execute("SELECT COUNT(*) FROM tai_khoan WHERE username=?", (username,))
            if c.fetchone()[0] > 0:
                messagebox.showerror("Lỗi", "Tên đăng nhập đã tồn tại!", parent=popup)
                return

            # Lưu vào DB
            hash_pass = hashlib.sha256(password.encode()).hexdigest()
            self.conn.execute("INSERT INTO tai_khoan (username, password, vai_tro) VALUES (?,?,?)",
                              (username, hash_pass, role))
            self.conn.commit()

            messagebox.showinfo("Thành công", f"Đã tạo tài khoản:\n{username.upper()} - {role.upper()}", parent=popup)
            popup.destroy()
            self.hien_tai_khoan()  # làm mới danh sách

        # Nút
        frame_btn = tk.Frame(popup, bg="#f0f0f0")
        frame_btn.pack(pady=20)
        tk.Button(frame_btn, text="Thêm tài khoản", bg="#4caf50", fg="white", font=("Arial", 11, "bold"),
                  width=15, command=luu_tai_khoan).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_btn, text="Hủy", bg="#f44336", fg="white", font=("Arial", 11),
                  width=10, command=popup.destroy).pack(side=tk.LEFT, padx=10)

    def doi_mat_khau(self):
        sel = self.tree_tk.selection()
        if not sel:
            messagebox.showwarning("Lỗi", "Chọn tài khoản cần đổi mật khẩu!")
            return
        user = self.tree_tk.item(sel[0], "values")[0]
        pwd = simpledialog.askstring("Đổi mật khẩu", f"Nhập mật khẩu mới cho {user}:", show="*")
        if not pwd: return
        hash_pwd = hashlib.sha256(pwd.encode()).hexdigest()
        self.conn.execute("UPDATE tai_khoan SET password=? WHERE username=?", (hash_pwd, user))
        self.conn.commit()
        messagebox.showinfo("Thành công", "Đổi mật khẩu thành công!")

    def thay_doi_quyen(self):
        sel = self.tree_tk.selection()
        if not sel:
            messagebox.showwarning("Lỗi", "Chọn tài khoản cần thay đổi quyền!")
            return
        user = self.tree_tk.item(sel[0], "values")[0]
        if user == "admin":
            messagebox.showwarning("Không được phép", "Không thể thay đổi quyền của admin chính!")
            return
        role_hien_tai = self.tree_tk.item(sel[0], "values")[1].lower()
        roles = ["phucvu", "thungan", "admin"]
        role_moi = simpledialog.askstring("Thay đổi quyền", 
            f"Quyền hiện tại: {role_hien_tai.upper()}\nNhập quyền mới (phucvu / thungan / admin):").lower()
        if role_moi not in roles:
            messagebox.showerror("Lỗi", "Quyền không hợp lệ!")
            return
        self.conn.execute("UPDATE tai_khoan SET vai_tro=? WHERE username=?", (role_moi, user))
        self.conn.commit()
        self.hien_tai_khoan()
        messagebox.showinfo("Thành công", f"Đã đổi quyền {user} → {role_moi.upper()}")

    def xoa_tai_khoan(self):
        sel = self.tree_tk.selection()
        if not sel:
            messagebox.showwarning("Lỗi", "Chọn tài khoản cần xóa!")
            return
        user = self.tree_tk.item(sel[0], "values")[0]
        if user == "admin":
            messagebox.showwarning("Không được phép", "Không thể xóa tài khoản admin chính!")
            return
        if messagebox.askyesno("Xác nhận", f"Xóa tài khoản {user} thật chứ?"):
            self.conn.execute("DELETE FROM tai_khoan WHERE username=?", (user,))
            self.conn.commit()
            self.hien_tai_khoan()
            messagebox.showinfo("Thành công", "Đã xóa tài khoản!")

    # ==================== TAB DOANH THU ====================
    def setup_doanh_thu(self):
        frame_top = tk.Frame(self.tab_doanh_thu, bg="#f5f5f5")
        frame_top.pack(fill=tk.X, pady=15, padx=20)
        tk.Label(frame_top, text="Từ ngày:", bg="#f5f5f5").pack(side=tk.LEFT)
        self.entry_from = tk.Entry(frame_top, width=12)
        self.entry_from.pack(side=tk.LEFT, padx=5)
        self.entry_from.insert(0, "01/01/2025")
        tk.Label(frame_top, text="đến:", bg="#f5f5f5").pack(side=tk.LEFT, padx=(20,0))
        self.entry_to = tk.Entry(frame_top, width=12)
        self.entry_to.pack(side=tk.LEFT, padx=5)
        self.entry_to.insert(0, datetime.now().strftime("%d/%m/%Y"))
        tk.Button(frame_top, text="Thống kê", bg="#2196f3", fg="white", command=self.hien_thi_doanh_thu).pack(side=tk.LEFT, padx=15)

        cols = ("ban", "total", "checkout", "checkin")
        self.tree_dt = ttk.Treeview(self.tab_doanh_thu, columns=cols, show="headings", height=23)
        for h, t in zip(cols, ["Bàn", "Tổng tiền", "Ngày thanh toán", "Check-in"]):
            self.tree_dt.heading(h, text=t)
        for col, w in zip(cols, [120, 150, 180, 180]):
            self.tree_dt.column(col, width=w, anchor="center" if col in ["ban","checkout"] else "e")
        self.tree_dt.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        frame_bot = tk.Frame(self.tab_doanh_thu, bg="#e0e0e0", height=70)
        frame_bot.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=10)
        frame_bot.pack_propagate(False)
        self.label_tong_dt = tk.Label(frame_bot, text="Tổng doanh thu: 0 đ", font=("Arial", 18, "bold"), bg="#e0e0e0", fg="#d32f2f")
        self.label_tong_dt.pack(expand=True)
        self.hien_thi_doanh_thu()

    def hien_thi_doanh_thu(self):
        for i in self.tree_dt.get_children(): self.tree_dt.delete(i)
        try:
            start = datetime.strptime(self.entry_from.get(), "%d/%m/%Y").strftime("%d/%m/%Y")
            end = datetime.strptime(self.entry_to.get(), "%d/%m/%Y").strftime("%d/%m/%Y")
        except:
            start = "01/01/2000"; end = "31/12/2030"

        c = self.conn.cursor()
        c.execute("""SELECT ban_so, khach_tra, ngay_checkout, ngay_checkin 
                      FROM hoa_don_da_thanh_toan 
                      WHERE substr(ngay_checkout,1,10) BETWEEN ? AND ? 
                      ORDER BY id DESC""", (start, end))
        tong = 0
        for ban, tien, out, inn in c.fetchall():
            self.tree_dt.insert("", "end", values=(f"Bàn {ban}", f"{int(tien):,} đ".replace(",", "."), out, inn or "-"))
            tong += tien
        self.label_tong_dt.config(text=f"Tổng doanh thu: {int(tong):,} đ".replace(",", "."))

    # ==================== TAB MÓN ĂN ====================
    def setup_mon_an(self):
        frame_nut = tk.Frame(self.tab_mon_an, bg="#f5f5f5")
        frame_nut.pack(fill=tk.X, pady=10, padx=10)
        
        
        for text, cmd in [("Xem", self.hien_thi_mon_an), ("Thêm", self.them_mon), ("Sửa", self.sua_mon), ("Xóa", self.xoa_mon)]:
            tk.Button(frame_nut, text=text, bg="#4F554F", fg="white", width=12, command=cmd).pack(side=tk.LEFT, padx=5)
           
        cols = ("id", "gia", "ten_mon", "danh_muc")
        self.tree_mon = ttk.Treeview(self.tab_mon_an, columns=cols, show="headings", height=23)
        self.tree_mon.heading("id", text="ID"); self.tree_mon.heading("gia", text="Giá")
        self.tree_mon.heading("ten_mon", text="Tên món"); self.tree_mon.heading("danh_muc", text="Danh mục")
        self.tree_mon.column("id", width=80, anchor="center"); self.tree_mon.column("gia", width=130, anchor="e")
        self.tree_mon.column("ten_mon", width=400); self.tree_mon.column("danh_muc", width=150)
        self.tree_mon.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10,0))
        self.tree_mon.bind("<<TreeviewSelect>>", self.chon_mon)  # ĐÃ SỬA LỖI TẠI ĐÂY

        frame_form = tk.Frame(self.tab_mon_an, bg="#f5f5f5", width=320)
        frame_form.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=20)
        frame_form.pack_propagate(False)

        tk.Label(frame_form, text="Tìm kiếm:", bg="#f5f5f5", font=("Arial", 11, "bold")).pack(anchor="w", pady=(0,5))
        self.entry_tim = tk.Entry(frame_form)
        self.entry_tim.pack(fill=tk.X, pady=5)
        self.entry_tim.bind('<KeyRelease>', lambda e: self.tim_mon())

        labels = ["ID:", "Tên món:", "Danh mục:", "Giá:"]
        self.entries_mon = {}
        for i, label in enumerate(labels):
            tk.Label(frame_form, text=label, bg="#f5f5f5").pack(anchor="w", pady=(20 if i else 30, 0))
            if "Danh mục" in label:
                self.cb_dm_mon = ttk.Combobox(frame_form, state="readonly")
                self.cap_nhat_combobox_danh_muc()
                self.cb_dm_mon.pack(fill=tk.X, pady=5)
                self.entries_mon["danh_muc"] = self.cb_dm_mon
            else:
                e = tk.Entry(frame_form)
                e.pack(fill=tk.X, pady=5)
                key = label[:-1].lower().replace(" ", "_")
                self.entries_mon[key] = e
                if "id" in label.lower():
                    e.config(state="readonly", bg="#eee")
        self.hien_thi_mon_an()

    def cap_nhat_combobox_danh_muc(self):
        c = self.conn.cursor()
        c.execute("SELECT ten_danh_muc FROM danh_muc ORDER BY ten_danh_muc")
        dm = [r[0] for r in c.fetchall()]
        if hasattr(self, 'cb_dm_mon'):
            self.cb_dm_mon['values'] = dm
            if dm: self.cb_dm_mon.current(0)

    def hien_thi_mon_an(self):
        for i in self.tree_mon.get_children(): self.tree_mon.delete(i)
        c = self.conn.cursor()
        c.execute("SELECT id, gia, ten_mon, danh_muc FROM mon_an ORDER BY id")
        for row in c.fetchall():
            self.tree_mon.insert("", "end", values=row)
        self.cap_nhat_combobox_danh_muc()

    def tim_mon(self):
        kw = self.entry_tim.get().lower()
        for i in self.tree_mon.get_children(): self.tree_mon.delete(i)
        c = self.conn.cursor()
        c.execute("SELECT id, gia, ten_mon, danh_muc FROM mon_an WHERE lower(ten_mon) LIKE ?", (f"%{kw}%",))
        for row in c.fetchall():
            self.tree_mon.insert("", "end", values=row)

    def chon_mon(self, event):
        sel = self.tree_mon.focus()
        if not sel: return
        v = self.tree_mon.item(sel, "values")
        self.entries_mon["id"].config(state="normal")
        self.entries_mon["id"].delete(0, tk.END)
        self.entries_mon["id"].insert(0, v[0])
        self.entries_mon["id"].config(state="readonly")
        self.entries_mon["tên_món"].delete(0, tk.END)
        self.entries_mon["tên_món"].insert(0, v[2])
        self.entries_mon["giá"].delete(0, tk.END)
        self.entries_mon["giá"].insert(0, v[1])
        self.entries_mon["danh_muc"].set(v[3])

    def them_mon(self):
        ten = self.entries_mon["tên_món"].get().strip()
        gia = self.entries_mon["giá"].get().strip()
        dm = self.entries_mon["danh_muc"].get()
        if not all([ten, gia, dm]):
            messagebox.showwarning("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return
        try: float(gia)
        except:
            messagebox.showerror("Lỗi", "Giá phải là số!")
            return
        c = self.conn.cursor()
        c.execute("INSERT INTO mon_an (ten_mon, gia, danh_muc) VALUES (?,?,?)", (ten, float(gia), dm))
        self.conn.commit()
        self.hien_thi_mon_an()
        self.callback()
        messagebox.showinfo("Thành công", "Đã thêm món mới!")

    def sua_mon(self):
        idm = self.entries_mon["id"].get()
        if not idm:
            messagebox.showwarning("Lỗi", "Vui lòng chọn món cần sửa!")
            return
        ten = self.entries_mon["tên_món"].get().strip()
        gia = self.entries_mon["giá"].get().strip()
        dm = self.entries_mon["danh_muc"].get()
        try: float(gia)
        except:
            messagebox.showerror("Lỗi", "Giá phải là số!")
            return
        c = self.conn.cursor()
        c.execute("UPDATE mon_an SET ten_mon=?, gia=?, danh_muc=? WHERE id=?", (ten, float(gia), dm, idm))
        self.conn.commit()
        self.hien_thi_mon_an()
        self.callback()
        messagebox.showinfo("Thành công", "Đã cập nhật món!")

    def xoa_mon(self):
        idm = self.entries_mon["id"].get()
        if not idm:
            messagebox.showwarning("Lỗi", "Vui lòng chọn món cần xóa!")
            return
        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa món này?"):
            c = self.conn.cursor()
            c.execute("DELETE FROM mon_an WHERE id=?", (idm,))
            self.conn.commit()
            self.hien_thi_mon_an()
            self.callback()
            for k in ["tên_món", "giá"]:
                self.entries_mon[k].delete(0, tk.END)
            self.entries_mon["danh_muc"].set("")
            messagebox.showinfo("Thành công", "Đã xóa món!")

    # ==================== TAB QUẢN LÝ BÀN ====================
    def setup_quan_ly_ban(self):
        frame_nut = tk.Frame(self.tab_ban, bg="#f5f5f5")
        frame_nut.pack(fill=tk.X, pady=10, padx=10)
        for text, cmd in [("Xem", self.hien_thi_ban), ("Thêm", self.them_ban), ("Sửa", self.sua_ban), ("Xóa", self.xoa_ban)]:
            tk.Button(frame_nut, text=text, bg="#455a64", fg="white", width=12, font=("Arial", 10, "bold"), command=cmd).pack(side=tk.LEFT, padx=5)

        cols = ("so_ban", "trang_thai", "ghi_chu")
        self.tree_ban = ttk.Treeview(self.tab_ban, columns=cols, show="headings", height=23)
        self.tree_ban.heading("so_ban", text="Số bàn")
        self.tree_ban.heading("trang_thai", text="Trạng thái")
        self.tree_ban.heading("ghi_chu", text="Ghi chú")
        self.tree_ban.column("so_ban", width=150, anchor="center")
        self.tree_ban.column("trang_thai", width=150, anchor="center")
        self.tree_ban.column("ghi_chu", width=450)
        self.tree_ban.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10,0))
        self.tree_ban.bind("<<TreeviewSelect>>", self.chon_ban_admin)

        frame_form = tk.Frame(self.tab_ban, bg="#f5f5f5", width=320)
        frame_form.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=20)
        frame_form.pack_propagate(False)

        tk.Label(frame_form, text="Số bàn:", bg="#f5f5f5", font=("Arial", 11)).pack(anchor="w", pady=(40,5))
        self.entry_so_ban = tk.Entry(frame_form, font=("Arial", 11), state="readonly", bg="#eee")
        self.entry_so_ban.pack(fill=tk.X, pady=5)

        tk.Label(frame_form, text="Ghi chú:", bg="#f5f5f5", font=("Arial", 11)).pack(anchor="w", pady=(30,5))
        self.entry_ghi_chu = tk.Entry(frame_form, font=("Arial", 11))
        self.entry_ghi_chu.pack(fill=tk.X, pady=5)

        tk.Button(frame_form, text="Làm mới trạng thái", bg="#ff9800", fg="white", font=("Arial", 11, "bold"),
                  command=self.hien_thi_ban).pack(pady=30)

        self.hien_thi_ban()

    def hien_thi_ban(self):
        for i in self.tree_ban.get_children(): self.tree_ban.delete(i)
        c = self.conn.cursor()
        c.execute("SELECT so_ban, ghi_chu FROM ban ORDER BY so_ban")
        for so_ban, ghi_chu in c.fetchall():
            c.execute("SELECT COUNT(*) FROM hoa_don_tam WHERE ban_so=?", (so_ban,))
            trang_thai = "Có khách" if c.fetchone()[0] > 0 else "Trống"
            self.tree_ban.insert("", "end", values=(f"Bàn {so_ban}", trang_thai, ghi_chu or ""))

    def chon_ban_admin(self, event):
        sel = self.tree_ban.focus()
        if not sel: return
        v = self.tree_ban.item(sel, "values")
        so = v[0].replace("Bàn ", "")
        self.entry_so_ban.config(state="normal")
        self.entry_so_ban.delete(0, tk.END)
        self.entry_so_ban.insert(0, so)
        self.entry_so_ban.config(state="readonly")
        self.entry_ghi_chu.delete(0, tk.END)
        self.entry_ghi_chu.insert(0, v[2])

    def them_ban(self):
        so = simpledialog.askinteger("Thêm bàn", "Nhập số bàn mới (1-50):", minvalue=1, maxvalue=50)
        if not so: return
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM ban WHERE so_ban=?", (so,))
        if c.fetchone()[0] > 0:
            messagebox.showwarning("Lỗi", f"Bàn {so} đã tồn tại!")
            return
        ghi_chu = simpledialog.askstring("Ghi chú", "Ghi chú cho bàn mới (không bắt buộc):")
        c.execute("INSERT INTO ban (so_ban, ghi_chu) VALUES (?, ?)", (so, ghi_chu))
        self.conn.commit()
        self.hien_thi_ban()
        messagebox.showinfo("Thành công", f"Đã thêm Bàn {so}!")

    def sua_ban(self):
        so_str = self.entry_so_ban.get().strip()
        if not so_str:
            messagebox.showwarning("Lỗi", "Vui lòng chọn bàn cần sửa!")
            return
        so = int(so_str)
        ghi_chu = self.entry_ghi_chu.get()
        c = self.conn.cursor()
        c.execute("UPDATE ban SET ghi_chu=? WHERE so_ban=?", (ghi_chu, so))
        self.conn.commit()
        self.hien_thi_ban()
        messagebox.showinfo("Thành công", "Đã cập nhật ghi chú!")

    def xoa_ban(self):
        so_str = self.entry_so_ban.get().strip()
        if not so_str:
            messagebox.showwarning("Lỗi", "Vui lòng chọn bàn cần xóa!")
            return
        so = int(so_str)
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM hoa_don_tam WHERE ban_so=?", (so,))
        if c.fetchone()[0] > 0:
            messagebox.showwarning("Lỗi", f"Bàn {so} đang có khách, không thể xóa!")
            return
        if messagebox.askyesno("Xác nhận", f"Xóa Bàn {so} thật chứ?"):
            c.execute("DELETE FROM ban WHERE so_ban=?", (so,))
            self.conn.commit()
            self.hien_thi_ban()
            self.entry_so_ban.config(state="normal"); self.entry_so_ban.delete(0, tk.END); self.entry_so_ban.config(state="readonly")
            self.entry_ghi_chu.delete(0, tk.END)
            messagebox.showinfo("Thành công", f"Đã xóa Bàn {so}!")

    # ==================== TAB QUẢN LÝ DANH MỤC ====================
    def setup_quan_ly_danh_muc(self):
        frame_nut = tk.Frame(self.tab_danh_muc, bg="#f5f5f5")
        frame_nut.pack(fill=tk.X, pady=10, padx=10)
        tk.Button(frame_nut, text="Thêm", bg="#4caf50", fg="white", width=12, command=self.them_danh_muc).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_nut, text="Sửa", bg="#ff9800", fg="white", width=12, command=self.sua_danh_muc).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_nut, text="Xóa", bg="#f44336", fg="white", width=12, command=self.xoa_danh_muc).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_nut, text="Làm mới", bg="#2196f3", fg="white", width=12, command=self.hien_thi_danh_muc).pack(side=tk.LEFT, padx=5)

        self.tree_dm = ttk.Treeview(self.tab_danh_muc, columns=("id", "ten"), show="headings", height=25)
        self.tree_dm.heading("id", text="ID")
        self.tree_dm.heading("ten", text="Tên danh mục")
        self.tree_dm.column("id", width=100, anchor="center")
        self.tree_dm.column("ten", width=400)
        self.tree_dm.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.tree_dm.bind("<<TreeviewSelect>>", lambda e: None)

        self.hien_thi_danh_muc()

    def hien_thi_danh_muc(self):
        for i in self.tree_dm.get_children(): self.tree_dm.delete(i)
        c = self.conn.cursor()
        c.execute("SELECT id, ten_danh_muc FROM danh_muc ORDER BY ten_danh_muc")
        for row in c.fetchall():
            self.tree_dm.insert("", "end", values=row)

    def them_danh_muc(self):
        ten = simpledialog.askstring("Thêm danh mục", "Nhập tên danh mục mới:")
        if not ten or not ten.strip(): return
        ten = ten.strip()
        c = self.conn.cursor()
        try:
            c.execute("INSERT INTO danh_muc (ten_danh_muc) VALUES (?)", (ten,))
            self.conn.commit()
            self.hien_thi_danh_muc()
            self.cap_nhat_combobox_danh_muc()
            self.callback()
            messagebox.showinfo("Thành công", f"Đã thêm danh mục: {ten}")
        except sqlite3.IntegrityError:
            messagebox.showwarning("Lỗi", "Danh mục đã tồn tại!")

    def sua_danh_muc(self):
        sel = self.tree_dm.selection()
        if not sel:
            messagebox.showwarning("Lỗi", "Chọn danh mục cần sửa!")
            return
        id_dm = self.tree_dm.item(sel[0], "values")[0]
        ten_cu = self.tree_dm.item(sel[0], "values")[1]
        ten_moi = simpledialog.askstring("Sửa danh mục", "Nhập tên mới:", initialvalue=ten_cu)
        if not ten_moi or ten_moi.strip() == "": return
        ten_moi = ten_moi.strip()
        if ten_moi == ten_cu: return
        c = self.conn.cursor()
        try:
            c.execute("UPDATE danh_muc SET ten_danh_muc=? WHERE id=?", (ten_moi, id_dm))
            c.execute("UPDATE mon_an SET danh_muc=? WHERE danh_muc=?", (ten_moi, ten_cu))
            self.conn.commit()
            self.hien_thi_danh_muc()
            self.cap_nhat_combobox_danh_muc()
            self.callback()
            messagebox.showinfo("Thành công", "Đã sửa danh mục!")
        except sqlite3.IntegrityError:
            messagebox.showwarning("Lỗi", "Tên danh mục đã tồn tại!")

    def xoa_danh_muc(self):
        sel = self.tree_dm.selection()
        if not sel:
            messagebox.showwarning("Lỗi", "Chọn danh mục cần xóa!")
            return
        ten = self.tree_dm.item(sel[0], "values")[1]
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM mon_an WHERE danh_muc=?", (ten,))
        if c.fetchone()[0] > 0:
            messagebox.showwarning("Không thể xóa", f"Danh mục '{ten}' còn món ăn!\nHãy xóa hoặc chuyển món trước.")
            return
        if messagebox.askyesno("Xác nhận", f"Xóa danh mục '{ten}' thật chứ?"):
            c.execute("DELETE FROM danh_muc WHERE ten_danh_muc=?", (ten,))
            self.conn.commit()
            self.hien_thi_danh_muc()
            self.cap_nhat_combobox_danh_muc()
            self.callback()
            messagebox.showinfo("Thành công", "Đã xóa danh mục!")

# ============================== CHẠY CHƯƠNG TRÌNH ==============================
if __name__ == "__main__":
    root = tk.Tk()
    LoginWindow(root, lambda role: QuanLyQuanCafe(tk.Tk(), role))
    root.mainloop()

