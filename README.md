# Lumina ✦ Windows 11 Fluent Screen Dimmer & Night Light

![Lumina Logo](logo.png)

**Lumina**, Windows 11 için geliştirilmiş; harici monitör butonlarına, DDC/CI protokolüne veya ekran katmanı (overlay) hilelerine ihtiyaç duymadan doğrudan Windows `gdi32.dll` Win32 API'si üzerinden çalışan **ultra hafif, donanımsal ve modern bir ekran parlaklığı & gece ışığı yöneticisidir.**

---

## 🚀 Öne Çıkan Özellikler (v3.0 Ultimate)

### 1. ⌨️ Global Klavye Kısayolları & Windows 11 OSD
Pencereyi hiç açmadan, oyun oynarken veya masaüstündeyken:
- **`Ctrl + Alt + Yukarı Ok`** ➔ Parlaklığı %5 artırır.
- **`Ctrl + Alt + Aşağı Ok`** ➔ Parlaklığı %5 kısar.
- **`Ctrl + Alt + N`** ➔ Gece Işığını (Mavi Işık Filtresi) anında açar/kapatır.
- **Modern Ekran Göstergesi (OSD):** Kısayol kullanıldığında ekranın alt ortasında Windows 11 Fluent tarzı yarı saydam bir parlaklık göstergesi belirip 1.5 saniye sonra yumuşakça kaybolur.

### 2. 🌙 Gece Işığı (Mavi Işık Filtresi)
Win32 `SetDeviceGammaRamp` üzerinde mavi (`Blue`) kanalını kısarak f.lux veya Windows Night Light benzeri **göz yormayan sıcak amber gece modu** sağlar.

### 3. ⏰ Akıllı Gece/Gündüz Zamanlayıcısı (Smart Schedule)
- **20:00 - 08:00 Arası:** Otomatik olarak gece moduna geçer (%40 Parlaklık, %25 Gece Işığı).
- **08:00 Sonrası:** Otomatik olarak %100 doğal gün ışığına geri döner.

### 4. 🔋 Akıllı Pil Koruma Modu (Dizüstü Bilgisayarlar İçin)
Win32 Güç API'si ile şarj cihazının çıkarıldığını otomatik algılar; pil moduna geçildiğinde parlaklığı otomatik olarak %50'ye çekerek batarya ömrünü uzatır.

### 5. ⚡ C++ Seviyesinde Bellek Tüketimi (`EmptyWorkingSet`)
Windows çekirdek API'si ile çalışma kümesi kırpılır. Sistem tepsisinde arka plandayken yalnızca **~2 - 4 MB RAM** ve **%0 CPU** tüketir.

### 6. 🌐 GitHub Otomatik Güncelleme Kontrolü
Ayarlar sekmesinden tek tıkla GitHub Releases API'si sorgulanır; yeni bir sürüm çıktığında doğrudan bildirim sunar.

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
