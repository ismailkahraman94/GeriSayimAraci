import os
import json
import sys
from datetime import datetime, timedelta
import random

# Theme System
try:
    from theme_system import ThemeManager
except ImportError:
    class ThemeManager:
        def __init__(self, *args, **kwargs): pass
        def get_colors(self): 
            # Fallback colors (Dark theme default)
            return {
                "bg": (0.07, 0.07, 0.07, 1),
                "surface": (0.12, 0.12, 0.12, 1),
                "surface_light": (0.18, 0.18, 0.18, 1),
                "primary": (1.0, 0.32, 0.32, 1),
                "secondary": (0.41, 0.94, 0.68, 1),
                "text": (1, 1, 1, 1),
                "text_secondary": (0.7, 0.7, 0.7, 1),
                "accent": (0.27, 0.54, 1.0, 1),
                "input_bg": (0.17, 0.17, 0.17, 1),
                "success": (0.0, 0.78, 0.33, 1),
                "warning": (1.0, 0.84, 0.0, 1),
                "error": (0.84, 0.0, 0.0, 1),
                "border": (0.2, 0.2, 0.2, 1),
            }
        def toggle_theme(self): return "light"

# Kivy ses motoru ayarı - GStreamer kullan (MP3 desteği için)
os.environ['KIVY_AUDIO'] = 'sdl2,gstplayer,ffpyplayer'

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.uix.checkbox import CheckBox
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.widget import Widget

# Grafik için matplotlib
import matplotlib
matplotlib.use('Agg')  # Backend ayarı (GUI olmadan)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from io import BytesIO

# SOUND_DIR ayarı: PyInstaller ile çalışabilmesi için düzeltildi
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SOUND_DIR = os.path.join(BASE_DIR, "sesler")

# Ses dosyası yükleme fonksiyonu - birden fazla format dener
def load_sound(sound_name):
    """Verilen ses dosyasını yükler. Önce .wav, sonra .ogg, en son .mp3 dener."""
    formats = ['.wav', '.ogg', '.mp3']
    for fmt in formats:
        sound_path = os.path.join(SOUND_DIR, sound_name + fmt)
        if os.path.exists(sound_path):
            sound = SoundLoader.load(sound_path)
            if sound:
                print(f"✓ Ses yüklendi: {sound_path}")
                return sound
            else:
                print(f"✗ Ses dosyası yüklenemedi (format desteklenmiyor): {sound_path}")
    print(f"✗ Hiçbir formatta ses dosyası bulunamadı: {sound_name}")
    return None

# Ses Yöneticisi - sesleri başlangıçta yükler ve saklar
class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.load_all_sounds()
    
    def load_all_sounds(self):
        """Tüm sesleri başlangıçta yükler"""
        # Timer sesleri
        sound_names = [
            "ilk", "son",  # Eski sesler (yedek)
            "basladi", "bitti",  # Türkçe timer sesleri
            "mola_basladi", "mola_bitti",  # Mola sesleri
            "tebrikler", "harika",  # Başarı mesajları
            # Geri sayım sesleri (0-10)
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"
        ]
        for name in sound_names:
            sound = load_sound(name)
            if sound:
                self.sounds[name] = sound
                print(f"✓ {name} sesi yüklendi")
    
    def play(self, sound_name, volume=1.0):
        """Ses çalar"""
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            # Eğer ses çalıyorsa durdur ve başa sar
            if sound.state == 'play':
                sound.stop()
            sound.volume = volume
            sound.play()
            print(f"♪ {sound_name} sesi çalınıyor (volume: {volume})")
            return True
        else:
            print(f"✗ Ses bulunamadı: {sound_name}")
            return False

# Global ses yöneticisi
sound_manager = SoundManager()

