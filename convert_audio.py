"""
MP3 dosyalarını WAV formatına dönüştürür.
Kivy'nin AudioSDL2 backend'i MP3 formatını desteklemediği için bu gerekli.

NOT: Bu script için ffmpeg yüklü olmalı veya online bir dönüştürücü kullanabilirsiniz:
- https://online-audio-converter.com/
- https://convertio.co/mp3-wav/

Alternatif: Manuel dönüştürme talimatları:
1. https://online-audio-converter.com/ adresine gidin
2. 'ilk.mp3' dosyasını yükleyin, WAV formatını seçin ve indirin
3. 'son.mp3' dosyasını yükleyin, WAV formatını seçin ve indirin
4. Her iki WAV dosyasını 'sesler' klasörüne kopyalayın
"""
import os
import subprocess

def convert_with_ffmpeg(mp3_file, wav_file):
    """FFmpeg kullanarak MP3'ü WAV'a dönüştürür."""
    try:
        subprocess.run([
            'ffmpeg', '-i', mp3_file, 
            '-acodec', 'pcm_s16le', 
            '-ar', '44100', 
            wav_file
        ], check=True, capture_output=True)
        print(f"✓ Dönüştürüldü: {os.path.basename(mp3_file)} -> {os.path.basename(wav_file)}")
        return True
    except FileNotFoundError:
        print("✗ FFmpeg bulunamadı! Lütfen FFmpeg'i kurun: https://ffmpeg.org/download.html")
        print("\nAlternatif: Ses dosyalarını online dönüştürün:")
        print("  1. https://online-audio-converter.com/ adresine gidin")
        print("  2. MP3 dosyalarını yükleyin ve WAV formatına dönüştürün")
        print("  3. Dönüştürülen WAV dosyalarını 'sesler' klasörüne koyun")
        return False
    except Exception as e:
        print(f"✗ Hata: {mp3_file} dönüştürülemedi - {e}")
        return False

if __name__ == "__main__":
    sesler_dir = "sesler"
    
    # MP3 dosyalarını bul
    mp3_files = [f for f in os.listdir(sesler_dir) if f.endswith('.mp3')]
    
    if not mp3_files:
        print("Sesler klasöründe MP3 dosyası bulunamadı.")
    else:
        print(f"{len(mp3_files)} MP3 dosyası bulundu. Dönüştürülüyor...\n")
        
        success = True
        for mp3_file in mp3_files:
            mp3_path = os.path.join(sesler_dir, mp3_file)
            wav_file = mp3_file.replace('.mp3', '.wav')
            wav_path = os.path.join(sesler_dir, wav_file)
            
            if not convert_with_ffmpeg(mp3_path, wav_path):
                success = False
                break
        
        if success:
            print("\nDönüştürme tamamlandı!")
            print("Artık uygulamayı çalıştırabilirsiniz: python GeriSayim.py")

