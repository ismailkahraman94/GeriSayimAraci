"""
Türkçe ses dosyalarını oluşturur
"""
from gtts import gTTS
import os

# Ses klasörü
SESLER_DIR = "sesler"
if not os.path.exists(SESLER_DIR):
    os.makedirs(SESLER_DIR)

# Oluşturulacak sesler
sesler = {
    # Timer sesleri
    "basladi": "Geri sayım başladı!",
    "bitti": "Süre doldu!",
    "mola_basladi": "Mola başladı, dinlenin!",
    "mola_bitti": "Mola bitti, çalışmaya devam!",
    
    # Geri sayım sesleri (son 10 saniye)
    "10": "10",
    "9": "9", 
    "8": "8",
    "7": "7",
    "6": "6",
    "5": "5",
    "4": "4",
    "3": "3",
    "2": "2",
    "1": "1",
    "0": "Sıfır!",
    
    # Başarı mesajları
    "tebrikler": "Tebrikler! Pomodoro'nuzu tamamladınız!",
    "harika": "Harika gidiyorsun!",
}

print("🎙️ Türkçe ses dosyaları oluşturuluyor...\n")

for dosya_adi, metin in sesler.items():
    try:
        dosya_yolu = os.path.join(SESLER_DIR, f"{dosya_adi}.mp3")
        
        # Google TTS ile Türkçe ses oluştur
        tts = gTTS(text=metin, lang='tr', slow=False)
        tts.save(dosya_yolu)
        
        print(f"✓ {dosya_adi}.mp3 oluşturuldu: '{metin}'")
    except Exception as e:
        print(f"✗ {dosya_adi} oluşturulamadı: {e}")

print("\n🎉 Tüm sesler oluşturuldu!")
print("\nOluşturulan sesler:")
print("  - basladi.mp3: Timer başladığında")
print("  - bitti.mp3: Süre dolduğunda")
print("  - mola_basladi.mp3: Mola başladığında")
print("  - mola_bitti.mp3: Mola bittiğinde")
print("  - 0.mp3 - 10.mp3: Son 10 saniye geri sayım")
print("  - tebrikler.mp3, harika.mp3: Başarı mesajları")