# ---------------- STATISTICS MANAGER ----------------
class StatisticsManager:
    def __init__(self, filename="statistics.json"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.filename = os.path.join(app_dir, filename)
        self.stats = {
            "total_minutes": 0,
            "total_pomodoros": 0,
            "daily": {},  # "YYYY-MM-DD": {"minutes": 0, "pomodoros": 0}
            "sessions": [],  # [{"date": "...", "duration": ..., "type": "study/break", "note": "..."}]
            "daily_goal_minutes": 120,  # Varsayılan: 2 saat
            "daily_goal_pomodoros": 4   # Varsayılan: 4 Pomodoro
        }
        self.load_stats()

    def load_stats(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    self.stats = json.load(f)
            except Exception as e:
                print(f"İstatistikler yüklenirken hata: {e}")

    def save_stats(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.stats, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"İstatistikler kaydedilirken hata: {e}")

    def add_session(self, duration_minutes, session_type="study", note=""):
        """Bir çalışma oturumu ekle"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Günlük istatistikleri güncelle
        if today not in self.stats["daily"]:
            self.stats["daily"][today] = {"minutes": 0, "pomodoros": 0}
        
        self.stats["daily"][today]["minutes"] += duration_minutes
        
        if session_type == "study" and duration_minutes >= 20:  # 20+ dakika = 1 pomodoro
            self.stats["daily"][today]["pomodoros"] += 1
            self.stats["total_pomodoros"] += 1
        
        self.stats["total_minutes"] += duration_minutes
        
        # Oturum kaydı ekle
        self.stats["sessions"].append({
            "date": datetime.now().isoformat(),
            "duration": duration_minutes,
            "type": session_type,
            "note": note
        })
        
        self.save_stats()

    def get_today_stats(self):
        today = datetime.now().strftime("%Y-%m-%d")
        return self.stats["daily"].get(today, {"minutes": 0, "pomodoros": 0})

    def get_week_stats(self):
        """Son 7 günün istatistikleri"""
        total_minutes = 0
        total_pomodoros = 0
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            if date in self.stats["daily"]:
                total_minutes += self.stats["daily"][date]["minutes"]
                total_pomodoros += self.stats["daily"][date]["pomodoros"]
        return {"minutes": total_minutes, "pomodoros": total_pomodoros}

    def get_month_stats(self):
        """Son 30 günün istatistikleri"""
        total_minutes = 0
        total_pomodoros = 0
        for i in range(30):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            if date in self.stats["daily"]:
                total_minutes += self.stats["daily"][date]["minutes"]
                total_pomodoros += self.stats["daily"][date]["pomodoros"]
        return {"minutes": total_minutes, "pomodoros": total_pomodoros}

    def get_streak(self):
        """Arka arkaya çalışma serisi (streak)"""
        if not self.stats["daily"]:
            return 0
        
        streak = 0
        current_date = datetime.now().date()
        
        while True:
            date_str = current_date.strftime("%Y-%m-%d")
            if date_str in self.stats["daily"] and self.stats["daily"][date_str].get("minutes", 0) > 0:
                streak += 1
                current_date -= timedelta(days=1)
            else:
                break
        
        return streak

    def set_daily_goal(self, goal_type, value):
        """Günlük hedef belirle"""
        if goal_type == "minutes":
            self.stats["daily_goal_minutes"] = value
        elif goal_type == "pomodoros":
            self.stats["daily_goal_pomodoros"] = value
        self.save_stats()

    def get_daily_progress(self):
        """Bugünkü hedefe göre ilerleme yüzdesi"""
        today = self.get_today_stats()
        min_progress = min(100, (today["minutes"] / self.stats.get("daily_goal_minutes", 120)) * 100) if self.stats.get("daily_goal_minutes", 120) > 0 else 0
        pom_progress = min(100, (today["pomodoros"] / self.stats.get("daily_goal_pomodoros", 4)) * 100) if self.stats.get("daily_goal_pomodoros", 4) > 0 else 0
        return {"minutes": min_progress, "pomodoros": pom_progress}

    def get_weekly_data(self):
        """Son 7 günün günlük verilerini döndür (grafik için)"""
        data = []
        for i in range(6, -1, -1):  # 6 gün önce → bugün
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            day_name = (datetime.now() - timedelta(days=i)).strftime("%a")  # Pzt, Sal, ...
            stats = self.stats["daily"].get(date, {"minutes": 0, "pomodoros": 0})
            data.append({
                "date": date,
                "day": day_name,
                "minutes": stats["minutes"],
                "pomodoros": stats["pomodoros"]
            })
        return data

    def get_achievements(self):
        """Kazanılan rozetler"""
        achievements = []
        
        # Toplam istatistikler
        total_pom = self.stats.get("total_pomodoros", 0)
        total_min = self.stats.get("total_minutes", 0)
        total_hours = total_min // 60
        streak = self.get_streak()
        
        # Pomodoro Rozetleri
        if total_pom >= 1:
            achievements.append({"name": "İlk Adım", "icon": "🎯", "desc": "İlk Pomodoro'nu tamamladın!"})
        if total_pom >= 10:
            achievements.append({"name": "Başlangıç", "icon": "⭐", "desc": "10 Pomodoro tamamlandı"})
        if total_pom >= 50:
            achievements.append({"name": "Deneyimli", "icon": "🌟", "desc": "50 Pomodoro tamamlandı"})
        if total_pom >= 100:
            achievements.append({"name": "Uzman", "icon": "💎", "desc": "100 Pomodoro tamamlandı"})
        if total_pom >= 250:
            achievements.append({"name": "Master", "icon": "👑", "desc": "250 Pomodoro tamamlandı"})
        
        # Süre Rozetleri
        if total_hours >= 1:
            achievements.append({"name": "İlk Saat", "icon": "⏰", "desc": "1 saat çalıştın"})
        if total_hours >= 10:
            achievements.append({"name": "Kararlı", "icon": "💪", "desc": "10 saat çalıştın"})
        if total_hours >= 50:
            achievements.append({"name": "Azimli", "icon": "🔥", "desc": "50 saat çalıştın"})
        if total_hours >= 100:
            achievements.append({"name": "Efsane", "icon": "🏆", "desc": "100 saat çalıştın"})
        
        # Streak Rozetleri
        if streak >= 3:
            achievements.append({"name": "3 Günlük Seri", "icon": "🔥", "desc": f"{streak} gün üst üste çalışıyorsun"})
        if streak >= 7:
            achievements.append({"name": "Haftalık Şampiyon", "icon": "🏅", "desc": f"{streak} gün üst üste çalışıyorsun"})
        if streak >= 30:
            achievements.append({"name": "Aylık Kahraman", "icon": "🎖️", "desc": f"{streak} gün üst üste çalışıyorsun"})
        
        return achievements

# ---------------- SETTINGS YÖNETİMİ ----------------
class SettingsManager:
    def __init__(self, filename="settings.json"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.filename = os.path.join(app_dir, filename)
        self.defaults = {
            "font_size": 120,
            "dark_mode": False,
            "always_on_top": False,
            "sound_volume": 1.0,
            "enable_tick_sound": True,
            "auto_start_break": False,
            "notification_enabled": True
        }
        self.settings = {}
        self.load_settings()

    def load_settings(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    loaded_settings = json.load(f)
                    self.settings = {}
                    for key in self.defaults:
                        self.settings[key] = loaded_settings.get(key, self.defaults[key])
            except Exception as e:
                print(f"Ayarlar yüklenirken hata: {e}")
                self.settings = self.defaults.copy()
        else:
            self.settings = self.defaults.copy()
        self.save_settings()

    def save_settings(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Ayarlar kaydedilirken hata: {e}")

    def update_setting(self, key, value):
        self.settings[key] = value
        self.save_settings()
    
    def get_telegram_config(self):
        """Telegram bot config'i al"""
        try:
            # telegram_config.json dosyasını oku
            config_file = os.path.join(os.path.dirname(self.filename), "telegram_config.json")
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return {
                        "bot_token": config.get("bot_token"),
                        "chat_id": config.get("chat_id")
                    }
        except Exception as e:
            print(f"Telegram config okuma hatası: {e}")
        
        return {"bot_token": None, "chat_id": None}

# ---------------- GÖREV YÖNETİMİ ----------------
class TaskManager:
    def __init__(self, filename="tasks.json"):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.filename = os.path.join(app_dir, filename)
        self.tasks = []
        self.load_tasks()

    def load_tasks(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except Exception as e:
                print(f"Görevler yüklenirken hata: {e}")

    def save_tasks(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Görevler kaydedilirken hata: {e}")

    def add_task(self, task_text):
        self.tasks.append({"text": task_text, "completed": False, "created": datetime.now().isoformat()})
        self.save_tasks()

    def remove_task(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks.pop(index)
            self.save_tasks()

    def toggle_task(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks[index]["completed"] = not self.tasks[index]["completed"]
            self.save_tasks()

# ---------------- TIMER BASE CLASS ----------------
class BaseTimer(BoxLayout):
    def __init__(self, settings_manager, stats_manager, level_system=None, quest_manager=None, **kwargs):
        super(BaseTimer, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.settings_manager = settings_manager
        self.stats_manager = stats_manager
        self.level_system = level_system  # XP sistemi
        self.quest_manager = quest_manager  # Quest sistemi
        self.remaining_seconds = 0
        self.initial_seconds = 0
        self.timer_event = None
        self.paused = False
        self.session_type = "study"  # "study" veya "break"
        self.current_note = ""
        
        # Otomatik Pomodoro döngüsü
        self.auto_cycle_enabled = True  # Varsayılan olarak AÇIK
        self.cycle_count = 0  # Kaçıncı pomodoro (0-7)
        self.pomodoro_cycle = [25, 5, 25, 5, 25, 5, 25, 30]  # 25-5-25-5-25-5-25-30

    def play_sound(self, sound_name):
        """Ses çalar"""
        volume = self.settings_manager.settings.get("sound_volume", 1.0)
        sound_manager.play(sound_name, volume)

    def start_timer(self, minutes, session_type="study", note=""):
        if self.timer_event and self.paused:
            self.paused = False
            return

        self.initial_seconds = minutes * 60
        self.remaining_seconds = self.initial_seconds
        self.session_type = session_type
        self.current_note = note
        self.update_timer_display()

        # Türkçe ses: "Geri sayım başladı!" veya "Mola başladı, dinlenin!"
        if session_type == "study":
            self.play_sound("basladi")
        else:
            self.play_sound("mola_basladi")
        
        if not self.timer_event:
            self.timer_event = Clock.schedule_interval(self.update, 1)

    def pause_timer(self):
        if self.timer_event:
            self.paused = not self.paused

    def reset_timer(self):
        if self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None
        self.remaining_seconds = 0
        self.update_timer_display()
        self.paused = False

    def update(self, dt):
        if not self.paused:
            if self.remaining_seconds > 0:
                self.remaining_seconds -= 1
                self.update_timer_display()
                
                # Son 10 saniyede Türkçe geri sayım
                if self.remaining_seconds <= 10 and self.remaining_seconds > 0:
                    # "10", "9", "8"... seslerini çal
                    self.play_sound(str(self.remaining_seconds))
                elif self.remaining_seconds == 0:
                    # "Sıfır!" sesi
                    self.play_sound("0")
            else:
                self.stop_timer()

    def update_timer_display(self):
        pass  # Alt sınıflar implement edecek

    def stop_timer(self):
        if self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None
        
        # İstatistiklere ekle
        duration_minutes = self.initial_seconds // 60
        self.stats_manager.add_session(duration_minutes, self.session_type, self.current_note)
        
        self.update_timer_display()
        
        # Türkçe ses: "Süre doldu!" veya "Mola bitti, çalışmaya devam!"
        if self.session_type == "study":
            # %50 şansla "Tebrikler!" veya "Süre doldu!" 
            if random.random() < 0.5:
                self.play_sound("tebrikler")
            else:
                self.play_sound("bitti")
        else:
            self.play_sound("mola_bitti")

        # Windows bildirimi
        if self.settings_manager.settings.get("notification_enabled", True):
            try:
                from plyer import notification
                notification.notify(
                    title="Süre Doldu!",
                    message=f"{duration_minutes} dakikalık {self.session_type} tamamlandı!",
                    timeout=10
                )
            except:
                pass  # plyer yüklü değilse sessizce geç
        
        # Otomatik Pomodoro döngüsü
        if self.auto_cycle_enabled and hasattr(self, 'pomodoro_cycle'):
            self.cycle_count += 1
            if self.cycle_count >= len(self.pomodoro_cycle):
                self.cycle_count = 0  # Döngüyü yeniden başlat
                print("🔄 Pomodoro döngüsü tamamlandı! Yeniden başlatılıyor...")
            
            # Sonraki süreyi başlat
            next_duration = self.pomodoro_cycle[self.cycle_count]
            next_type = "study" if self.cycle_count % 2 == 0 else "break"
            
            print(f"🔄 Otomatik başlatılıyor: {next_duration} dk {next_type}")
            
            # 3 saniye sonra otomatik başlat
            Clock.schedule_once(lambda dt: self.start_timer(next_duration, next_type, f"Otomatik {next_type}"), 3)

        # Popup
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        msg = f"{'Çalışma' if self.session_type == 'study' else 'Mola'} süresi doldu!\n"
        msg += f"Toplam: {duration_minutes} dakika"
        content.add_widget(Label(text=msg))
        close_button = Button(text="Tamam", size_hint=(1, 0.3))
        content.add_widget(close_button)
        popup = Popup(title="Süre Doldu!", content=content, size_hint=(0.6, 0.4))
        close_button.bind(on_press=popup.dismiss)
        popup.open()

# ---------------- BİRLEŞİK TİMER SEKMESİ (ÇALIŞMA + MOLA) ----------------
class UnifiedTimerTab(BaseTimer):
    def __init__(self, settings_manager, stats_manager, **kwargs):
        super(UnifiedTimerTab, self).__init__(settings_manager, stats_manager, None, None, **kwargs)
        
        self.padding = 20
        self.spacing = 15
        
        # Üst kısım: Streak ve İstatistikler (Card içinde)
        stats_card = Card(orientation="horizontal", size_hint=(1, 0.08))
        self.streak_label = Label(text="🔥 0 gün seri", font_size=16, size_hint=(0.25, 1))
        self.stats_label = Label(text="📊 Bugün: 0 dk | 0 Pomodoro", font_size=16, size_hint=(0.5, 1))
        self.clock_label = Label(text="🕐 00:00:00", font_size=16, size_hint=(0.25, 1))
        stats_card.add_widget(self.streak_label)
        stats_card.add_widget(self.stats_label)
        stats_card.add_widget(self.clock_label)
        self.add_widget(stats_card)
        
        # Saat güncelleme başlat
        Clock.schedule_interval(self.update_clock, 1)
        
        # Timer Alanı (Büyük Card)
        timer_card = Card(orientation="vertical", size_hint=(1, 0.4))
        
        # Progress bar (hedef göstergesi)
        progress_box = BoxLayout(orientation="vertical", size_hint=(1, 0.15), spacing=5)
        self.goal_label = Label(text="Hedef: 0/4 Pomodoro", font_size=14, size_hint=(1, 0.4))
        self.progress_bar = ProgressBar(max=100, value=0, size_hint=(1, 0.6))
        progress_box.add_widget(self.goal_label)
        progress_box.add_widget(self.progress_bar)
        timer_card.add_widget(progress_box)
        
        # Timer label (büyük sayaç)
        self.timer_label = Label(
            text="00:00", 
            font_size=self.settings_manager.settings.get("font_size", 120),
            size_hint=(1, 0.6),
            bold=True,
            color=theme_manager.get_colors()["primary"]
        )
        timer_card.add_widget(self.timer_label)
        
        # Mod seçimi (Çalışma / Mola)
        mode_box = BoxLayout(orientation="horizontal", size_hint=(1, 0.25), spacing=20, padding=[50, 0, 50, 0])
        self.mode_study_btn = StyledButton(text="🎯 Çalışma", bg_color=theme_manager.get_colors()["primary"])
        self.mode_break_btn = StyledButton(text="☕ Mola", bg_color=theme_manager.get_colors()["surface_light"]) # Inactive color
        self.mode_study_btn.bind(on_press=self.select_study_mode)
        self.mode_break_btn.bind(on_press=self.select_break_mode)
        mode_box.add_widget(self.mode_study_btn)
        mode_box.add_widget(self.mode_break_btn)
        timer_card.add_widget(mode_box)
        self.current_mode = "study"  # Varsayılan mod
        
        self.add_widget(timer_card)
        
        # Alt Kontrol Alanı (Card)
        control_card = Card(orientation="vertical", size_hint=(1, 0.35))
        
        # Not girişi
        note_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.25), spacing=10)
        note_layout.add_widget(Label(text="Konu:", font_size=16, size_hint=(0.15, 1)))
        self.note_input = ModernTextInput(hint_text="Ne üzerinde çalışacaksın?", multiline=False, size_hint=(0.85, 1))
        note_layout.add_widget(self.note_input)
        control_card.add_widget(note_layout)
        
        # Süre seçimi
        input_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.35), spacing=10)
        input_layout.add_widget(Label(text="Süre (dk):", font_size=16, size_hint=(0.15, 1)))
        self.time_input = ModernTextInput(
            text="25",
            multiline=False,
            input_filter="int",
            font_size=20,
            size_hint=(0.15, 1)
        )
        input_layout.add_widget(self.time_input)
        
        # Hızlı süre butonları
        quick_time_layout = GridLayout(cols=4, spacing=5, size_hint=(0.7, 1))
        for duration in [5, 10, 15, 20, 25, 30, 45, 60]:
            btn = StyledButton(text=str(duration), font_size=14, bg_color=theme_manager.get_colors()["surface_light"])
            btn.bind(on_press=lambda instance, d=duration: self.set_quick_time(d))
            quick_time_layout.add_widget(btn)
        input_layout.add_widget(quick_time_layout)
        control_card.add_widget(input_layout)
        
        # Kontrol butonları
        control_buttons = BoxLayout(orientation="horizontal", size_hint=(1, 0.4), spacing=15)
        self.start_button = StyledButton(text="🎯 Başlat", bg_color=theme_manager.get_colors()["success"])
        self.pause_button = StyledButton(text="⏸ Duraklat", bg_color=theme_manager.get_colors()["accent"])
        self.reset_button = StyledButton(text="🔄 Sıfırla", bg_color=theme_manager.get_colors()["warning"])
        self.auto_cycle_button = StyledButton(text="🔄 Oto: ON", bg_color=theme_manager.get_colors()["surface_light"])
        
        control_buttons.add_widget(self.start_button)
        control_buttons.add_widget(self.pause_button)
        control_buttons.add_widget(self.reset_button)
        control_buttons.add_widget(self.auto_cycle_button)
        control_card.add_widget(control_buttons)
        
        self.add_widget(control_card)
        
        self.start_button.bind(on_press=self.on_start)
        self.pause_button.bind(on_press=lambda x: self.pause_timer())
        self.reset_button.bind(on_press=lambda x: self.reset_timer())
        self.auto_cycle_button.bind(on_press=self.toggle_auto_cycle)
        
        # İlk güncelleme
        self.update_timer_display()
        self.update_stats_display()
    
    def select_study_mode(self, instance):
        """Çalışma modunu seç"""
        self.current_mode = "study"
        # Update button colors
        self.mode_study_btn.bg_color = theme_manager.get_colors()["primary"]
        self.mode_break_btn.bg_color = theme_manager.get_colors()["surface_light"]
        # Trigger redraw
        self.mode_study_btn.on_release()
        self.mode_break_btn.on_release()
        
        self.timer_label.color = theme_manager.get_colors()["primary"]
        self.time_input.text = "25"
        print("✓ Çalışma modu seçildi")
    
    def select_break_mode(self, instance):
        """Mola modunu seç"""
        self.current_mode = "break"
        # Update button colors
        self.mode_break_btn.bg_color = theme_manager.get_colors()["secondary"]
        self.mode_study_btn.bg_color = theme_manager.get_colors()["surface_light"]
        # Trigger redraw
        self.mode_break_btn.on_release()
        self.mode_study_btn.on_release()
        
        self.timer_label.color = theme_manager.get_colors()["secondary"]
        self.time_input.text = "5"
        print("✓ Mola modu seçildi")
    
    def set_quick_time(self, minutes):
        self.time_input.text = str(minutes)
    
    def on_start(self, instance):
        try:
            minutes = int(self.time_input.text)
            if minutes > 0:
                note = self.note_input.text.strip() or f"{minutes} dakika {self.current_mode}"
                self.start_timer(minutes, self.current_mode, note)
                self.update_stats_display()
        except ValueError:
            pass
    
    def update_timer_display(self):
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        self.timer_label.text = f"{minutes:02d}:{seconds:02d}"
        self.timer_label.font_size = self.settings_manager.settings.get("font_size", 120)
    
    def update_clock(self, dt):
        """Gerçek dünya saatini güncelle"""
        from datetime import datetime
        now = datetime.now()
        self.clock_label.text = f"🕐 {now.strftime('%H:%M:%S')}"
    
    def update_stats_display(self):
        today = self.stats_manager.get_today_stats()
        self.stats_label.text = f"📊 Bugün: {today['minutes']} dk | {today['pomodoros']} Pomodoro"
        
        # Streak güncelle
        streak = self.stats_manager.get_streak()
        streak_text = f"🔥 {streak} gün seri" if streak > 0 else "📅 Bugün başla!"
        self.streak_label.text = streak_text
        
        # Progress bar güncelle
        progress_data = self.stats_manager.get_daily_progress()
        self.progress_bar.value = progress_data["pomodoros"]
        
        # Hedef label güncelle
        goal = self.stats_manager.stats.get("daily_goal_pomodoros", 4)
        self.goal_label.text = f"Hedef: {today['pomodoros']}/{goal} Pomodoro (%{progress_data['pomodoros']:.0f})"
        
        # Level göstergesini güncelle
        if self.level_system and hasattr(self, 'level_label'):
            self.level_label.text = f"🎮 Level {self.level_system.get_level()} - {self.level_system.get_title()}"
            self.xp_progress.value = self.level_system.get_xp_percentage()
            self.xp_label.text = f"{self.level_system.get_xp()}/{self.level_system.get_xp_for_next_level(self.level_system.get_level())} XP"
    
    def toggle_auto_cycle(self, instance):
        """Otomatik Pomodoro döngüsünü aç/kapat"""
        self.auto_cycle_enabled = not self.auto_cycle_enabled
        if self.auto_cycle_enabled:
            self.auto_cycle_button.text = "🔄 Oto Döngü: ON"
            self.auto_cycle_button.background_color = (0.2, 0.8, 0.2, 1)
            self.cycle_count = 0  # Döngüyü başa al
            print("✓ Otomatik Pomodoro döngüsü AÇIK (25-5-25-5-25-5-25-30)")
        else:
            self.auto_cycle_button.text = "🔄 Oto Döngü: OFF"
            self.auto_cycle_button.background_color = (0.5, 0.5, 0.5, 1)
            print("✗ Otomatik Pomodoro döngüsü KAPALI")

# ---------------- ÇALIŞMA TİMER SEKMESİ ----------------
class StudyTimerTab(BaseTimer):
    def __init__(self, settings_manager, stats_manager, telegram_notifier=None, **kwargs):
        super(StudyTimerTab, self).__init__(settings_manager, stats_manager, telegram_notifier, **kwargs)
        
        # Timer label
        self.timer_label = Label(
            text="00:00", 
            font_size=self.settings_manager.settings.get("font_size", 120),
            size_hint=(1, 0.5)
        )
        self.add_widget(self.timer_label)

        # Not girişi
        note_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), spacing=5, padding=5)
        note_layout.add_widget(Label(text="Konu:", font_size=16, size_hint=(0.2, 1)))
        self.note_input = TextInput(
            text="", 
            multiline=False, 
            hint_text="Çalıştığınız konuyu yazın...", 
            font_size=16,
            size_hint=(0.8, 1)
        )
        note_layout.add_widget(self.note_input)
        self.add_widget(note_layout)

        # Dakika girişi ve hızlı seçenekler
        input_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=5, padding=5)
        self.time_input = TextInput(
            text="25", 
            multiline=False, 
            input_filter="int", 
            hint_text="Dakika", 
            font_size=18,
            size_hint=(0.3, 1)
        )
        input_layout.add_widget(self.time_input)

        # Pomodoro ve diğer süre butonları
        for duration in [10, 15, 20, 25, 30, 45, 60]:
            btn_text = str(duration) if duration != 60 else "1s"
            btn = Button(text=btn_text, font_size=16)
            btn.bind(on_press=lambda instance, d=duration: self.set_quick_time(d))
            input_layout.add_widget(btn)
        self.add_widget(input_layout)

        # Kontrol butonları
        control_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=10, padding=5)
        self.start_button = Button(text="🎯 Başlat", font_size=18, background_color=(0.2, 0.8, 0.2, 1))
        self.pause_button = Button(text="⏸ Duraklat", font_size=18)
        self.reset_button = Button(text="🔄 Sıfırla", font_size=18)
        self.auto_cycle_button = Button(text="🔄 Oto Döngü: OFF", font_size=16, background_color=(0.5, 0.5, 0.5, 1))
        control_layout.add_widget(self.start_button)
        control_layout.add_widget(self.pause_button)
        control_layout.add_widget(self.reset_button)
        control_layout.add_widget(self.auto_cycle_button)
        self.add_widget(control_layout)

        self.start_button.bind(on_press=self.on_start)
        self.pause_button.bind(on_press=lambda x: self.pause_timer())
        self.reset_button.bind(on_press=lambda x: self.reset_timer())
        self.auto_cycle_button.bind(on_press=self.toggle_auto_cycle)

        # Hedef ve Streak Göstergesi
        goal_layout = BoxLayout(orientation="vertical", size_hint=(1, 0.1), spacing=2, padding=5)
        
        # Streak
        streak = self.stats_manager.get_streak()
        streak_text = f"🔥 {streak} gün seri" if streak > 0 else "📅 Bugün başla!"
        self.streak_label = Label(text=streak_text, font_size=14, bold=True)
        goal_layout.add_widget(self.streak_label)
        
        # Progress bar
        progress_data = self.stats_manager.get_daily_progress()
        self.progress_bar = ProgressBar(max=100, value=progress_data["pomodoros"], size_hint=(1, 0.3))
        goal_layout.add_widget(self.progress_bar)
        
        # Hedef label
        goal = self.stats_manager.stats.get("daily_goal_pomodoros", 4)
        today = self.stats_manager.get_today_stats()
        self.goal_label = Label(text=f"Hedef: {today['pomodoros']}/{goal} Pomodoro (%{progress_data['pomodoros']:.0f})", font_size=12)
        goal_layout.add_widget(self.goal_label)
        
        self.add_widget(goal_layout)

        # Bugünün istatistiği
        self.stats_label = Label(text="", font_size=14, size_hint=(1, 0.05))
        self.add_widget(self.stats_label)
        self.update_stats_display()

        self.apply_dark_mode()

    def apply_dark_mode(self):
        dark = self.settings_manager.settings.get("dark_mode", False)
        if dark:
            Window.clearcolor = (0.1, 0.1, 0.1, 1)
            self.timer_label.color = (1, 1, 1, 1)
        else:
            Window.clearcolor = (1, 1, 1, 1)
            self.timer_label.color = (0, 0, 0, 1)

    def set_quick_time(self, minutes):
        self.time_input.text = str(minutes)

    def on_start(self, instance):
        try:
            minutes = int(self.time_input.text)
        except ValueError:
            minutes = 25
        note = self.note_input.text
        self.start_timer(minutes, "study", note)

    def update_timer_display(self):
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        self.timer_label.text = f"{minutes:02d}:{seconds:02d}"
        self.timer_label.font_size = self.settings_manager.settings.get("font_size", 120)

    def update_stats_display(self):
        today = self.stats_manager.get_today_stats()
        self.stats_label.text = f"📊 Bugün: {today['minutes']} dk | {today['pomodoros']} Pomodoro"
        
        # Streak güncelle
        streak = self.stats_manager.get_streak()
        streak_text = f"🔥 {streak} gün seri" if streak > 0 else "📅 Bugün başla!"
        self.streak_label.text = streak_text
        
        # Progress bar güncelle
        progress_data = self.stats_manager.get_daily_progress()
        self.progress_bar.value = progress_data["pomodoros"]
        
        # Hedef label güncelle
        goal = self.stats_manager.stats.get("daily_goal_pomodoros", 4)
        self.goal_label.text = f"Hedef: {today['pomodoros']}/{goal} Pomodoro (%{progress_data['pomodoros']:.0f})"
    
    def toggle_auto_cycle(self, instance):
        """Otomatik Pomodoro döngüsünü aç/kapat"""
        self.auto_cycle_enabled = not self.auto_cycle_enabled
        if self.auto_cycle_enabled:
            self.auto_cycle_button.text = "🔄 Oto Döngü: ON"
            self.auto_cycle_button.background_color = (0.2, 0.8, 0.2, 1)
            self.cycle_count = 0  # Döngüyü başa al
            print("✓ Otomatik Pomodoro döngüsü AÇIK (25-5-25-5-25-5-25-30)")
        else:
            self.auto_cycle_button.text = "🔄 Oto Döngü: OFF"
            self.auto_cycle_button.background_color = (0.5, 0.5, 0.5, 1)
            print("✗ Otomatik Pomodoro döngüsü KAPALI")

