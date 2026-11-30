# Lumina ✦ Windows 11 Fluent Screen Dimmer & Night Light

![Lumina Logo](logo.png)

**Lumina**, Windows 11 masaüstü ve dizüstü bilgisayarlar için tasarlanmış; harici monitör tuşlarına, DDC/CI protokolüne veya ekran katmanı (overlay) numaralarına gerek duymadan doğrudan Windows `gdi32.dll` (`SetDeviceGammaRamp`) üzerinden çalışan ultra hafif, modern ve donanım çıkışlı bir ekran parlaklığı ve gece ışığı yöneticisidir.

---

## Öne Çıkan Özellikler

- **Donanımsal Gama Kontrolü (GDI32):** Harici monitörler veya laptop ekranları fark etmeksizin renk çıkışını doğrudan kısar.
- **Sıfır Performans Kaybı:** Şeffaf overlay katmanları kullanmaz. Tam ekran oyunlarda ve uygulamalarda FPS düşüşü yaşatmaz, tıklama engeli oluşturmaz.
- **Gece Işığı (Mavi Işık Filtresi):** Mavi (`Blue`) kanalını kısarak f.lux veya Windows Night Light benzeri göz yormayan sıcak gece tonu sağlar.
- **Hızlı Ön Ayarlar (Presets):** Tek tıkla `Gece (%30)`, `Ofis (%60)` ve `Canlı (%100)` modları arasında anında geçiş.
- **Windows ile Otomatik Başlatma:** Ayarlar sekmesindeki tek tıkla Windows Kayıt Defteri (`HKCU\...\Run`) entegrasyonu.
- **C++ Düzeyinde Bellek Yönetimi (`EmptyWorkingSet`):** Sistem tepsisinde arka planda çalışırken yalnızca **~2 - 4 MB RAM** ve **%0 CPU** tüketir.
- **Windows 11 Fluent UI & Koyu Tema:** Görev çubuğunun hemen üstünde açılan, hover efektlerine ve fare tekerleği (`Scroll Wheel`) desteğine sahip şık açılır pencere.
- **Güvenli Sıfırlama:** Uygulama kapatıldığında ekran gama değerini otomatik olarak orijinal varsayılanına geri döndürür.

---

## Kurulum ve Çalıştırma

### Yöntem 1: Tek Tıkla Kurulum (Önerilen)
`dist/Lumina_Setup.exe` dosyasını çalıştırarak masaüstünüze ve Başlat Menünüze otomatik olarak ekleyebilirsiniz.

### Yöntem 2: Taşınabilir Sürüm (Portable)
`dist/Lumina.exe` dosyasını doğrudan çalıştırabilirsiniz; herhangi bir kurulum gerektirmez.

---

## Geliştirici / Kaynak Koddan Derleme

```bash
# 1. Bağımlılıkları Yükleyin
pip install -r requirements.txt

# 2. Kaynak Koddan Çalıştırın
python lumina.py

# 3. Bağımsız Portable EXE Derleyin
python -m PyInstaller --noconsole --onefile --icon=app_icon.ico --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina lumina.py

# 4. Kurulum Paketini (Setup EXE) Derleyin
python -m PyInstaller --noconsole --onefile --icon=app_icon.ico --add-data "dist/Lumina.exe;." --add-data "app_icon.ico;." --add-data "logo.png;." -n Lumina_Setup installer.py
```
