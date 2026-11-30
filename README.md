# Lumina ✦ Windows 11 Fluent Display, Audio & Legacy Dark Mode Center

![Lumina Logo](logo.png)

**Lumina**, Windows 11 için geliştirilmiş; harici monitör butonlarına, DDC/CI protokolüne veya ekran katmanı hilelerine ihtiyaç duymadan doğrudan Windows Win32 API'si üzerinden çalışan **ultra hafif, donanımsal ve modern bir ekran parlaklığı, sistem sesi, ses takviyesi (booster) ve eski uygulamalar için akıllı koyu mod merkezidir.**

---

## 🚀 Öne Çıkan Özellikler (v3.3.0 Release)

### 1. 🌗 Dev-C++ & Eski Uygulamalar İçin Donanımsal Akıllı Koyu Mod
- **Kör Edici Beyaz Ekranlara Son:** Dev-C++, eski Notepad, Delphi/WinForms araçları ve PDF okuyucular gibi koyu modu olmayan eski yazılımlar için GPU hızlandırmalı donanımsal renk dönüşüm matrisi (`magnification.dll`).
- Beyaz editör tuvalini göz yormayan modern **koyu antrasit** renge, siyah kodları ise net okunur **açık renge** dönüştürür.
- **DWM Koyu Başlık Çubuğu:** Dev-C++ dahil tüm açık pencerelerin başlık çubuğunu Windows 11 karanlık temasına çevirir (`DWMWA_USE_IMMERSIVE_DARK_MODE`).
- **Tek Tuşla Geçiş:** İster arayüzdeki **`Dev-C++ Koyu Mod 🌗`** butonundan, ister **`Ctrl + Alt + D`** kısayoluyla anında açıp kapatabilirsiniz.

### 2. ☀️ Donanımsal Ekran Parlaklığı (Zero-Lag)
- Win32 `gdi32.dll` (`SetDeviceGammaRamp`) ile donanımsal gamma eğrisini ayarlar.
- Ekran kartı gecikmesi, FPS düşüşü veya oyun içi karartma katmanı olmadan %20 - %100 arası saf donanımsal parlaklık.

### 3. 🔊 Windows 11 Birebir Ses Barı & Ses Booster (Film & Boost)
- **Windows 11 Hızlı Ayarlar Tasarımı:** Orijinal Windows 11 ses çubuğunun birebir aynısı (Canlı Cyan dolgu, gri açık ray, halo tutamaç).
- **Core Audio API Entegrasyonu:** %0 ile %100 arasında pürüzsüz sistem ana ses seviyesi kontrolü.
- **⚡ Film & Boost Modu:** Düşük sesli eski filmler, YouTube videoları veya konferanslar için tek tıkla veya kısayolla hem sesi hem de parlaklığı %100'e kilitler.
- **Tek Tıkla Sessiz:** Hoparlör simgesine tıklayarak anında sessiz moda geçiş (`Mute/Unmute`).

### 4. ⟲ Tek Tıkla Fabrika Ayarlarına Döndürme
- **`Varsayılan`** butonuna basıldığında donanım gamma tablosu doğrudan **1:1 lineer fabrika kalibrasyonuna (`i * 257`)** kilitlenir; parlaklık %100, gece ışığı %0 yapılır ve koyu mod sıfırlanır.

### 5. ⌨️ Global Klavye Kısayolları & Windows 11 Fluent OSD
- **`Ctrl + Alt + Yukarı Ok`** ➔ Parlaklığı artırır.
- **`Ctrl + Alt + Aşağı Ok`** ➔ Parlaklığı kısar.
- **`Ctrl + Alt + Sağ Ok`** ➔ Sesi artırır.
- **`Ctrl + Alt + Sol Ok`** ➔ Sesi kısar.
- **`Ctrl + Alt + D`** ➔ **Dev-C++ Akıllı Koyu Modunu** açar/kapatır.
- **`Ctrl + Alt + B`** ➔ **Film & Ses Boost Modunu** açar/kapatır.
- **`Ctrl + Alt + M`** ➔ Sesi anında kapatır / açar (`Mute`).
- **`Ctrl + Alt + N`** ➔ Gece Işığını açar / kapatır.

---

## 📥 Kurulum ve İndirme

| Sürüm | Açıklama | Dosya |
| :--- | :--- | :--- |
| **Kurulum Sihirbazı (Önerilen)** | Masaüstü ve Başlat Menüsüne kısayol ekleyen tek tık kurulum paketi. | [`dist/Lumina_Setup.exe`](dist/Lumina_Setup.exe) |
| **Taşınabilir Sürüm (Portable)** | Kurulum gerektirmeden doğrudan çalışan `.exe`. | [`dist/Lumina.exe`](dist/Lumina.exe) |

---

## 🛠️ Kaynak Koddan Çalıştırma ve Derleme

```bash
# 1. Gereksinimleri Yükleyin
pip install -r requirements.txt

# 2. Kaynak Koddan Çalıştırın
python lumina.py

# 3. Bağımsız Portable EXE Derleyin
python -m PyInstaller --noconsole --onefile --icon=app_icon.ico --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina lumina.py

# 4. Kurulum Paketini (Setup EXE) Derleyin
python -m PyInstaller --noconsole --onefile --icon=app_icon.ico --add-data "dist/Lumina.exe;." --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina_Setup installer.py
```

---

## 📄 Lisans

Bu proje **MIT Lisansı** altında lisanslanmıştır. Detaylar için [`LICENSE`](LICENSE) dosyasına göz atabilirsiniz.