# ---------------- MOLA TİMER SEKMESİ ----------------
class BreakTimerTab(BaseTimer):
    def __init__(self, settings_manager, stats_manager, telegram_notifier=None, **kwargs):
        super(BreakTimerTab, self).__init__(settings_manager, stats_manager, telegram_notifier, **kwargs)
        
        # Timer label
        self.timer_label = Label(
            text="00:00", 
            font_size=self.settings_manager.settings.get("font_size", 100),
            size_hint=(1, 0.6),
            color=(0.2, 0.6, 1, 1)
        )
        self.add_widget(self.timer_label)

        # Bilgi label
        info_label = Label(
            text="☕ Mola zamanı! Dinlenin, su için, egzersiz yapın.",
            font_size=16,
            size_hint=(1, 0.1)
        )
        self.add_widget(info_label)

        # Hızlı mola seçenekleri
        break_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=10, padding=10)
        
        breaks = [
            ("5 dk\nKısa", 5),
            ("15 dk\nOrta", 15),
            ("30 dk\nUzun", 30)
        ]
        
        for text, duration in breaks:
            btn = Button(text=text, font_size=18, background_color=(0.2, 0.6, 1, 1))
            btn.bind(on_press=lambda instance, d=duration: self.start_break(d))
            break_layout.add_widget(btn)
        
        self.add_widget(break_layout)

        # Kontrol butonları
        control_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.15), spacing=10, padding=5)
        self.pause_button = Button(text="⏸ Duraklat", font_size=18)
        self.reset_button = Button(text="🔄 Sıfırla", font_size=18)
        control_layout.add_widget(self.pause_button)
        control_layout.add_widget(self.reset_button)
        self.add_widget(control_layout)

        self.pause_button.bind(on_press=lambda x: self.pause_timer())
        self.reset_button.bind(on_press=lambda x: self.reset_timer())

    def start_break(self, minutes):
        self.start_timer(minutes, "break", f"{minutes} dakikalık mola")

    def update_timer_display(self):
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        self.timer_label.text = f"{minutes:02d}:{seconds:02d}"

