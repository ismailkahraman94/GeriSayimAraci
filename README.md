# 🎯 Gelişmiş Pomodoro Çalışma Zamanlayıcısı

Ders çalışmak için profesyonel bir zamanlayıcı uygulaması. Pomodoro tekniği ile verimli çalışmanızı sağlar!

## ✨ Özellikler

### 🎯 Çalışma Timer'ı
- **Hızlı Süre Seçenekleri**: 10, 15, 20, 25 (Pomodoro), 30, 45, 60 dakika
- **Konu Takibi**: Hangi konu için çalıştığınızı not alın
- **Anlık İstatistik**: Bugünkü çalışma süresi ve Pomodoro sayısı
- **Sesli Bildirimler**: Başlangıç ve bitiş sesleri

### ☕ Mola Timer'ı
- **Kısa Mola**: 5 dakika
- **Orta Mola**: 15 dakika  
- **Uzun Mola**: 30 dakika
- Özel mola süreleri

### 📊 İstatistikler
- **Bugün**: Bugün toplam kaç dakika çalıştınız
- **Bu Hafta**: Son 7 günün özeti
- **Bu Ay**: Son 30 günün özeti
- **Toplam**: Tüm zamanların toplamı
- **Son Çalışmalar**: Son 10 çalışma oturumunuz

### ✅ Görev Yönetimi
- **To-Do List**: Yapılacaklar listesi
- **Görev İşaretleme**: Tamamlanan görevleri işaretleyin
- **Görev Silme**: Görevleri kolayca silin

### ⚙️ Ayarlar
- **🌙 Dark Mode**: Göz dostu karanlık tema
- **📌 Her Zaman Üstte**: Pencere her zaman diğer pencerelerin üstünde
- **🔊 Ses Seviyesi**: Bildirim seslerinin yüksekliği
- **⏰ Uyarı Sesi**: Son 10 saniyede uyarı (yakında eklenecek)
- **🔔 Masaüstü Bildirimleri**: Windows bildirimleri
- **Sayı Boyutu**: Timer sayılarının boyutunu ayarlayın

## 🚀 Kullanım

### Normal Python ile Çalıştırma
```powershell
python GeriSayim.py
```

### EXE Oluşturma
```powershell
pyinstaller GeriSayimAraci.spec
```

## 📦 Gereksinimler

Uygulamayı çalıştırmak için şu kütüphaneler gerekli:
- kivy
- plyer (Windows bildirimleri için)

Kurulum:
```powershell
pip install kivy plyer
```

## 🎓 Pomodoro Tekniği Nedir?

1. **25 dakika çalış** (1 Pomodoro)
2. **5 dakika mola ver**
3. **4 Pomodoro sonrası 15-30 dakika uzun mola**
4. Tekrarla!

## 📁 Dosya Yapısı

```
Geri Sayım Aracı/
├── GeriSayim.py          # Ana uygulama
├── settings.json         # Ayarlar
├── statistics.json       # İstatistikler
├── tasks.json            # Görevler
└── sesler/
    ├── ilk.wav          # Başlangıç sesi
    └── son.wav          # Bitiş sesi
```

## 💡 İpuçları

- **25 dakikalık Pomodoro** en verimli çalışma süresidir
- Her 2 saatte bir **uzun mola** yapın
- **Görevler sekmesinde** günlük hedeflerinizi belirleyin
- **İstatistikler** motivasyonunuzu artırır
- **Dark Mode** uzun süreli çalışmalarda göz yorgunluğunu azaltır

## 🎨 Özelleştirme

### Ses Dosyalarını Değiştirme
`sesler/` klasöründeki `ilk.wav` ve `son.wav` dosyalarını kendi ses dosyalarınızla değiştirebilirsiniz.

### Tema Renkleri
Kod içinde buton renklerini ve temayı özelleştirebilirsiniz.

## 📈 Gelecek Özellikler (Yakında)

- [ ] Haftalık/aylık grafik gösterimi
- [ ] Farklı ses paketleri
- [ ] Tam ekran minimal modu
- [ ] Otomatik mola başlatma
- [ ] Excel/CSV'ye veri aktarma

## 🐛 Sorun Giderme

### Sesler çalışmıyor
- `sesler/` klasöründe `ilk.wav` ve `son.wav` dosyalarının olduğundan emin olun
- MP3 dosyaları varsa `convert_audio.py` ile WAV'a dönüştürün

### Bildirimler çalışmıyor
- `plyer` kütüphanesinin kurulu olduğundan emin olun: `pip install plyer`
- Windows bildirim ayarlarını kontrol edin

## 👨‍💻 Geliştirici

Bu uygulama ders çalışmak için geliştirilmiş profesyonel bir zamanlayıcıdır.

---

**İyi Çalışmalar! 📚✨**
