import os
import sys
import time
import shutil
import ctypes
import winreg
import subprocess

# High-DPI awareness before Tk initialization
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

APP_NAME = "Lumina"
APP_VERSION = "4.1.0"
APP_PUBLISHER = "Kayra"
REG_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
REG_UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\Lumina"
CREATE_NO_WINDOW = 0x08000000


def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


def get_desktop_dir():
    userprofile = os.environ.get('USERPROFILE', os.path.expanduser('~'))
    for candidate in (
        os.path.join(userprofile, 'OneDrive', 'Masaüstü'),
        os.path.join(userprofile, 'OneDrive', 'Desktop'),
        os.path.join(userprofile, 'Desktop'),
    ):
        if os.path.isdir(candidate):
            return candidate
    return os.path.join(userprofile, 'Desktop')


def get_startmenu_shortcut_path():
    return os.path.join(
        os.environ.get('APPDATA', ''),
        'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Lumina.lnk'
    )


def apply_dwm_dark_titlebar(window):
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 3)
        if hwnd:
            c_dark = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(c_dark), 4)
            c_round = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(c_round), 4)
    except Exception:
        pass


def stop_running_lumina():
    """Kurulum veya kaldırma öncesi çalışan Lumina.exe örneklerini güvenli şekilde kapatır."""
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", "Lumina.exe"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=CREATE_NO_WINDOW
        )
        time.sleep(0.35)
    except Exception:
        pass


def create_shortcut(target_exe, shortcut_path, icon_path=None, description="Lumina Ekran & Ses Kontrol Merkezi"):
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
        try:
            def _ps_esc(s):
                return (s or "").replace("'", "''")

            ps_script = f"""
            $WshShell = New-Object -comObject WScript.Shell
            $Shortcut = $WshShell.CreateShortcut('{_ps_esc(shortcut_path)}')
            $Shortcut.TargetPath = '{_ps_esc(target_exe)}'
            $Shortcut.WorkingDirectory = '{_ps_esc(os.path.dirname(target_exe))}'
            $Shortcut.Description = '{_ps_esc(description)}'
            if ('{_ps_esc(icon_path)}' -ne '' -and (Test-Path '{_ps_esc(icon_path)}')) {{
                $Shortcut.IconLocation = '{_ps_esc(icon_path)},0'
            }}
            $Shortcut.Save()
            """
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                check=True,
                creationflags=CREATE_NO_WINDOW
            )
            return True
        except Exception:
            return False


def register_uninstall_entry(install_dir, uninstall_exe, icon_path):
    """Windows Ayarlar > Yüklü Uygulamalar (Program Ekle/Kaldır) kaydını oluşturur."""
    try:
        total_kb = 0
        for root_d, _, files in os.walk(install_dir):
            for f in files:
                try:
                    total_kb += os.path.getsize(os.path.join(root_d, f)) // 1024
                except Exception:
                    pass

        key = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, REG_UNINSTALL_KEY, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, f"{APP_NAME} - Windows 11 Ekran & Ses Merkezi")
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, APP_PUBLISHER)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_dir)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, icon_path)
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{uninstall_exe}" --uninstall')
        winreg.SetValueEx(key, "QuietUninstallString", 0, winreg.REG_SZ, f'"{uninstall_exe}" --uninstall --silent')
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "EstimatedSize", 0, winreg.REG_DWORD, max(1024, total_kb))
        winreg.CloseKey(key)
    except Exception:
        pass


def remove_registry_entries():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_KEY, 0, winreg.KEY_SET_VALUE)
        try:
            winreg.DeleteValue(key, APP_NAME)
        except FileNotFoundError:
            pass
        winreg.CloseKey(key)
    except Exception:
        pass

    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REG_UNINSTALL_KEY)
    except Exception:
        pass


def run_uninstall(silent=False):
    install_dir = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Programs', 'Lumina')
    config_file = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Lumina_config.json')

    if not silent:
        root = tk.Tk()
        root.withdraw()
        confirm = messagebox.askyesno(
            f"{APP_NAME} Kaldır",
            f"{APP_NAME} bilgisayarınızdan tamamen kaldırılsın mı?\n\n"
            "• Çalışan uygulama durdurulacak\n"
            "• Masaüstü ve Başlat Menüsü kısayolları silinecek\n"
            "• Windows Başlangıç ve Yüklü Uygulamalar kayıtları temizlenecek",
            parent=root
        )
        root.destroy()
        if not confirm:
            return

    stop_running_lumina()
    remove_registry_entries()

    # Kısayolları sil
    for path in (
        os.path.join(get_desktop_dir(), "Lumina.lnk"),
        get_startmenu_shortcut_path(),
        config_file,
    ):
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass

    if not silent:
        root = tk.Tk()
        root.withdraw()
        messagebox.showinfo("Kaldırma Tamamlandı", f"{APP_NAME} sisteminizden başarıyla kaldırıldı.")
        root.destroy()

    # Kurulum klasörünü işlem kapandıktan 1 saniye sonra temizle (self-delete güvenli)
    if os.path.isdir(install_dir):
        try:
            subprocess.Popen(
                ["cmd", "/c", f'ping 127.0.0.1 -n 2 >nul & rmdir /s /q "{install_dir}"'],
                creationflags=CREATE_NO_WINDOW
            )
        except Exception:
            pass