# ---------------- DASHBOARD SEKMESİ ----------------
class DashboardTab(BoxLayout):
    def __init__(self, stats_manager, level_system=None, productivity_analyzer=None, quest_manager=None, **kwargs):
        super(DashboardTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.stats_manager = stats_manager
        self.level_system = level_system
        self.productivity_analyzer = productivity_analyzer
        self.quest_manager = quest_manager
        self.padding = 15
        self.spacing = 15
        
        # Başlık
        title = Label(text="🏠 Dashboard - Genel Bakış", font_size=28, size_hint=(1, 0.08), bold=True)
        self.add_widget(title)
        
        # Verimlilik Skoru Kartı (yeni!)
        if productivity_analyzer:
            score = productivity_analyzer.calculate_daily_score()
            score_card = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), padding=15, spacing=10)
            score_card.add_widget(Label(text="📊 Verimlilik Skoru:", font_size=20, bold=True, size_hint=(0.4, 1)))
            score_progress = ProgressBar(max=100, value=score, size_hint=(0.4, 1))
            score_label = Label(text=f"{score}/100", font_size=24, bold=True, size_hint=(0.2, 1))
            score_card.add_widget(score_progress)
            score_card.add_widget(score_label)
            self.add_widget(score_card)
        
        # Quest Tamamlama Kartı (yeni!)
        if quest_manager:
            quest_completion = quest_manager.get_completion_percentage()
            quest_card = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), padding=15, spacing=10)
            quest_card.add_widget(Label(text="🎯 Günlük Görevler:", font_size=20, bold=True, size_hint=(0.4, 1)))
            quest_progress = ProgressBar(max=100, value=quest_completion, size_hint=(0.4, 1))
            quest_label = Label(text=f"%{quest_completion} Tamamlandı", font_size=18, bold=True, size_hint=(0.2, 1))
            quest_card.add_widget(quest_progress)
            quest_card.add_widget(quest_label)
            self.add_widget(quest_card)
        
        # Level Kartı
        if level_system:
            level_card = BoxLayout(orientation="vertical", size_hint=(1, 0.12), padding=15, spacing=5)
            level_card.add_widget(Label(
                text=f"🎮 Level {level_system.get_level()} - {level_system.get_title()}", 
                font_size=20, 
                bold=True,
                size_hint=(1, 0.4)
            ))
            
            xp_box = BoxLayout(orientation="horizontal", spacing=10, size_hint=(1, 0.6))
            xp_progress = ProgressBar(max=100, value=level_system.get_xp_percentage(), size_hint=(0.7, 1))
            xp_label = Label(
                text=f"⭐ {level_system.get_xp()}/{level_system.get_xp_for_next_level(level_system.get_level())} XP ({level_system.get_xp_percentage()}%)",
                font_size=14,
                size_hint=(0.3, 1)
            )
            xp_box.add_widget(xp_progress)
            xp_box.add_widget(xp_label)
            level_card.add_widget(xp_box)
            self.add_widget(level_card)
        
        # Üst kart - Bugünkü özet
        today_card = BoxLayout(orientation="vertical", size_hint=(1, 0.2), padding=15, spacing=5)
        today = self.stats_manager.get_today_stats()
        streak = self.stats_manager.get_streak()
        progress = self.stats_manager.get_daily_progress()
        
        today_card.add_widget(Label(text="📅 BUGÜN", font_size=20, bold=True, size_hint=(1, 0.2)))
        
        stats_row = BoxLayout(orientation="horizontal", spacing=20, size_hint=(1, 0.3))
        stats_row.add_widget(Label(text=f"⏱️ {today['minutes']} dk", font_size=24, bold=True))
        stats_row.add_widget(Label(text=f"🎯 {today['pomodoros']} Pomodoro", font_size=24, bold=True))
        if streak > 0:
            stats_row.add_widget(Label(text=f"🔥 {streak} gün seri", font_size=24, bold=True))
        today_card.add_widget(stats_row)
        
        # Progress barlar
        progress_box = BoxLayout(orientation="vertical", spacing=5, size_hint=(1, 0.5))
        
        min_label = Label(text=f"Dakika Hedefi: {progress['minutes']:.0f}%", size_hint=(1, 0.3))
        progress_box.add_widget(min_label)
        min_bar = ProgressBar(max=100, value=progress['minutes'], size_hint=(1, 0.3))
        progress_box.add_widget(min_bar)
        
        pom_label = Label(text=f"Pomodoro Hedefi: {progress['pomodoros']:.0f}%", size_hint=(1, 0.3))
        progress_box.add_widget(pom_label)
        pom_bar = ProgressBar(max=100, value=progress['pomodoros'], size_hint=(1, 0.3))
        progress_box.add_widget(pom_bar)
        
        today_card.add_widget(progress_box)
        self.add_widget(today_card)
        
        # Haftalık Grafik
        graph_label = Label(text="📊 SON 7 GÜN", font_size=20, bold=True, size_hint=(1, 0.08))
        self.add_widget(graph_label)
        
        # Grafik resmi için yer tutucu
        self.graph_image = Image(size_hint=(1, 0.45))
        self.add_widget(self.graph_image)
        self.update_weekly_graph()
        
        # Hızlı İstatistikler
        quick_stats = GridLayout(cols=3, spacing=10, size_hint=(1, 0.12))
        
        week = self.stats_manager.get_week_stats()
        month = self.stats_manager.get_month_stats()
        
        quick_stats.add_widget(self.create_mini_card("📆 7 Gün", f"{week['minutes']} dk"))
        quick_stats.add_widget(self.create_mini_card("📈 30 Gün", f"{month['minutes']} dk"))
        quick_stats.add_widget(self.create_mini_card("🏆 Toplam", f"{self.stats_manager.stats['total_pomodoros']} Pom"))
        
        self.add_widget(quick_stats)
    
    def create_mini_card(self, title, value):
        card = BoxLayout(orientation="vertical", padding=5)
        card.add_widget(Label(text=title, font_size=14))
        card.add_widget(Label(text=value, font_size=18, bold=True))
        return card
    
    def update_weekly_graph(self):
        """Haftalık grafiği oluştur ve göster"""
        try:
            weekly_data = self.stats_manager.get_weekly_data()
            days = [d['day'] for d in weekly_data]
            minutes = [d['minutes'] for d in weekly_data]
            
            # Matplotlib grafiği oluştur
            plt.figure(figsize=(8, 4), facecolor='#2E2E2E')
            ax = plt.gca()
            ax.set_facecolor('#2E2E2E')
            
            # Bar chart
            bars = plt.bar(days, minutes, color='#4CAF50', edgecolor='white', linewidth=1.5)
            
            # Her barın üstüne değer yaz
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    plt.text(bar.get_x() + bar.get_width()/2., height,
                            f'{int(height)}',
                            ha='center', va='bottom', color='white', fontsize=10, fontweight='bold')
            
            plt.xlabel('Gün', color='white', fontsize=12)
            plt.ylabel('Dakika', color='white', fontsize=12)
            plt.title('Son 7 Günün Çalışma Süresi', color='white', fontsize=14, fontweight='bold')
            plt.xticks(color='white')
            plt.yticks(color='white')
            ax.spines['bottom'].set_color('white')
            ax.spines['left'].set_color('white')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.tight_layout()
            
            # Grafiği byte stream'e kaydet
            buf = BytesIO()
            plt.savefig(buf, format='png', facecolor='#2E2E2E', dpi=100)
            buf.seek(0)
            plt.close()
            
            # Geçici dosyaya kaydet
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
                tmp.write(buf.read())
                tmp_path = tmp.name
            
            # Image widget'a yükle
            self.graph_image.source = tmp_path
            self.graph_image.reload()
            
        except Exception as e:
            print(f"Grafik oluşturulurken hata: {e}")

