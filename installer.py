import os
import sys
import shutil
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageDraw, ImageTk

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

def create_shortcut(target_exe, shortcut_path, icon_path=None, description="Lumina Ekran Parlaklığı"):
    try:
        import win32com.client
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.TargetPath = target_exe
        shortcut.WorkingDirectory = os.path.dirname(target_exe)
        shortcut.Description = description
        if icon_path and os.path.exists(icon_path):
            shortcut.IconLocation = f"{icon_path},0"
        shortcut.Save()
        return True
    except Exception:
        # PowerShell alternatifi (win32com yoksa)
        try:
            ps_script = f"""
            $WshShell = New-Object -comObject WScript.Shell
            $Shortcut = $WshShell.CreateShortcut('{shortcut_path}')
            $Shortcut.TargetPath = '{target_exe}'
            $Shortcut.WorkingDirectory = '{os.path.dirname(target_exe)}'
            $Shortcut.Description = '{description}'
            if ('{icon_path}' -ne '' -and (Test-Path '{icon_path}')) {{
                $Shortcut.IconLocation = '{icon_path},0'
            }}
            $Shortcut.Save()
            """
            import subprocess
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True, creationflags=0x08000000)
            return True
        except Exception as e:
            print("Shortcut error:", e)
            return False

class LuminaInstaller:
    def __init__(self, root):
        self.root = root
        self.root.title("Lumina v3.3 - Kurulum Sihirbazı")
        self.root.geometry("480x420")
        self.root.resizable(False, False)
        self.root.configure(bg='#0e0e12')

        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass

        # Ortala
        self.center_window()

        self.install_dir = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Programs', 'Lumina')

        self.setup_ui()

    def center_window(self):
        self.root.update_idletasks()
        w = 480
        h = 420
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def setup_ui(self):
        # 1. Başlık ve Logo Kartı
        header = tk.Frame(self.root, bg='#16161e', padx=20, pady=16)
        header.pack(fill='x')

        logo_path = get_resource_path("logo.png")
        if os.path.exists(logo_path):
            try:
                im = Image.open(logo_path).resize((48, 48), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(im)
                lbl_logo = tk.Label(header, image=self.logo_img, bg='#16161e')
                lbl_logo.pack(side='left', padx=(0, 14))
            except Exception:
                pass

        t_frame = tk.Frame(header, bg='#16161e')
        t_frame.pack(side='left')

        lbl_t1 = tk.Label(t_frame, text="Lumina Kurulum Sihirbazı", font=("Segoe UI Variable Display", 13, "bold"), fg='#ffffff', bg='#16161e')
        lbl_t1.pack(anchor='w')

        lbl_t2 = tk.Label(t_frame, text="Windows 11 Donanımsal Parlaklık, Gece Işığı & Ses Booster", font=("Segoe UI", 9), fg='#818cf8', bg='#16161e')
        lbl_t2.pack(anchor='w')

        # 2. Gövde
        body = tk.Frame(self.root, bg='#0e0e12', padx=24, pady=18)
        body.pack(fill='both', expand=True)

        info_lbl = tk.Label(
            body,
            text="Lumina bilgisayarınıza kurulmaya hazır. Kurulum yöneticisi gerekli dosyaları kopyalayacak ve sisteminize entegre edecektir.",
            font=("Segoe UI", 9),
            fg='#a1a1aa',
            bg='#0e0e12',
            wraplength=430,
            justify='left'
        )
        info_lbl.pack(anchor='w', pady=(0, 14))

        # Dizin Göstergesi
        dir_box = tk.Frame(body, bg='#1c1c24', padx=12, pady=8, highlightthickness=1, highlightbackground='#2a2a38')
        dir_box.pack(fill='x', pady=(0, 14))

        dir_title = tk.Label(dir_box, text="Hedef Kurulum Klasörü:", font=("Segoe UI", 8, "bold"), fg='#71717a', bg='#1c1c24')
        dir_title.pack(anchor='w')

        dir_val = tk.Label(dir_box, text=self.install_dir, font=("Segoe UI", 8), fg='#e4e4e7', bg='#1c1c24')
        dir_val.pack(anchor='w')

        # Kısayol Seçenekleri
        self.var_desktop = tk.BooleanVar(value=True)
        chk_desk = tk.Checkbutton(
            body,
            text="Masaüstüne Lumina Kısayolu Ekle",
            variable=self.var_desktop,
            font=("Segoe UI", 9),
            fg='#f4f4f5',
            bg='#0e0e12',
            activebackground='#0e0e12',
            activeforeground='#ffffff',
            selectcolor='#27272a',
            cursor="hand2"
        )
        chk_desk.pack(anchor='w', pady=2)

        self.var_startmenu = tk.BooleanVar(value=True)
        chk_start = tk.Checkbutton(
            body,
            text="Başlat Menüsü Programlarına Ekle",
            variable=self.var_startmenu,
            font=("Segoe UI", 9),
            fg='#f4f4f5',
            bg='#0e0e12',
            activebackground='#0e0e12',
            activeforeground='#ffffff',
            selectcolor='#27272a',
            cursor="hand2"
        )
        chk_start.pack(anchor='w', pady=2)

        self.var_launch = tk.BooleanVar(value=True)
        chk_launch = tk.Checkbutton(
            body,
            text="Kurulum tamamlandıktan sonra Lumina'yı başlat",
            variable=self.var_launch,
            font=("Segoe UI", 9),
            fg='#818cf8',
            bg='#0e0e12',
            activebackground='#0e0e12',
            activeforeground='#818cf8',
            selectcolor='#27272a',
            cursor="hand2"
        )
        chk_launch.pack(anchor='w', pady=(2, 10))

        # İlerleme Çubuğu (Kurulum Sırasında)
        self.progress = ttk.Progressbar(body, orient='horizontal', mode='determinate')

        # 3. Alt Butonlar
        footer = tk.Frame(self.root, bg='#16161e', padx=20, pady=12)
        footer.pack(fill='x', side='bottom')

        self.btn_cancel = tk.Button(
            footer,
            text="İptal",
            font=("Segoe UI", 9),
            fg='#d4d4d8',
            bg='#27272a',
            activebackground='#3f3f46',
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            command=self.root.destroy
        )
        self.btn_cancel.pack(side='right', padx=(6, 0))

        self.btn_install = tk.Button(
            footer,
            text="Şimdi Kur",
            font=("Segoe UI", 9, "bold"),
            fg='#ffffff',
            bg='#4f46e5',
            activebackground='#6366f1',
            bd=0,
            padx=20,
            pady=6,
            cursor="hand2",
            command=self.start_installation
        )
        self.btn_install.pack(side='right')

    def start_installation(self):
        self.btn_install.config(state='disabled')
        self.btn_cancel.config(state='disabled')
        self.progress.pack(fill='x', pady=6)
        self.progress['value'] = 20
        self.root.update()

        try:
            # Hedef dizini oluştur
            os.makedirs(self.install_dir, exist_ok=True)
            self.progress['value'] = 40
            self.root.update()

            # Kaynak dosyayı kopyala
            src_exe = get_resource_path("Lumina.exe")
            target_exe = os.path.join(self.install_dir, "Lumina.exe")

            if os.path.exists(src_exe):
                shutil.copy2(src_exe, target_exe)
            else:
                # Geliştirme ortamında dist/Lumina.exe varsa onu al
                dev_exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist", "Lumina.exe")
                if os.path.exists(dev_exe):
                    shutil.copy2(dev_exe, target_exe)

            # İkonları kopyala
            for ic in ["app_icon.ico", "logo.png"]:
                src_ic = get_resource_path(ic)
                if os.path.exists(src_ic):
                    shutil.copy2(src_ic, os.path.join(self.install_dir, ic))

            target_ico = os.path.join(self.install_dir, "app_icon.ico")
            self.progress['value'] = 70
            self.root.update()

            # Kısayollar
            if self.var_desktop.get():
                desktop_dir = os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop')
                # OneDrive Masaüstü kontrolü
                onedrive_desk = os.path.join(os.environ.get('USERPROFILE', ''), 'OneDrive', 'Masaüstü')
                if os.path.exists(onedrive_desk):
                    desktop_dir = onedrive_desk
                shortcut_desk = os.path.join(desktop_dir, "Lumina.lnk")
                create_shortcut(target_exe, shortcut_desk, target_ico)

            if self.var_startmenu.get():
                programs_dir = os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Windows', 'Start Menu', 'Programs')
                shortcut_sm = os.path.join(programs_dir, "Lumina.lnk")
                create_shortcut(target_exe, shortcut_sm, target_ico)

            self.progress['value'] = 100
            self.root.update()

            messagebox.showinfo("Kurulum Tamamlandı", "Lumina başarıyla kuruldu!\nMasaüstü ve Başlat Menüsünden erişebilirsiniz.")

            if self.var_launch.get():
                import subprocess
                subprocess.Popen([target_exe], cwd=self.install_dir)

            self.root.destroy()

        except Exception as e:
            messagebox.showerror("Kurulum Hatası", f"Kurulum sırasında bir hata oluştu:\n{e}")
            self.btn_install.config(state='normal')
            self.btn_cancel.config(state='normal')


def main():
    root = tk.Tk()
    app = LuminaInstaller(root)
    root.mainloop()

if __name__ == '__main__':
    main()