class LuminaInstaller:
    def __init__(self, root):
        self.root = root
        try:
            dpi = ctypes.windll.user32.GetDpiForSystem()
            self.dpi_scale = (dpi / 96.0) if (dpi and dpi >= 96) else 1.0
        except Exception:
            self.dpi_scale = 1.0
        self.win_w = int(round(480 * self.dpi_scale))
        self.win_h = int(round(435 * self.dpi_scale))
        self.root.title(f"{APP_NAME} v{APP_VERSION} - Kurulum Sihirbazı")
        self.root.geometry(f"{self.win_w}x{self.win_h}")
        self.root.resizable(False, False)
        self.root.configure(bg='#1a1a20')

        ico_path = get_resource_path("app_icon.ico")
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass

        self.center_window()
        apply_dwm_dark_titlebar(self.root)

        self.install_dir = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Programs', 'Lumina')
        self.setup_ui()

    def center_window(self):
        self.root.update_idletasks()
        w, h = self.win_w, self.win_h
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def setup_ui(self):
        # 1. Başlık ve Logo Kartı
        header = tk.Frame(self.root, bg='#22222b', padx=20, pady=16)
        header.pack(fill='x')

        logo_path = get_resource_path("logo.png")
        if os.path.exists(logo_path):
            try:
                im = Image.open(logo_path).resize((44, 44), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(im)
                tk.Label(header, image=self.logo_img, bg='#22222b').pack(side='left', padx=(0, 14))
            except Exception:
                pass

        t_frame = tk.Frame(header, bg='#22222b')
        t_frame.pack(side='left')

        tk.Label(
            t_frame, text=f"{APP_NAME} v{APP_VERSION} Kurulum Sihirbazı",
            font=("Segoe UI Variable Display", 13, "bold"), fg='#ffffff', bg='#22222b'
        ).pack(anchor='w')

        tk.Label(
            t_frame, text="Windows 11 Çoklu Monitör Parlaklık, Ses Merkezi & Gece Işığı",
            font=("Segoe UI", 9), fg='#00e5ff', bg='#22222b'
        ).pack(anchor='w')

        # 2. Gövde
        body = tk.Frame(self.root, bg='#1a1a20', padx=24, pady=18)
        body.pack(fill='both', expand=True)

        tk.Label(
            body,
            text="Lumina bilgisayarınıza kurulmaya hazır. Eski bir sürüm çalışıyorsa otomatik kapatılıp sorunsuz güncellenecek ve Windows Yüklü Uygulamalar listesine eklenecektir.",
            font=("Segoe UI", 9), fg='#cbd5e1', bg='#1a1a20',
            wraplength=430, justify='left'
        ).pack(anchor='w', pady=(0, 14))

        # Dizin Göstergesi
        dir_box = tk.Frame(body, bg='#25252e', padx=12, pady=8, highlightthickness=1, highlightbackground='#33333f')
        dir_box.pack(fill='x', pady=(0, 14))

        tk.Label(dir_box, text="Hedef Kurulum Klasörü:", font=("Segoe UI", 8, "bold"), fg='#94a3b8', bg='#25252e').pack(anchor='w')
        tk.Label(dir_box, text=self.install_dir, font=("Segoe UI", 8), fg='#ffffff', bg='#25252e').pack(anchor='w')

        # Seçenekler
        self.var_desktop = tk.BooleanVar(value=True)
        tk.Checkbutton(
            body, text="Masaüstüne Lumina Kısayolu Ekle", variable=self.var_desktop,
            font=("Segoe UI", 9), fg='#f4f4f5', bg='#1a1a20',
            activebackground='#1a1a20', activeforeground='#ffffff', selectcolor='#2b2b38', cursor="hand2"
        ).pack(anchor='w', pady=2)

        self.var_startmenu = tk.BooleanVar(value=True)
        tk.Checkbutton(
            body, text="Başlat Menüsü Programlarına Ekle", variable=self.var_startmenu,
            font=("Segoe UI", 9), fg='#f4f4f5', bg='#1a1a20',
            activebackground='#1a1a20', activeforeground='#ffffff', selectcolor='#2b2b38', cursor="hand2"
        ).pack(anchor='w', pady=2)

        self.var_launch = tk.BooleanVar(value=True)
        tk.Checkbutton(
            body, text="Kurulum tamamlandıktan sonra Lumina'yı başlat", variable=self.var_launch,
            font=("Segoe UI", 9), fg='#00e5ff', bg='#1a1a20',
            activebackground='#1a1a20', activeforeground='#00e5ff', selectcolor='#2b2b38', cursor="hand2"
        ).pack(anchor='w', pady=(2, 10))

        self.status_lbl = tk.Label(body, text="", font=("Segoe UI", 8), fg='#94a3b8', bg='#1a1a20')
        self.status_lbl.pack(anchor='w')

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Cyan.Horizontal.TProgressbar", troughcolor='#25252e', background='#00e5ff', bordercolor='#25252e', lightcolor='#00e5ff', darkcolor='#00e5ff')
        self.progress = ttk.Progressbar(body, orient='horizontal', mode='determinate', style="Cyan.Horizontal.TProgressbar")

        # 3. Alt Butonlar
        footer = tk.Frame(self.root, bg='#22222b', padx=20, pady=12)
        footer.pack(fill='x', side='bottom')

        self.btn_cancel = tk.Button(
            footer, text="İptal", font=("Segoe UI", 9), fg='#d4d4d8', bg='#2e2e38',
            activebackground='#3f3f4e', bd=0, padx=16, pady=6, cursor="hand2", command=self.root.destroy
        )
        self.btn_cancel.pack(side='right', padx=(6, 0))

        self.btn_install = tk.Button(
            footer, text="Şimdi Kur", font=("Segoe UI", 9, "bold"), fg='#0f172a', bg='#00e5ff',
            activebackground='#38bdf8', bd=0, padx=20, pady=6, cursor="hand2", command=self.start_installation
        )
        self.btn_install.pack(side='right')

    def start_installation(self):
        self.btn_install.config(state='disabled')
        self.btn_cancel.config(state='disabled')
        self.progress.pack(fill='x', pady=6)
        self.status_lbl.config(text="Çalışan eski Lumina örnekleri durduruluyor...")
        self.progress['value'] = 15
        self.root.update()

        try:
            stop_running_lumina()

            self.status_lbl.config(text="Kurulum klasörü hazırlanıyor...")
            os.makedirs(self.install_dir, exist_ok=True)
            self.progress['value'] = 35
            self.root.update()

            # Lumina.exe kopyala
            self.status_lbl.config(text="Uygulama dosyaları kopyalanıyor...")
            src_exe = get_resource_path("Lumina.exe")
            target_exe = os.path.join(self.install_dir, "Lumina.exe")

            if os.path.exists(src_exe):
                shutil.copy2(src_exe, target_exe)
            else:
                dev_exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist", "Lumina.exe")
                if os.path.exists(dev_exe):
                    shutil.copy2(dev_exe, target_exe)
                else:
                    raise FileNotFoundError("Lumina.exe paket içinde bulunamadı!")

            for ic in ("app_icon.ico", "logo.png"):
                src_ic = get_resource_path(ic)
                if os.path.exists(src_ic):
                    shutil.copy2(src_ic, os.path.join(self.install_dir, ic))

            target_ico = os.path.join(self.install_dir, "app_icon.ico")
            self.progress['value'] = 65
            self.root.update()

            # Kaldırıcı (Uninstall.exe) oluştur ve Windows Program Ekle/Kaldır'a kaydet
            self.status_lbl.config(text="Windows Yüklü Uygulamalar kaydı oluşturuluyor...")
            uninstall_exe = os.path.join(self.install_dir, "Uninstall.exe")
            if getattr(sys, 'frozen', False) and os.path.abspath(sys.executable).lower() != os.path.abspath(uninstall_exe).lower():
                shutil.copy2(sys.executable, uninstall_exe)
                register_uninstall_entry(self.install_dir, uninstall_exe, target_ico)

            self.progress['value'] = 80
            self.root.update()

            # Kısayollar
            self.status_lbl.config(text="Kısayollar oluşturuluyor...")
            if self.var_desktop.get():
                shortcut_desk = os.path.join(get_desktop_dir(), "Lumina.lnk")
                create_shortcut(target_exe, shortcut_desk, target_ico)

            if self.var_startmenu.get():
                create_shortcut(target_exe, get_startmenu_shortcut_path(), target_ico)

            self.progress['value'] = 100
            self.status_lbl.config(text="Kurulum başarıyla tamamlandı! ✓", fg='#10b981')
            self.root.update()

            messagebox.showinfo(
                "Kurulum Tamamlandı",
                f"{APP_NAME} v{APP_VERSION} başarıyla kuruldu!\n\n"
                "• Masaüstü ve Başlat Menüsünden erişebilirsiniz.\n"
                "• Dilediğinizde Windows Ayarlar > Yüklü Uygulamalar'dan tek tıkla kaldırabilirsiniz."
            )

            if self.var_launch.get():
                subprocess.Popen([target_exe], cwd=self.install_dir)

            self.root.destroy()

        except Exception as e:
            self.status_lbl.config(text="Kurulum başarısız oldu.", fg='#f87171')
            messagebox.showerror("Kurulum Hatası", f"Kurulum sırasında bir hata oluştu:\n{e}")
            self.btn_install.config(state='normal')
            self.btn_cancel.config(state='normal')


def main():
    if "--uninstall" in sys.argv:
        run_uninstall(silent=("--silent" in sys.argv))
        return

    root = tk.Tk()
    app = LuminaInstaller(root)
    root.mainloop()


if __name__ == '__main__':
    main()