# ---------------- ROZETLER SEKMESİ ----------------
class AchievementsTab(BoxLayout):
    def __init__(self, stats_manager, **kwargs):
        super(AchievementsTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.stats_manager = stats_manager
        self.padding = 15
        self.spacing = 10
        
        # Başlık
        title = Label(text="🏆 Başarı Rozetleri", font_size=28, size_hint=(1, 0.1), bold=True)
        self.add_widget(title)
        
        # Rozetler listesi
        scroll = ScrollView(size_hint=(1, 0.9))
        self.achievements_list = GridLayout(cols=1, size_hint_y=None, spacing=10, padding=10)
        self.achievements_list.bind(minimum_height=self.achievements_list.setter('height'))
        scroll.add_widget(self.achievements_list)
        self.add_widget(scroll)
        
        self.load_achievements()
    
    def load_achievements(self):
        """Rozetleri yükle ve göster"""
        self.achievements_list.clear_widgets()
        achievements = self.stats_manager.get_achievements()
        
        if not achievements:
            no_badge = Label(
                text="Henüz rozet kazanmadınız.\nİlk Pomodoro'nuzu tamamlayın!",
                font_size=18,
                size_hint_y=None,
                height=100
            )
            self.achievements_list.add_widget(no_badge)
        else:
            for achievement in achievements:
                badge_card = Card(
                    orientation="horizontal",
                    size_hint_y=None,
                    height=100,
                    padding=15,
                    spacing=15
                )
                
                # İkon
                icon_label = Label(
                    text=achievement['icon'],
                    font_size=48,
                    size_hint_x=0.2
                )
                badge_card.add_widget(icon_label)
                
                # Bilgi
                info_box = BoxLayout(orientation="vertical", size_hint_x=0.8)
                name_label = Label(
                    text=achievement['name'],
                    font_size=20,
                    bold=True,
                    halign='left',
                    size_hint_y=0.5
                )
                name_label.bind(size=name_label.setter('text_size'))
                info_box.add_widget(name_label)
                
                desc_label = Label(
                    text=achievement['desc'],
                    font_size=14,
                    halign='left',
                    size_hint_y=0.5
                )
                desc_label.bind(size=desc_label.setter('text_size'))
                info_box.add_widget(desc_label)
                
                badge_card.add_widget(info_box)
                self.achievements_list.add_widget(badge_card)

# ---------------- İSTATİSTİK SEKMESİ ----------------
class StatisticsTab(BoxLayout):
    def __init__(self, stats_manager, **kwargs):
        super(StatisticsTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.stats_manager = stats_manager
        
        # Başlık
        self.add_widget(Label(text="📊 Çalışma İstatistikleri", font_size=24, size_hint=(1, 0.1), bold=True))

        # İstatistik kartları
        stats_grid = GridLayout(cols=2, spacing=10, padding=10, size_hint=(1, 0.4))
        
        # Bugün
        today = self.stats_manager.get_today_stats()
        today_card = self.create_stat_card("📅 Bugün", f"{today['minutes']} dk\n{today['pomodoros']} Pomodoro")
        stats_grid.add_widget(today_card)
        
        # Bu Hafta
        week = self.stats_manager.get_week_stats()
        week_card = self.create_stat_card("📆 Bu Hafta (7 gün)", f"{week['minutes']} dk\n{week['pomodoros']} Pomodoro")
        stats_grid.add_widget(week_card)
        
        # Bu Ay
        month = self.stats_manager.get_month_stats()
        month_card = self.create_stat_card("📈 Bu Ay (30 gün)", f"{month['minutes']} dk\n{month['pomodoros']} Pomodoro")
        stats_grid.add_widget(month_card)
        
        # Toplam
        total_card = self.create_stat_card("🏆 Toplam", f"{self.stats_manager.stats['total_minutes']} dk\n{self.stats_manager.stats['total_pomodoros']} Pomodoro")
        stats_grid.add_widget(total_card)
        
        self.add_widget(stats_grid)

        # Son aktiviteler
        self.add_widget(Label(text="📝 Son Çalışmalar", font_size=18, size_hint=(1, 0.08), bold=True))
        
        scroll = ScrollView(size_hint=(1, 0.42))
        self.activity_list = BoxLayout(orientation="vertical", size_hint_y=None, spacing=5, padding=5)
        self.activity_list.bind(minimum_height=self.activity_list.setter('height'))
        scroll.add_widget(self.activity_list)
        self.add_widget(scroll)
        
        self.load_recent_activities()

    def create_stat_card(self, title, value):
        card = Card(orientation="vertical", padding=10)
        card.add_widget(Label(text=title, font_size=16, bold=True))
        card.add_widget(Label(text=value, font_size=20))
        return card

    def load_recent_activities(self):
        self.activity_list.clear_widgets()
        recent_sessions = self.stats_manager.stats["sessions"][-10:]  # Son 10 oturum
        recent_sessions.reverse()
        
        for session in recent_sessions:
            try:
                date_obj = datetime.fromisoformat(session["date"])
                date_str = date_obj.strftime("%d.%m %H:%M")
            except:
                date_str = "Bilinmeyen tarih"
            
            icon = "🎯" if session["type"] == "study" else "☕"
            text = f"{icon} {date_str} - {session['duration']}dk"
            if session.get("note"):
                text += f" - {session['note']}"
            
            lbl = Label(text=text, font_size=14, size_hint_y=None, height=30, halign="left")
            lbl.bind(size=lbl.setter('text_size'))
            self.activity_list.add_widget(lbl)

# ---------------- GÖREV YÖNETİMİ SEKMESİ ----------------
class TasksTab(BoxLayout):
    def __init__(self, task_manager, **kwargs):
        super(TasksTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.task_manager = task_manager
        
        # Başlık
        self.add_widget(Label(text="✅ Yapılacaklar Listesi", font_size=24, size_hint=(1, 0.1), bold=True))

        # Yeni görev ekleme
        add_layout = BoxLayout(orientation="horizontal", size_hint=(1, 0.1), spacing=5, padding=5)
        self.task_input = TextInput(
            text="",
            multiline=False,
            hint_text="Yeni görev ekle...",
            font_size=16
        )
        add_layout.add_widget(self.task_input)
        add_button = Button(text="➕ Ekle", font_size=16, size_hint=(0.25, 1))
        add_button.bind(on_press=self.add_task)
        add_layout.add_widget(add_button)
        self.add_widget(add_layout)

        # Görev listesi
        scroll = ScrollView(size_hint=(1, 0.8))
        self.task_list = BoxLayout(orientation="vertical", size_hint_y=None, spacing=5, padding=5)
        self.task_list.bind(minimum_height=self.task_list.setter('height'))
        scroll.add_widget(self.task_list)
        self.add_widget(scroll)
        
        self.load_tasks()

    def add_task(self, instance):
        task_text = self.task_input.text.strip()
        if task_text:
            self.task_manager.add_task(task_text)
            self.task_input.text = ""
            self.load_tasks()

    def load_tasks(self):
        self.task_list.clear_widgets()
        
        for i, task in enumerate(self.task_manager.tasks):
            task_layout = BoxLayout(orientation="horizontal", size_hint_y=None, height=40, spacing=5)
            
            # Checkbox
            check = CheckBox(active=task["completed"], size_hint=(0.1, 1))
            check.bind(active=lambda instance, value, idx=i: self.toggle_task(idx))
            task_layout.add_widget(check)
            
            # Görev metni
            task_text = task["text"]
            if task["completed"]:
                task_text = f"[s]{task_text}[/s]"
            lbl = Label(text=task_text, font_size=16, size_hint=(0.75, 1), halign="left", markup=True)
            lbl.bind(size=lbl.setter('text_size'))
            task_layout.add_widget(lbl)
            
            # Sil butonu
            del_btn = Button(text="🗑", font_size=16, size_hint=(0.15, 1), background_color=(1, 0.3, 0.3, 1))
            del_btn.bind(on_press=lambda instance, idx=i: self.delete_task(idx))
            task_layout.add_widget(del_btn)
            
            self.task_list.add_widget(task_layout)

    def toggle_task(self, index):
        self.task_manager.toggle_task(index)
        self.load_tasks()

    def delete_task(self, index):
        self.task_manager.remove_task(index)
        self.load_tasks()

# ---------------- AYARLAR SEKMESİ ----------------
class SettingsTab(BoxLayout):
    def __init__(self, settings_manager, app_reference, **kwargs):
        super(SettingsTab, self).__init__(**kwargs)
        self.orientation = "vertical"
        self.settings_manager = settings_manager
        self.app_reference = app_reference
        
        scroll = ScrollView(size_hint=(1, 1))
        content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=10, padding=10)
        content.bind(minimum_height=content.setter('height'))

        # Başlık
        content.add_widget(Label(text="⚙️ Ayarlar", font_size=24, size_hint_y=None, height=40, bold=True))
        
        content.add_widget(Label(text="", size_hint_y=None, height=20))  # Spacer
        
        # ========== NORMAL AYARLAR ==========

        # Font boyutu
        content.add_widget(Label(text="Sayı Boyutu:", font_size=18, size_hint_y=None, height=30))
        self.font_slider = Slider(
            min=50, max=200,
            value=self.settings_manager.settings.get("font_size", 120),
            size_hint_y=None, height=40
        )
        self.font_slider.bind(value=self.on_font_slider_value)
        content.add_widget(self.font_slider)

        # Dark mode
        dark_layout = self.create_checkbox_setting(
            "🌙 Dark Mode",
            "dark_mode",
            False
        )
        content.add_widget(dark_layout)

        # Her zaman üstte
        ontop_layout = self.create_checkbox_setting(
            "📌 Her Zaman Üstte",
            "always_on_top",
            False
        )
        content.add_widget(ontop_layout)

        # Tik-tak sesi
        tick_layout = self.create_checkbox_setting(
            "⏰ Son 10 Saniye Uyarı Sesi",
            "enable_tick_sound",
            True
        )
        content.add_widget(tick_layout)

        # Bildirimler
        notif_layout = self.create_checkbox_setting(
            "🔔 Masaüstü Bildirimleri",
            "notification_enabled",
            True
        )
        content.add_widget(notif_layout)

        # Ses seviyesi
        content.add_widget(Label(text="🔊 Ses Seviyesi:", font_size=18, size_hint_y=None, height=30))
        self.volume_slider = Slider(
            min=0, max=1,
            value=self.settings_manager.settings.get("sound_volume", 1.0),
            size_hint_y=None, height=40
        )
        content.add_widget(self.volume_slider)

        # Kaydet butonu
        save_button = Button(
            text="💾 Ayarları Kaydet",
            font_size=20,
            size_hint_y=None,
            height=50,
            background_color=(0.2, 0.8, 0.2, 1)
        )
        save_button.bind(on_press=self.save_settings)
        content.add_widget(save_button)

        scroll.add_widget(content)
        self.add_widget(scroll)

    def create_checkbox_setting(self, label_text, setting_key, default_value):
        layout = BoxLayout(orientation="horizontal", size_hint_y=None, height=40, spacing=10)
        checkbox = CheckBox(
            active=self.settings_manager.settings.get(setting_key, default_value),
            size_hint=(0.2, 1)
        )
        setattr(self, f"{setting_key}_checkbox", checkbox)
        layout.add_widget(checkbox)
        layout.add_widget(Label(text=label_text, font_size=18, halign="left"))
        return layout

    def on_font_slider_value(self, instance, value):
        self.settings_manager.settings["font_size"] = int(value)
        # Tüm timer'ları güncelle
        if hasattr(self.app_reference, 'study_timer'):
            self.app_reference.study_timer.update_timer_display()

    def save_settings(self, instance):
        # Tüm ayarları kaydet
        self.settings_manager.update_setting("font_size", int(self.font_slider.value))
        self.settings_manager.update_setting("dark_mode", self.dark_mode_checkbox.active)
        self.settings_manager.update_setting("always_on_top", self.always_on_top_checkbox.active)
        self.settings_manager.update_setting("enable_tick_sound", self.enable_tick_sound_checkbox.active)
        self.settings_manager.update_setting("notification_enabled", self.notification_enabled_checkbox.active)
        self.settings_manager.update_setting("sound_volume", self.volume_slider.value)
        
        # Dark mode uygula
        if hasattr(self.app_reference, 'study_timer'):
            self.app_reference.study_timer.apply_dark_mode()
        
        # Her zaman üstte
        Window.always_on_top = self.always_on_top_checkbox.active
        
        popup = Popup(
            title="✅ Başarılı",
            content=Label(text="Ayarlar kaydedildi!"),
            size_hint=(0.5, 0.3)
        )
        popup.open()
    
    def show_popup(self, title, message):
        """Basit popup göster"""
        popup = Popup(
            title=title,
            content=Label(text=message, halign="left", valign="top"),
            size_hint=(0.7, 0.5)
        )
        popup.content.bind(size=popup.content.setter('text_size'))
        popup.open()

# ---------------- MODERN UI COMPONENTS ----------------
# Global Theme Manager
theme_manager = ThemeManager()

class Card(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.padding = [20, 20, 20, 20]
        self.spacing = 15
        self.background_color = theme_manager.get_colors()["surface"]
        with self.canvas.before:
            Color(*self.background_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[20])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

class StyledButton(ButtonBehavior, Label):
    def __init__(self, bg_color=None, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color if bg_color else theme_manager.get_colors()["primary"]
        self.font_size = 18
        self.bold = True
        self.color = theme_manager.get_colors()["text"]
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size
        
    def on_press(self):
        self.canvas.before.clear()
        with self.canvas.before:
            c = self.bg_color
            Color(c[0]*0.8, c[1]*0.8, c[2]*0.8, 1)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])

    def on_release(self):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])

