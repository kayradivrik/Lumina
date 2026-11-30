# Lumina ✦ Windows 11 Fluent Display & Audio Control Center

![Lumina Logo](logo.png)

**Lumina**, Windows 11 için geliştirilmiş; harici monitör butonlarına, DDC/CI protokolüne veya ekran katmanı (overlay) hilelerine ihtiyaç duymadan doğrudan Windows Win32 API'si üzerinden çalışan **ultra hafif, donanımsal ve modern bir ekran parlaklığı, gece ışığı & sistem ses/booster kontrol merkezidir.**

---

## 🚀 Öne Çıkan Özellikler (v3.2 Production Edition)

### 1. ☀️ Donanımsal Ekran Parlaklığı (Zero-Lag)
- Win32 `gdi32.dll` (`SetDeviceGammaRamp`) ile donanımsal gamma eğrisini ayarlar.
- Ekran kartı gecikmesi, FPS düşüşü veya oyun içi karartma katmanı olmadan %20 - %100 arası saf donanımsal parlaklık.

### 2. 🔊 Sistem Ses Kontrolü & Ses Booster (Film & Boost Modu)
- Windows Core Audio API (`pycaw` / `IAudioEndpointVolume`) ile %0 - %100 sistem ana ses seviyesi kontrolü.
- **Tek Tıkla Sessize Alma (Mute/Unmute):** Hoparlör simgesine tıklayarak veya kısayolla anında sessiz mod.
- **⚡ Film & Boost Modu:** Ses düzeyi çok düşük eski filmler, YouTube videoları veya konferanslar için tek tıkla veya kısayolla hem sesi %100'e çeken hem de netliği maksimize eden takviye modu.

### 3. ⌨️ Global Klavye Kısayolları & Windows 11 Fluent OSD
Pencereyi açmadan, herhangi bir oyunda, filmde veya masaüstündeyken:
- **`Ctrl + Alt + Yukarı Ok`** ➔ Ekran parlaklığını %5 artırır.
- **`Ctrl + Alt + Aşağı Ok`** ➔ Ekran parlaklığını %5 kısar.
- **`Ctrl + Alt + Sağ Ok`** ➔ Sistem sesini %5 artırır.
- **`Ctrl + Alt + Sol Ok`** ➔ Sistem sesini %5 kısar.
- **`Ctrl + Alt + B`** ➔ Ses Booster / Film modunu açar veya kapatır.
- **`Ctrl + Alt + M`** ➔ Sesi anında kapatır / açar (Mute).
- **`Ctrl + Alt + N`** ➔ Gece Işığını (Mavi Işık Filtresi) açar / kapatır.
- **Windows 11 Fluent OSD:** Her kısayol basıldığında ekranın alt ortasında yarı saydam modern bir gösterge belirip 1.5 saniye sonra pürüzsüzce kaybolur.

### 4. 🌙 Gece Işığı (Mavi Işık Filtresi)
- Donanım gamma tablosunda mavi kanalını akıllıca filtreleyerek gözü yormayan sıcak amber renk tonu sunar.

### 5. ⏰ Akıllı Gece/Gündüz Zamanlayıcısı (Smart Schedule)
- **20:00 - 08:00 Arası:** Otomatik olarak gece moduna geçer (%40 Parlaklık, %25 Gece Işığı).
- **08:00 Sonrası:** Otomatik olarak %100 doğal gün ışığına döner.

### 6. 🔋 Akıllı Pil Tasarrufu (Dizüstü Bilgisayarlar)
- Win32 Güç API'si ile şarj aletinin çıkarıldığını algılar; batarya moduna geçildiğinde parlaklığı otomatik %50'ye çekerek pil ömrünü uzatır.

### 7. 🌍 Çoklu Dil & Kişiselleştirilebilir Kısayollar
- Türkçe / İngilizce anında dil geçişi.
- `Ctrl+Alt`, `Ctrl+Shift` veya `Alt+Shift` değiştirici tuş kombinasyonları seçimi.

### 8. ⚡ C++ Seviyesinde Bellek Tüketimi (`EmptyWorkingSet`)
- Windows `kernel32.dll` + `psapi.dll` ile çalışma kümesi kırpılır. Sistem tepsisinde arka plandayken yalnızca **~2 - 4 MB RAM** ve **%0 CPU** tüketir.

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
