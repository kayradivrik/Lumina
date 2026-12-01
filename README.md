# Lumina ✦ Windows 11 Fluent Display & Audio Control Center

![Lumina Logo](logo.png)

**Lumina**, Windows 11 için geliştirilmiş; harici monitör butonlarına, DDC/CI protokolüne veya ekran katmanı (overlay) hilelerine ihtiyaç duymadan doğrudan Windows Win32 API'si üzerinden çalışan **ultra hafif, donanımsal ve modern bir çoklu monitör parlaklık, gece ışığı ve ses kontrol merkezidir.**

---

## 🚀 Öne Çıkan Özellikler (v4.1 Production)

### 1. 🖥️ Çoklu Monitör Donanımsal Parlaklık & Gece Işığı (Zero-Lag)
- Win32 `EnumDisplayMonitors` + `gdi32.dll` (`SetDeviceGammaRamp`) ile bağlı **tüm monitörlerde** eşzamanlı donanımsal parlaklık (%20–%100) ve sıcak amber gece ışığı (%0–%50).
- Sıfır ekran katmanı, sıfır FPS düşüşü.
- **`Varsayılan`** butonuyla tüm monitörleri anında **1:1 lineer fabrika kalibrasyonuna (`i * 257`)** döndürür.

### 2. 🔊 Windows 11 Birebir Ses Barı & Akıllı Film/Boost Modu
- Orijinal Windows 11 Hızlı Ayarlar ses çubuğu tasarımı (Canlı Cyan dolgu, gri ray, halo tutamaç).
- **Canlı Senkronizasyon:** Klavye ses tuşlarından veya görev çubuğundan yapılan değişiklikleri anında yansıtır.
- **⚡ Akıllı Film & Boost Modu:** Hem ana sesi hem de Windows Ses Karıştırıcısında (Volume Mixer) kısık veya sessiz kalmış tüm uygulama oturumlarını (Chrome, Firefox, VLC vb.) %100'e çıkarır. Kapatıldığında **tam olarak önceki ses ve parlaklık ayarlarınıza** geri döner.
- **Tek Tıkla Sessiz:** Hoparlör simgesine tıklayarak veya kısayolla anında sessize alma (`Mute / Unmute`).

### 3. 🌗 Gerçek Dev-C++ Koyu Tema Yöneticisi (VS Code / Obsidian)
- Tüm ekranı bozan sahte renk ters çevirme yok!
- Dev-C++'ın kendi yapılandırma dosyasını (`%APPDATA%\Dev-Cpp\devcpp.ini`) otomatik yedeğini (`devcpp.lumina.bak`) alarak **gerçek VS Code / Obsidian koyu temasına** çevirir ve istediğinizde orijinal temayı birebir geri yükler.
- Dev-C++ açıkken ayarların ezilmesini önlemek için süreç kontrolü yapar ve açık eski Win32 pencerelerinin başlık çubuğunu Windows 11 karanlık temasına dönüştürür.

### 4. ⌨️ Sıfır-CPU Global Klavye Kısayolları (`RegisterHotKey`) & Fluent OSD
- Arka plan döngüsü (polling) yerine doğrudan olay tabanlı Win32 `RegisterHotKey` mimarisi (**%0 CPU**).
- **`Ctrl + Alt + Yukarı / Aşağı Ok`** ➔ Ekran parlaklığını %5 artırır / kısar.
- **`Ctrl + Alt + Sağ / Sol Ok`** ➔ Sistem sesini %5 artırır / kısar.
- **`Ctrl + Alt + B`** ➔ Film & Boost modunu açar / kapatır.
- **`Ctrl + Alt + M`** ➔ Sesi kapatır / açar (`Mute`).
- **`Ctrl + Alt + N`** ➔ Gece Işığını açar / kapatır.
- Kısayol değiştirici tuşu Ayarlar sekmesinden `Ctrl+Alt`, `Ctrl+Shift` veya `Alt+Shift` olarak anında değiştirilebilir.

### 5. 🛡️ Production Altyapısı
- **Tek Örnek (Single Instance) Koruması:** Win32 `Mutex` + `Event` ile ikinci kez açıldığında kopya oluşturmaz, mevcut Lumina panelini anında öne getirir.
- **Dinamik Ses Cihazı Algılama:** Bluetooth veya USB kulaklık takıldığında varsayılan ses çıkışına otomatik geçiş yapar.
- **Uyku / Kilit Ekranı / Oyun Sonrası Gamma Koruması:** GPU sürücüsü ekran parlaklığını sıfırladığında 4 saniye içinde seçili parlaklık ve gece ışığını otomatik geri yükler.
- **Per-Monitor High-DPI Desteği:** %100, %125, %150 ve %200 Windows 11 ölçeklemelerinde net yazı ve kusursuz hizalama.
- **Akıllı Başlangıç:** Elle açıldığında panel direkt açılır; Windows başlangıcında `--minimized` ile sessizce sistem tepsisinde başlar.
- **Akıllı Pil Tasarrufu & Gece Zamanlayıcısı:** Laptop pil moduna geçince otomatik %50 parlaklık ve 20:00–08:00 otomatik gece modu (manuel değişiklikleri ezmez).
- **Debounced Konfigürasyon & Bellek Kırpma (`EmptyWorkingSet`):** Slider sürüklerken gereksiz disk yazımı yapmaz; arka planda ~2–4 MB RAM tüketir.
- **Profesyonel Kurulum & Kaldırıcı:** Eski çalışan sürümü otomatik kapatıp günceller, **Windows Ayarlar → Yüklü Uygulamalar** listesine kaydolur ve tek tıkla temiz kaldırma (`Uninstall.exe`) sunar.
- **Çoklu Dil (TR / EN):** Arayüz ve sistem tepsisi menüsü anında Türkçe veya İngilizce'ye geçer.

---

## 📥 Kurulum ve İndirme

| Sürüm | Açıklama | Dosya |
| :--- | :--- | :--- |
| **Kurulum Sihirbazı (Önerilen)** | Masaüstü, Başlat Menüsü ve Windows Yüklü Uygulamalar entegrasyonlu kurulum & kaldırıcı paketi. | [`dist/Lumina_Setup.exe`](dist/Lumina_Setup.exe) |
| **Taşınabilir Sürüm (Portable)** | Kurulum gerektirmeden doğrudan çalışan tek dosya `.exe`. | [`dist/Lumina.exe`](dist/Lumina.exe) |

---

## 🛠️ Kaynak Koddan Çalıştırma ve Derleme

```bash
# 1. Gereksinimleri Yükleyin
pip install -r requirements.txt

# 2. Kaynak Koddan Çalıştırın
python lumina.py

# 3. Bağımsız Portable EXE Derleyin (Hafif + Sürüm Bilgili)
python -m PyInstaller --noconsole --onefile --clean --icon=app_icon.ico --version-file=version_info.txt --exclude-module numpy --exclude-module scipy --exclude-module matplotlib --exclude-module pandas --exclude-module unittest --exclude-module pydoc --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina lumina.py

# 4. Kurulum + Kaldırıcı Paketini (Setup EXE) Derleyin
python -m PyInstaller --noconsole --onefile --clean --icon=app_icon.ico --version-file=version_info_setup.txt --exclude-module numpy --exclude-module scipy --exclude-module matplotlib --exclude-module pandas --exclude-module unittest --exclude-module pydoc --add-data "dist/Lumina.exe;." --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina_Setup installer.py
```

---

## 📄 Lisans

Bu proje **MIT Lisansı** altında lisanslanmıştır. Detaylar için [`LICENSE`](LICENSE) dosyasına göz atabilirsiniz.