class ModernTextInput(TextInput):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_active = ''
        self.background_color = theme_manager.get_colors()["input_bg"]
        self.foreground_color = theme_manager.get_colors()["text"]
        self.cursor_color = theme_manager.get_colors()["primary"]
        self.padding = [15, 15, 15, 15]
        self.font_size = 16
        self.hint_text_color = theme_manager.get_colors()["text_secondary"]

# ---------------- ANA UYGULAMA ----------------
class PomodoroApp(App):
    def build(self):
        self.title = "Geri Sayım Aracı"
        try:
            if os.path.exists("ikon.ico"):
                self.icon = "ikon.ico"
        except:
            pass
        
        # Managers
        self.settings_manager = SettingsManager()
        self.stats_manager = StatisticsManager()
        self.task_manager = TaskManager()
        
        # Theme
        if self.settings_manager.settings.get("dark_mode", False):
            theme_manager.current_theme = "dark"
        else:
            theme_manager.current_theme = "light"
            
        # Main Layout
        root = BoxLayout(orientation='vertical')
        
        # Tabs
        self.tabs = TabbedPanel(do_default_tab=False)
        
        # Timer Tab
        self.timer_tab = TabbedPanelItem(text='⏱️ Sayaç')
        self.study_timer = UnifiedTimerTab(
            self.settings_manager, 
            self.stats_manager
        )
        self.timer_tab.content = self.study_timer
        self.tabs.add_widget(self.timer_tab)
        
        # Tasks Tab
        self.tasks_tab = TabbedPanelItem(text='✅ Görevler')
        self.tasks_tab.content = TasksTab(self.task_manager)
        self.tabs.add_widget(self.tasks_tab)
        
        # Stats Tab
        self.stats_tab = TabbedPanelItem(text='📊 İstatistik')
        self.stats_tab.content = StatisticsTab(self.stats_manager)
        self.tabs.add_widget(self.stats_tab)
        
        # Achievements Tab
        self.achievements_tab = TabbedPanelItem(text='🏆 Rozetler')
        self.achievements_tab.content = AchievementsTab(self.stats_manager)
        self.tabs.add_widget(self.achievements_tab)
        
        # Settings Tab
        self.settings_tab = TabbedPanelItem(text='⚙️ Ayarlar')
        self.settings_tab.content = SettingsTab(self.settings_manager, self)
        self.tabs.add_widget(self.settings_tab)
        
        root.add_widget(self.tabs)
        
        return root

if __name__ == '__main__':
    PomodoroApp().run()
