<div align="center">

<img src="logo.png" alt="Lumina Logo" width="84" />

# Lumina

**Windows 11 Fluent Multi-Monitor Brightness, Night Light & Audio Control Center**

[![Release](https://img.shields.io/github/v/release/kayradivrik/Lumina?style=flat-square&color=00e5ff&label=Release)](https://github.com/kayradivrik/Lumina/releases/latest)
[![Build & Release](https://img.shields.io/github/actions/workflow/status/kayradivrik/Lumina/release.yml?style=flat-square&label=Build)](https://github.com/kayradivrik/Lumina/actions)
[![Platform](https://img.shields.io/badge/Platform-Windows%2011-0078d4?style=flat-square&logo=windows11&logoColor=white)](https://github.com/kayradivrik/Lumina/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.13-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/github/license/kayradivrik/Lumina?style=flat-square&color=10b981)](LICENSE)
[![Downloads](https://img.shields.io/github/downloads/kayradivrik/Lumina/total?style=flat-square&color=6366f1)](https://github.com/kayradivrik/Lumina/releases)

<br />

<img src="assets/preview.png" alt="Lumina Windows 11 Fluent UI Preview" width="760" />

<br />

[**📥 İndir (Lumina Setup)**](https://github.com/kayradivrik/Lumina/releases/latest/download/Lumina_Setup.exe) · [**⚡ Portable EXE**](https://github.com/kayradivrik/Lumina/releases/latest/download/Lumina.exe) · [**📋 Sürüm Notları**](https://github.com/kayradivrik/Lumina/releases)

</div>

---

**Lumina**, harici monitör butonlarına, DDC/CI protokolüne veya performans düşüren ekran katmanı (overlay) hilelerine ihtiyaç duymadan doğrudan Windows Win32 API'leri (`gdi32.dll`, `dwmapi.dll`, `Core Audio`) üzerinden çalışan **ultra hafif, sıfır gecikmeli ve modern bir Windows 11 ekran & ses kontrol merkezidir.**

---

## ✨ Öne Çıkan Özellikler

| Özellik | Açıklama |
| :--- | :--- |
| 🖥️ **Monitör Bazlı Bağımsız Parlaklık** | Tek monitörde kompakt bar; 2+ monitör bağlandığında otomatik genişleyip her ekran için ayrı parlaklık çubuğu (`☀️1`, `☀️2`, ...) sunar. |
| 🌙 **Donanımsal Gece Işığı** | GPU gamma eğrisinde mavi ışığı %0–%50 arası filtreler. Sıfır ekran katmanı, sıfır FPS kaybı. |
| 🔊 **Windows 11 Ses Barı & Dinamik Cihaz** | Orijinal Windows 11 ses çubuğu tasarımı. Bluetooth / USB kulaklık takıldığında otomatik yeni çıkışa geçer. |
| ⚡ **Akıllı Film & Boost Modu** | Hem ana sesi hem de Windows Ses Karıştırıcısında kısık kalmış tüm uygulama oturumlarını %100'e çıkarır; kapatınca önceki ayarlarınıza geri döner. |
| 🌗 **Gerçek Dev-C++ Koyu Tema** | Sahte ekran ters çevirme yok! `devcpp.ini` dosyasının otomatik yedeğini alarak gerçek **VS Code / Obsidian** koyu teması uygular ve tek tıkla geri yükler. |
| 🛡️ **Uyku / Oyun Gamma Koruyucu** | Uyku, `Win+L` kilit ekranı, UAC veya tam ekran oyun sonrası GPU sürücüsü ekranı sıfırlarsa 4 saniye içinde seçili parlaklığı otomatik geri yükler. |
| ⌨️ **Sıfır-CPU Global Kısayollar** | Polling yerine olay tabanlı Win32 `RegisterHotKey` + şık Windows 11 Fluent OSD göstergesi (**%0 CPU**, **~2–4 MB RAM**). |
| 🔍 **Per-Monitor High-DPI & Çoklu Dil** | %100–%200 Windows ölçeklemelerinde keskin arayüz; anlık **Türkçe / İngilizce** geçiş ve tek tıkla **Windows Yüklü Uygulamalar** kurulum/kaldırma desteği. |

---

## ⌨️ Global Klavye Kısayolları

> Değiştirici tuş kombinasyonu Ayarlar sekmesinden **`Ctrl + Alt`**, **`Ctrl + Shift`** veya **`Alt + Shift`** olarak değiştirilebilir.

| Kısayol | İşlev |
| :--- | :--- |
| **`Ctrl + Alt + ↑ / ↓`** | Ekran parlaklığını %5 artırır / kısar |
| **`Ctrl + Alt + → / ←`** | Sistem sesini %5 artırır / kısar |
| **`Ctrl + Alt + B`** | Film & Ses Boost modunu açar / kapatır |
| **`Ctrl + Alt + M`** | Sesi kapatır / açar (`Mute`) |
| **`Ctrl + Alt + N`** | Gece Işığını (Mavi Işık Filtresi) açar / kapatır |

---

## 📥 Kurulum ve İndirme

| Sürüm | Açıklama | İndir |
| :--- | :--- | :--- |
| **Kurulum Sihirbazı (Önerilen)** | Masaüstü, Başlat Menüsü ve *Windows Ayarlar → Yüklü Uygulamalar* entegrasyonlu kurulum & kaldırıcı paketi. | [**`Lumina_Setup.exe`**](https://github.com/kayradivrik/Lumina/releases/latest/download/Lumina_Setup.exe) |
| **Taşınabilir Sürüm (Portable)** | Kurulum gerektirmeden doğrudan çalışan tek dosya `.exe`. | [**`Lumina.exe`**](https://github.com/kayradivrik/Lumina/releases/latest/download/Lumina.exe) |
| **SHA-256 Doğrulama** | Resmi GitHub Actions derleme bütünlük özetleri. | [**`SHA256SUMS.txt`**](https://github.com/kayradivrik/Lumina/releases/latest/download/SHA256SUMS.txt) |

> [!NOTE]
> **Windows SmartScreen Uyarısı Hakkında:** Lumina tamamen ücretsiz ve açık kaynaklı bir proje olduğu için ücretli EV kod imzalama sertifikasıyla imzalanmamıştır. İndirilen `.exe` dosyasını ilk kez açarken Windows Defender SmartScreen *"Windows bilgisayarınızı korudu"* uyarısı gösterirse **Ek bilgi → Yine de çalıştır** seçeneğiyle devam edebilirsiniz. Dilerseniz kaynak kodu inceleyip aşağıda anlatıldığı gibi kendi bilgisayarınızda 3 komutla derleyebilir veya `SHA256SUMS.txt` ile dosya bütünlüğünü doğrulayabilirsiniz.

---

## 🛠️ Kaynak Koddan Çalıştırma ve Derleme

```powershell
# 1. Gereksinimleri Yükleyin
pip install -r requirements.txt

# 2. Kaynak Koddan Çalıştırın
python lumina.py

# 3. Bağımsız Portable EXE Derleyin
python -m PyInstaller --noconsole --onefile --clean --icon=app_icon.ico --version-file=version_info.txt --exclude-module numpy --exclude-module scipy --exclude-module matplotlib --exclude-module pandas --exclude-module unittest --exclude-module pydoc --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina lumina.py

# 4. Kurulum + Kaldırıcı Paketini (Setup EXE) Derleyin
python -m PyInstaller --noconsole --onefile --clean --icon=app_icon.ico --version-file=version_info_setup.txt --exclude-module numpy --exclude-module scipy --exclude-module matplotlib --exclude-module pandas --exclude-module unittest --exclude-module pydoc --add-data "dist/Lumina.exe;." --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina_Setup installer.py
```

---

## 📄 Lisans

Bu proje **MIT Lisansı** altında lisanslanmıştır. Detaylar için [`LICENSE`](LICENSE) dosyasına göz atabilirsiniz.
