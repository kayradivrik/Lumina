# Lumina ✦ Windows 11 Fluent Display & Audio Control Center

![Lumina Logo](logo.png)

**Lumina**, Windows 11 için geliştirilmiş; harici monitör butonlarına, DDC/CI protokolüne veya ekran katmanı (overlay) hilelerine ihtiyaç duymadan doğrudan Windows Win32 API'si üzerinden çalışan **ultra hafif, donanımsal ve modern bir çoklu monitör parlaklık, gece ışığı ve ses kontrol merkezidir.**

---

## 🚀 Öne Çıkan Özellikler (v5.0 Production)

### 1. 🖥️ Monitör Bazlı Bağımsız Parlaklık & Gece Işığı (Multi-Monitor)
- **Tek Monitör:** Sade, kompakt tek parlaklık barı (`☀️`).
- **2+ Monitör (Otomatik Hot-Plug Algılama):** İkinci veya üçüncü bir monitör bağlandığında arayüz otomatik genişleyerek her monitör için **bağımsız parlaklık çubuğu (`☀️1`, `☀️2`, ...)** sunar. Her ekranı diğerini etkilemeden ayrı ayrı kısabilir veya açabilirsiniz.
- Win32 `EnumDisplayMonitors` + `gdi32.dll` (`SetDeviceGammaRamp`) ile sıfır ekran katmanı ve sıfır FPS düşüşü.
- **`Varsayılan`** butonuyla tüm monitörleri anında **1:1 lineer fabrika kalibrasyonuna (`i * 257`)** döndürür.

### 2. 🔊 Windows 11 Birebir Ses Barı & Akıllı Film/Boost Modu
- Orijinal Windows 11 Hızlı Ayarlar ses çubuğu tasarımı (Canlı Cyan dolgu, gri ray, halo tutamaç).
- **Dinamik Ses Cihazı Algılama:** Bluetooth veya USB kulaklık takıldığında otomatik olarak yeni ses çıkışına geçer ve canlı senkronize kalır.
- **⚡ Akıllı Film & Boost Modu:** Hem ana sesi hem de Windows Ses Karıştırıcısında (Volume Mixer) kısık/sessiz kalmış uygulama oturumlarını (Chrome, Firefox, VLC vb.) %100'e çıkarır. Kapatıldığında **tam olarak önceki monitör parlaklıkları ve ses ayarlarınıza** geri döner.
- **Tek Tıkla Sessiz:** Hoparlör simgesine tıklayarak veya kısayolla anında sessize alma (`Mute / Unmute`).

### 3. 🌗 Gerçek Dev-C++ Koyu Tema Yöneticisi (VS Code / Obsidian)
- Tüm ekranı bozan sahte renk ters çevirme yok!
- Dev-C++'ın kendi yapılandırma dosyasını (`%APPDATA%\Dev-Cpp\devcpp.ini`) otomatik yedeğini (`devcpp.lumina.bak`) alarak **gerçek VS Code / Obsidian koyu temasına** çevirir ve tek tıkla orijinal temayı geri yükler.
- Dev-C++ açıkken ayarların ezilmesini önlemek için süreç kontrolü yapar ve açık eski Win32 pencerelerinin başlık çubuğunu Windows 11 karanlık temasına dönüştürür.

### 4. ⌨️ Sıfır-CPU Global Klavye Kısayolları (`RegisterHotKey`) & Fluent OSD
- Arka plan döngüsü (polling) yerine olay tabanlı Win32 `RegisterHotKey` mimarisi (**%0 CPU**).
- **`Ctrl + Alt + Yukarı / Aşağı Ok`** ➔ Ekran parlaklığını %5 artırır / kısar.
- **`Ctrl + Alt + Sağ / Sol Ok`** ➔ Sistem sesini %5 artırır / kısar.
- **`Ctrl + Alt + B`** ➔ Film & Boost modunu açar / kapatır.
- **`Ctrl + Alt + M`** ➔ Sesi kapatır / açar (`Mute`).
- **`Ctrl + Alt + N`** ➔ Gece Işığını açar / kapatır.
- Kısayol değiştirici tuşu Ayarlar sekmesinden `Ctrl+Alt`, `Ctrl+Shift` veya `Alt+Shift` olarak anında değiştirilebilir.

### 5. 🛡️ Production Altyapısı & Otomatik CI/CD
- **Tek Örnek (Single Instance) Koruması:** Win32 `Mutex` + `Event` ile ikinci kez açıldığında kopya oluşturmaz, mevcut Lumina panelini anında öne getirir.
- **Uyku / Kilit Ekranı / Oyun Sonrası Gamma Koruyucu:** GPU sürücüsü ekran parlaklığını sıfırladığında 4 saniye içinde her monitörün kendi parlaklığını otomatik geri yükler.
- **Per-Monitor High-DPI Desteği:** %100, %125, %150 ve %200 Windows 11 ölçeklemelerinde keskin yazı ve tam hizalama.
- **Akıllı Başlangıç & Zamanlayıcı:** Elle açıldığında panel direkt açılır; Windows başlangıcında `--minimized` ile sessizce tepside başlar. Pil koruma modu ve manuel ayarları ezmeyen akıllı gece zamanlayıcısı (20:00–08:00).
- **Profesyonel Kurulum & Kaldırıcı:** Eski çalışan sürümü otomatik kapatıp günceller, **Windows Ayarlar → Yüklü Uygulamalar** listesine kaydolur ve tek tıkla temiz kaldırma (`Uninstall.exe`) sunar.
- **GitHub Actions Otomatik Build:** Her yeni sürüm etiketinde (`v*`) bulut üzerinde temiz derleme, `SHA256SUMS.txt` doğrulama kodu üretimi ve otomatik GitHub Release yayını.

---

## 📥 Kurulum ve İndirme

| Sürüm | Açıklama | Dosya |
| :--- | :--- | :--- |
| **Kurulum Sihirbazı (Önerilen)** | Masaüstü, Başlat Menüsü ve Windows Yüklü Uygulamalar entegrasyonlu kurulum & kaldırıcı paketi. | [`Lumina_Setup.exe`](https://github.com/kayradivrik/Lumina/releases/latest/download/Lumina_Setup.exe) |
| **Taşınabilir Sürüm (Portable)** | Kurulum gerektirmeden doğrudan çalışan tek dosya `.exe`. | [`Lumina.exe`](https://github.com/kayradivrik/Lumina/releases/latest/download/Lumina.exe) |

> [!NOTE]
> **Windows SmartScreen Uyarısı Hakkında:** Lumina tamamen ücretsiz ve açık kaynaklı bir proje olduğu için ücretli EV kod imzalama sertifikasıyla imzalanmamıştır. İndirilen `.exe` dosyasını ilk kez açarken Windows Defender SmartScreen *"Windows bilgisayarınızı korudu"* uyarısı gösterirse **Ek bilgi → Yine de çalıştır** seçeneğiyle devam edebilirsiniz. Dilerseniz kaynak kodu inceleyip aşağıda anlatıldığı gibi kendi bilgisayarınızda 3 komutla derleyebilir veya GitHub Releases'taki `SHA256SUMS.txt` ile dosya bütünlüğünü doğrulayabilirsiniz.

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
