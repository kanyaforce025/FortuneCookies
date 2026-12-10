import sys
import os
import json
import csv
import math
import wave
import struct
import random
import tempfile
import threading
import winsound
from datetime import datetime
from PyQt5.QtCore import Qt, QLocale, QTimer, QTime, QPointF, QPoint, QEvent
from PyQt5.QtGui import QFont, QKeySequence, QPixmap, QPainter, QColor, QPolygon
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QListWidget,
    QMessageBox,
    QFileDialog,
    QFrame,
    QStackedWidget,
    QShortcut,
    QComboBox,
    QTimeEdit,
)

# บังคับใช้เลขอารบิก (0-9) ทั่วทั้งโปรแกรม
QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates))

# นำเข้าไฟล์ Logic ของเพื่อนทั้ง 2 คน
from StopWatch import StopwatchLogic
from extra_logic import CountdownLogic, WeatherLogic

# อ้างอิงตำแหน่งไฟล์จากโฟลเดอร์เดียวกับ main.py เสมอ
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BEST_TIME_FILE = os.path.join(BASE_DIR, "best_time.json")
CUSTOM_CHRISTMAS_WAV = os.path.join(BASE_DIR, "mistletoe.wav")
FORTUNE_IMAGES_DIR = os.path.join(BASE_DIR, "fortune_images")

FORTUNES = [
    "🌟 วันนี้โค้ดจะรันผ่านตั้งแต่ครั้งแรกโดยไม่มี Error!",
    "🍀 โชคดีกำลังเข้ามา ลองเสี่ยงทายหยุดเวลาให้ตรงเลขสวยดูสิ",
    "🎁 ของขวัญชิ้นใหญ่รออยู่ปลายทาง อย่าเพิ่งยอมแพ้!",
    "❄️ พักสายตาสัก 5 นาที แล้วไอเดียดี ๆ จะแล่นเข้ามา",
    "🔥 พลังงานเต็มเปี่ยม เหมาะกับการเคลียร์งานค้างให้จบในวันนี้",
    "✨ มีข่าวดีเรื่องการเรียนหรือโปรเจกต์รอคุณอยู่เร็ว ๆ นี้",
    "🍪 คุกกี้ทำนายว่า: ความพยายามที่คุณทำอยู่กำลังจะออกดอกออกผล!",
    "💖 ส่งความรักและกำลังใจให้คนเก่ง วันนี้คุณทำได้ดีมากแล้ว!",
    "🌈 เหนื่อยนักก็พักกอดกันก่อน แล้วค่อยลุยต่อนะ!",
    "💸 เงินทองและโชคลาภกำลังเดินทางมาหาคุณในเร็ว ๆ นี้!",
    "🌻 คุณเก่งกว่าที่ตัวเองคิดเยอะเลย ภูมิใจในทุกก้าวที่เดินมานะ",
    "🐱 น้องแมวส่งพลังใจให้! ขอให้วันนี้มีแต่เรื่องน่ารัก ๆ เข้ามา",
    "🎯 สิ่งที่ตั้งใจและทุ่มเทไว้ กำลังจะสำเร็จอย่างสวยงามเกินคาด",
    "☀️ ทุกเช้าคือโอกาสใหม่ วันนี้จะเป็นวันที่สดใสของคุณแน่นอน",
    "🎉 เตรียมฉลองได้เลย ความสำเร็จเล็ก ๆ กำลังพาไปสู่ความสำเร็จใหญ่",
    "💫 รอยยิ้มของคุณทำให้โลกใบนี้สดใสขึ้น ยิ้มเยอะ ๆ นะวันนี้",
    "🚀 อุปสรรคที่เจอตอนนี้ แค่ทางผ่านที่จะทำให้คุณเก่งขึ้นกว่าเดิม",
    "🍵 พักจิบน้ำเย็น ๆ หายใจลึก ๆ แล้วทุกอย่างจะราบรื่นขึ้นเอง",
    "📚 ความรู้และทักษะที่สะสมมา จะช่วยให้คุณผ่านทุกโจทย์ไปได้สบาย",
    "💌 กำลังจะมีคนใจดีหรือข้อความดี ๆ เข้ามาเติมพลังให้คุณ",
    "🌟 คุณสมควรได้รับความสุขและสิ่งดี ๆ ในทุก ๆ วัน",
    "🍀 จังหวะชีวิตกำลังเข้าข้าง คิดสิ่งใดก็ขอให้สมหวังดังใจ",
    "🎀 ความใจดีของคุณจะย้อนกลับมาหาคุณในรูปแบบของโชคดี",
    "🏆 ผลงานชิ้นนี้จะออกมาปังและได้รับคำชมอย่างแน่นอน!",
    "🧸 อย่ากดดันตัวเองมากเกินไป แค่ทำวันนี้ให้ดีที่สุดก็เก่งมากแล้ว",
    "✨ ปาฏิหาริย์เล็ก ๆ มักเกิดขึ้นกับคนที่ไม่ยอมแพ้เสมอ",
    "🌙 คืนนี้ขอให้หลับสนิท ฝันดี และตื่นมาพร้อมพลังเต็มร้อย",
    "🎈 เรื่องที่เคยกังวลใจกำลังจะคลี่คลายไปในทางที่ดีขึ้น",
    "🍓 ขอให้วันนี้เจอของอร่อยและเรื่องที่ทำให้หัวใจพองโต",
    "💎 คุณมีคุณค่าในแบบของตัวเอง ไม่ต้องเปรียบเทียบกับใครเลย",
    "🌊 ปล่อยวางเรื่องเครียด ๆ แล้วโฟกัสกับความสุขตรงหน้ากันเถอะ",
    "🎶 ขอให้ทั้งวันมีแต่จังหวะดี ๆ ราบรื่นเหมือนเปิดเพลงโปรดฟัง",
    "🐾 ก้าวทีละนิดก็ถึงเส้นชัยได้ ขอแค่ไม่หยุดเดิน",
    "🌻 ดอกไม้ยังรอเวลาบาน ความสำเร็จของคุณก็กำลังผลิบานเช่นกัน",
    "🎁 วันนี้จะมีเรื่องเซอร์ไพรส์เล็ก ๆ ที่ทำให้คุณยิ้มออกทั้งวัน!",
]

ALARM_SOUNDS = {
    "bell": "🔔 เสียงกริ่งมาตรฐาน (Classic Bell)",
    "fast_beep": "🚨 เสียงปลุกถี่ (Fast Beep)",
    "chime": "🎵 เสียงระฆังนุ่มนวล (Soft Chime)",
    "fanfare": "🎺 เสียงแตรปลุกพลัง (Morning Fanfare)",
    "christmas_bell": "🎅 เสียงกล่องดนตรีคริสต์มาส (ธีม Christmas)",
}

THEMES = {
    "christmas": {
        "name": "🎄 Christmas",
        "bg": "#0F3D2E",
        "card_bg": "#16523E",
        "text": "#FFF8E7",
        "subtext": "#F4D03F",
        "accent": "#C0392B",
        "btn_start": "#27AE60",
        "btn_stop": "#C0392B",
        "btn_reset": "#D4AC0D",
        "btn_sub": "#1E6B52",
        "tab_active": "#C0392B",
        "border": "#F4D03F",
    },
    "dark": {
        "name": "🌙 Dark Mode",
        "bg": "#121212",
        "card_bg": "#1E1E1E",
        "text": "#FFFFFF",
        "subtext": "#60A5FA",
        "accent": "#3B82F6",
        "btn_start": "#10B981",
        "btn_stop": "#EF4444",
        "btn_reset": "#F59E0B",
        "btn_sub": "#2C2C2C",
        "tab_active": "#2563EB",
        "border": "#333333",
    },
    "light": {
        "name": "☀️ Light Mode",
        "bg": "#F3F4F6",
        "card_bg": "#FFFFFF",
        "text": "#111827",
        "subtext": "#2563EB",
        "accent": "#2563EB",
        "btn_start": "#059669",
        "btn_stop": "#DC2626",
        "btn_reset": "#D97706",
        "btn_sub": "#E5E7EB",
        "tab_active": "#2563EB",
        "border": "#D1D5DB",
    },
}


class SnowfallOverlay(QWidget):
    def __init__(self, parent=None, flake_count=45):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.flakes = []
        w = parent.width() if parent else 820
        h = parent.height() if parent else 680
        for _ in range(flake_count):
            self.flakes.append({
                "x": random.uniform(0, w),
                "y": random.uniform(0, h),
                "r": random.uniform(2.0, 4.8),
                "speed_y": random.uniform(0.7, 2.0),
                "drift_x": random.uniform(-0.35, 0.35),
                "phase": random.uniform(0, math.tau),
                "alpha": random.randint(120, 220),
            })

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_snow)
        self.timer.start(35)

    def _update_snow(self):
        if not self.isVisible():
            return
        w = max(1, self.width())
        h = max(1, self.height())
        for f in self.flakes:
            f["phase"] += 0.04
            f["y"] += f["speed_y"]
            f["x"] += f["drift_x"] + math.sin(f["phase"]) * 0.35
            if f["y"] > h + 6:
                f["y"] = -6
                f["x"] = random.uniform(0, w)
            if f["x"] < -6:
                f["x"] = w + 6
            elif f["x"] > w + 6:
                f["x"] = -6
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        for f in self.flakes:
            painter.setBrush(QColor(255, 255, 255, f["alpha"]))
            painter.drawEllipse(QPointF(f["x"], f["y"]), f["r"], f["r"])


class FortuneCookiesApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎄 FortuneCookies Stopwatch & Timer")
        self.setMinimumSize(820, 720)

        self.theme_order = ["christmas", "dark", "light"]
        self.current_theme_idx = 0
        self.current_mode = "stopwatch"

        self.best_practices = []
        self.lap_records = []

        self.longest_ms = 0
        self.longest_time_str = "00:00:00.00"

        self.alarm_enabled = False
        self.alarm_time = QTime(7, 0)
        self.alarm_sound_key = "bell"
        self.last_triggered_minute = ""

        self.fortune_count = 0
        self.last_fortune_text = ""
        self.last_fortune_image = ""
        self.fortune_history = []

        self.stopwatch = StopwatchLogic(self)
        self.countdown = CountdownLogic(self)
        self.weather = WeatherLogic(self)

        self._init_ui()
        self._setup_shortcuts()
        self._connect_signals()
        self._setup_alarm_timer()

        self.snow_overlay = SnowfallOverlay(self.centralWidget())
        self.snow_overlay.setGeometry(self.centralWidget().rect())
        self.snow_overlay.raise_()

        self._load_longest_time()

        self.apply_theme("christmas")
        self._switch_mode("stopwatch")
        self.weather.fetch_weather()

    # ดักปุ่ม Spacebar ที่พิมพ์ในช่อง SpinBox/TimeEdit ให้สั่ง Start/Stop ได้ทันที
    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress and event.key() == Qt.Key_Space:
            self._handle_spacebar_shortcut()
            return True
        return super().eventFilter(obj, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "snow_overlay") and self.centralWidget():
            self.snow_overlay.setGeometry(self.centralWidget().rect())
            self.snow_overlay.raise_()

    # สร้างรูปลูกศรสามเหลี่ยมชี้ขึ้น (▲) และชี้ลง (▼) คมชัดตามสีธีม
    def _create_arrow_icons(self, color_hex: str):
        up_path = os.path.join(tempfile.gettempdir(), f"fc_up_{color_hex.strip('#')}.png")
        down_path = os.path.join(tempfile.gettempdir(), f"fc_down_{color_hex.strip('#')}.png")

        for path, is_up in [(up_path, True), (down_path, False)]:
            pix = QPixmap(20, 14)
            pix.fill(Qt.transparent)
            p = QPainter(pix)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(color_hex))
            if is_up:
                poly = QPolygon([QPoint(10, 2), QPoint(2, 12), QPoint(18, 12)])
            else:
                poly = QPolygon([QPoint(2, 2), QPoint(18, 2), QPoint(10, 12)])
            p.drawPolygon(poly)
            p.end()
            pix.save(path, "PNG")

        return up_path.replace("\\", "/"), down_path.replace("\\", "/")

    def _build_wav_file(self, notes, filename="fortunecookies_alert.wav"):
        sample_rate = 44100
        tmp_path = os.path.join(tempfile.gettempdir(), filename)

        with wave.open(tmp_path, "w") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)

            frames = bytearray()
            for freq, duration_sec in notes:
                num_samples = int(sample_rate * duration_sec)
                for i in range(num_samples):
                    if freq <= 0:
                        sample = 0
                    else:
                        t = i / sample_rate
                        attack = min(1.0, t / 0.015)
                        decay = math.exp(-3.2 * t)
                        envelope = attack * decay
                        val = (
                            0.70 * math.sin(2.0 * math.pi * freq * t)
                            + 0.22 * math.sin(2.0 * math.pi * (freq * 2) * t)
                            + 0.08 * math.sin(2.0 * math.pi * (freq * 3) * t)
                        )
                        sample = int(val * 32767 * 0.85 * envelope)
                    frames.extend(struct.pack("<h", sample))
            wav_file.writeframes(bytes(frames))

        return tmp_path

    def _stop_alert_sound(self):
        winsound.PlaySound(None, winsound.SND_PURGE)

    def _play_fortune_sparkle(self):
        def _sparkle_worker():
            try:
                sparkle_notes = [
                    (1046.50, 0.07),
                    (1318.51, 0.07),
                    (1567.98, 0.08),
                    (2093.00, 0.22),
                ]
                wav_path = self._build_wav_file(sparkle_notes, filename="fortunecookies_sparkle.wav")
                winsound.PlaySound(wav_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            except Exception:
                pass

        threading.Thread(target=_sparkle_worker, daemon=True).start()

    def _play_alert_sound(self, sound_key="bell", is_test=False, loop=False):
        use_christmas_song = (sound_key == "christmas_bell") or (
            self.theme_order[self.current_theme_idx] == "christmas" and not is_test
        )

        def _sound_worker():
            try:
                flags = winsound.SND_FILENAME | winsound.SND_ASYNC
                if loop:
                    flags |= winsound.SND_LOOP

                if use_christmas_song:
                    if os.path.exists(CUSTOM_CHRISTMAS_WAV):
                        winsound.PlaySound(CUSTOM_CHRISTMAS_WAV, flags)
                        return

                    festive_notes = [
                        (659.25, 0.24), (659.25, 0.24), (659.25, 0.48),
                        (659.25, 0.24), (659.25, 0.24), (659.25, 0.48),
                        (659.25, 0.24), (783.99, 0.24), (523.25, 0.34), (587.33, 0.16),
                        (659.25, 0.72), (0, 0.12),
                        (698.46, 0.24), (698.46, 0.24), (698.46, 0.34), (698.46, 0.16),
                        (698.46, 0.24), (659.25, 0.24), (659.25, 0.24), (659.25, 0.12), (659.25, 0.12),
                        (659.25, 0.24), (587.33, 0.24), (587.33, 0.24), (659.25, 0.24),
                        (587.33, 0.48), (783.99, 0.48), (0, 0.35),
                    ]
                    wav_path = self._build_wav_file(festive_notes)
                    winsound.PlaySound(wav_path, flags)
                else:
                    melodies = {
                        "bell": [(1046.5, 0.25), (1318.5, 0.45), (0, 0.1), (1046.5, 0.25), (1318.5, 0.5), (0, 0.3)],
                        "fast_beep": [(1400, 0.12), (0, 0.08)] * 5 + [(0, 0.25)],
                        "chime": [(523.25, 0.22), (659.25, 0.22), (783.99, 0.22), (1046.5, 0.55), (0, 0.3)],
                        "fanfare": [(523.25, 0.16), (659.25, 0.16), (783.99, 0.16), (1046.5, 0.45), (783.99, 0.18), (1046.5, 0.6), (0, 0.3)],
                    }
                    notes = melodies.get(sound_key, melodies["bell"])
                    wav_path = self._build_wav_file(notes)
                    winsound.PlaySound(wav_path, flags)
            except Exception:
                winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)

        threading.Thread(target=_sound_worker, daemon=True).start()

    def _format_hundredths(self, total_ms: int) -> str:
        if total_ms < 0:
            total_ms = 0
        hours = total_ms // 3_600_000
        minutes = (total_ms % 3_600_000) // 60_000
        seconds = (total_ms % 60_000) // 1_000
        hundredths = (total_ms % 1_000) // 10
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{hundredths:02d}"

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        self.main_layout = QVBoxLayout(central)
        self.main_layout.setSpacing(14)
        self.main_layout.setContentsMargins(18, 16, 18, 18)

        # 1. TOP BAR
        self.top_bar_card = QFrame()
        top_layout = QHBoxLayout(self.top_bar_card)
        top_layout.setContentsMargins(12, 8, 12, 8)
        top_layout.setSpacing(8)

        self.weather_label = QLabel("กำลังโหลดอากาศ...")
        self.weather_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.refresh_weather_btn = QPushButton("🔄")
        self.refresh_weather_btn.setFixedSize(30, 30)
        self.refresh_weather_btn.setToolTip("อัปเดตสภาพอากาศ")

        self.nav_sw_btn = QPushButton("⏱️ Stopwatch")
        self.nav_cd_btn = QPushButton("⏳ Countdown")
        self.nav_alarm_btn = QPushButton("⏰ Alarm: ปิด")
        self.nav_fortune_btn = QPushButton("🥠 Fortune")

        for btn in [self.nav_sw_btn, self.nav_cd_btn, self.nav_alarm_btn, self.nav_fortune_btn]:
            btn.setMinimumHeight(34)
            btn.setFont(QFont("Segoe UI", 9, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)

        self.nav_alarm_btn.setToolTip("เปิดหน้าตั้งนาฬิกาปลุก")
        self.nav_fortune_btn.setToolTip("เปิดหน้าสุ่มคุกกี้เสี่ยงทาย")

        self.theme_btn = QPushButton("🎄 Christmas")
        self.theme_btn.setMinimumHeight(34)
        self.theme_btn.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.theme_btn.setCursor(Qt.PointingHandCursor)

        top_layout.addWidget(self.weather_label)
        top_layout.addWidget(self.refresh_weather_btn)
        top_layout.addStretch()
        top_layout.addWidget(self.nav_sw_btn)
        top_layout.addWidget(self.nav_cd_btn)
        top_layout.addWidget(self.nav_alarm_btn)
        top_layout.addWidget(self.nav_fortune_btn)
        top_layout.addStretch()
        top_layout.addWidget(self.theme_btn)

        self.main_layout.addWidget(self.top_bar_card)

        # 2. STACKED PAGES
        self.pages = QStackedWidget()
        self.main_layout.addWidget(self.pages)

        # -----------------------------------------------------
        # หน้า 1 (index 0): STOPWATCH PAGE
        # -----------------------------------------------------
        sw_page = QWidget()
        sw_page_layout = QVBoxLayout(sw_page)
        sw_page_layout.setContentsMargins(0, 0, 0, 0)
        sw_page_layout.setSpacing(14)

        self.sw_card = QFrame()
        sw_layout = QVBoxLayout(self.sw_card)
        sw_layout.setSpacing(8)
        sw_layout.setContentsMargins(16, 14, 16, 14)

        self.sw_title = QLabel("🎅 STOPWATCH (จับเวลาเดินหน้า) 🎄")
        self.sw_title.setAlignment(Qt.AlignCenter)
        self.sw_title.setFont(QFont("Segoe UI", 13, QFont.Bold))

        self.longest_label = QLabel("🏆 Longest Time: 00:00:00.00")
        self.longest_label.setAlignment(Qt.AlignCenter)
        self.longest_label.setFont(QFont("Consolas", 12, QFont.Bold))

        self.sw_display = QLabel("00:00:00.00")
        self.sw_display.setAlignment(Qt.AlignCenter)
        self.sw_display.setFont(QFont("Consolas", 52, QFont.Bold))

        self.sw_hint = QLabel("⌨️ กดปุ่ม [Spacebar] บนคีย์บอร์ดเพื่อ Start / Stop ได้ทันที")
        self.sw_hint.setAlignment(Qt.AlignCenter)
        self.sw_hint.setFont(QFont("Segoe UI", 9))

        sw_btn_row = QHBoxLayout()
        sw_btn_row.setSpacing(10)
        self.sw_start_btn = QPushButton("▶ Start (Space)")
        self.sw_stop_btn = QPushButton("⏸ Stop (Space)")
        self.sw_lap_btn = QPushButton("🚩 Lap")
        self.sw_reset_btn = QPushButton("↺ Reset")

        for btn in [self.sw_start_btn, self.sw_stop_btn, self.sw_lap_btn, self.sw_reset_btn]:
            btn.setMinimumHeight(44)
            btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            sw_btn_row.addWidget(btn)

        sw_layout.addWidget(self.sw_title)
        sw_layout.addWidget(self.longest_label)
        sw_layout.addWidget(self.sw_display)
        sw_layout.addWidget(self.sw_hint)
        sw_layout.addLayout(sw_btn_row)
        sw_page_layout.addWidget(self.sw_card)

        records_split = QHBoxLayout()
        records_split.setSpacing(12)

        self.bp_card = QFrame()
        bp_layout = QVBoxLayout(self.bp_card)

        bp_header = QHBoxLayout()
        self.bp_title = QLabel("🏆 Best Practice (Stop)")
        self.bp_title.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.bp_export_btn = QPushButton("📥 Export CSV")
        self.bp_clear_btn = QPushButton("🗑️ ล้าง")
        for b in [self.bp_export_btn, self.bp_clear_btn]:
            b.setCursor(Qt.PointingHandCursor)

        bp_header.addWidget(self.bp_title)
        bp_header.addStretch()
        bp_header.addWidget(self.bp_export_btn)
        bp_header.addWidget(self.bp_clear_btn)

        self.bp_list = QListWidget()
        self.bp_list.setFont(QFont("Consolas", 10))

        bp_layout.addLayout(bp_header)
        bp_layout.addWidget(self.bp_list)

        self.lap_card = QFrame()
        lap_layout = QVBoxLayout(self.lap_card)

        lap_header = QHBoxLayout()
        self.lap_title = QLabel("🚩 ประวัติรอบ (Lap)")
        self.lap_title.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.lap_export_btn = QPushButton("📥 Export CSV")
        self.lap_clear_btn = QPushButton("🗑️ ล้าง")
        for b in [self.lap_export_btn, self.lap_clear_btn]:
            b.setCursor(Qt.PointingHandCursor)

        lap_header.addWidget(self.lap_title)
        lap_header.addStretch()
        lap_header.addWidget(self.lap_export_btn)
        lap_header.addWidget(self.lap_clear_btn)

        self.lap_list = QListWidget()
        self.lap_list.setFont(QFont("Consolas", 10))

        lap_layout.addLayout(lap_header)
        lap_layout.addWidget(self.lap_list)

        records_split.addWidget(self.bp_card)
        records_split.addWidget(self.lap_card)
        sw_page_layout.addLayout(records_split)

        self.pages.addWidget(sw_page)

        # -----------------------------------------------------
        # หน้า 2 (index 1): COUNTDOWN TIMER PAGE + โหมด POMODORO
        # -----------------------------------------------------
        cd_page = QWidget()
        cd_page_layout = QVBoxLayout(cd_page)
        cd_page_layout.setContentsMargins(0, 0, 0, 0)

        self.cd_card = QFrame()
        cd_layout = QVBoxLayout(self.cd_card)
        cd_layout.setSpacing(14)
        cd_layout.setContentsMargins(24, 24, 24, 24)

        self.cd_title = QLabel("🎁 COUNTDOWN TIMER (จับเวลาถอยหลัง) ❄️")
        self.cd_title.setAlignment(Qt.AlignCenter)
        self.cd_title.setFont(QFont("Segoe UI", 14, QFont.Bold))

        self.cd_display = QLabel("00:05:00")
        self.cd_display.setAlignment(Qt.AlignCenter)
        self.cd_display.setFont(QFont("Consolas", 56, QFont.Bold))

        self.cd_hint = QLabel("⌨️ กดปุ่ม [Spacebar] เพื่อ Start / Stop การนับถอยหลังได้เช่นกัน")
        self.cd_hint.setAlignment(Qt.AlignCenter)
        self.cd_hint.setFont(QFont("Segoe UI", 9))

        pomo_row = QHBoxLayout()
        pomo_row.setSpacing(10)
        self.pomo_focus_btn = QPushButton("🍅 โฟกัส 25 นาที")
        self.pomo_short_btn = QPushButton("☕ พักสั้น 5 นาที")
        self.pomo_long_btn = QPushButton("🛋️ พักยาว 15 นาที")

        for btn in [self.pomo_focus_btn, self.pomo_short_btn, self.pomo_long_btn]:
            btn.setMinimumHeight(38)
            btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            pomo_row.addWidget(btn)

        spin_row = QHBoxLayout()
        spin_row.setSpacing(10)
        arabic_locale = QLocale(QLocale.English, QLocale.UnitedStates)

        self.hour_spin = QSpinBox()
        self.hour_spin.setLocale(arabic_locale)
        self.hour_spin.setRange(0, 23)
        self.hour_spin.setSuffix(" ชม.")

        self.min_spin = QSpinBox()
        self.min_spin.setLocale(arabic_locale)
        self.min_spin.setRange(0, 59)
        self.min_spin.setValue(5)
        self.min_spin.setSuffix(" นาที")

        self.sec_spin = QSpinBox()
        self.sec_spin.setLocale(arabic_locale)
        self.sec_spin.setRange(0, 59)
        self.sec_spin.setSuffix(" วินาที")

        self.cd_set_btn = QPushButton("✔️ ตั้งเวลา")
        self.cd_set_btn.setCursor(Qt.PointingHandCursor)

        for w in [self.hour_spin, self.min_spin, self.sec_spin, self.cd_set_btn]:
            w.setMinimumHeight(42)
            w.setFont(QFont("Consolas", 11, QFont.Bold))
            spin_row.addWidget(w)

        for sp in [self.hour_spin, self.min_spin, self.sec_spin]:
            sp.installEventFilter(self)
            sp.lineEdit().installEventFilter(self)

        cd_btn_row = QHBoxLayout()
        cd_btn_row.setSpacing(12)
        self.cd_start_btn = QPushButton("▶ Start (Space)")
        self.cd_stop_btn = QPushButton("⏸ Stop (Space)")
        self.cd_reset_btn = QPushButton("↺ Reset")

        for btn in [self.cd_start_btn, self.cd_stop_btn, self.cd_reset_btn]:
            btn.setMinimumHeight(46)
            btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            cd_btn_row.addWidget(btn)

        cd_layout.addStretch()
        cd_layout.addWidget(self.cd_title)
        cd_layout.addWidget(self.cd_display)
        cd_layout.addWidget(self.cd_hint)
        cd_layout.addLayout(pomo_row)
        cd_layout.addLayout(spin_row)
        cd_layout.addLayout(cd_btn_row)
        cd_layout.addStretch()

        cd_page_layout.addWidget(self.cd_card)
        self.pages.addWidget(cd_page)

        # -----------------------------------------------------
        # หน้า 3 (index 2): ALARM CLOCK PAGE
        # -----------------------------------------------------
        alarm_page = QWidget()
        alarm_page_layout = QVBoxLayout(alarm_page)
        alarm_page_layout.setContentsMargins(0, 0, 0, 0)

        self.alarm_card = QFrame()
        alarm_layout = QVBoxLayout(self.alarm_card)
        alarm_layout.setSpacing(16)
        alarm_layout.setContentsMargins(36, 28, 36, 28)

        self.alarm_title = QLabel("⏰ ALARM CLOCK (ตั้งนาฬิกาปลุก) 🔔")
        self.alarm_title.setAlignment(Qt.AlignCenter)
        self.alarm_title.setFont(QFont("Segoe UI", 14, QFont.Bold))

        self.alarm_status_label = QLabel("สถานะ: ปิดการปลุกอยู่")
        self.alarm_status_label.setAlignment(Qt.AlignCenter)
        self.alarm_status_label.setFont(QFont("Segoe UI", 12, QFont.Bold))

        time_box_row = QHBoxLayout()
        time_box_row.addStretch()
        self.alarm_time_edit = QTimeEdit()
        self.alarm_time_edit.setLocale(arabic_locale)
        self.alarm_time_edit.setDisplayFormat("HH:mm")
        self.alarm_time_edit.setTime(self.alarm_time)
        self.alarm_time_edit.setAlignment(Qt.AlignCenter)
        self.alarm_time_edit.setFont(QFont("Consolas", 42, QFont.Bold))
        self.alarm_time_edit.setMinimumSize(320, 82)
        self.alarm_time_edit.installEventFilter(self)
        time_box_row.addWidget(self.alarm_time_edit)
        time_box_row.addStretch()

        sound_row = QHBoxLayout()
        sound_row.setSpacing(10)
        lbl_sound = QLabel("🎵 เสียงปลุก:")
        lbl_sound.setFont(QFont("Segoe UI", 11, QFont.Bold))

        self.alarm_sound_combo = QComboBox()
        self.alarm_sound_combo.setMinimumHeight(40)
        self.alarm_sound_combo.setFont(QFont("Segoe UI", 10))
        for key, label in ALARM_SOUNDS.items():
            self.alarm_sound_combo.addItem(label, key)

        self.alarm_test_btn = QPushButton("🔊 ทดสอบเสียง")
        self.alarm_test_btn.setMinimumHeight(40)
        self.alarm_test_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.alarm_test_btn.setCursor(Qt.PointingHandCursor)

        sound_row.addWidget(lbl_sound)
        sound_row.addWidget(self.alarm_sound_combo, 1)
        sound_row.addWidget(self.alarm_test_btn)

        self.alarm_note_lbl = QLabel("🎅 หมายเหตุ: หากเปิดธีม Christmas เสียงปลุกจริงจะเป็นเสียงกล่องดนตรีคริสต์มาสอัตโนมัติ!")
        self.alarm_note_lbl.setAlignment(Qt.AlignCenter)
        self.alarm_note_lbl.setFont(QFont("Segoe UI", 9))

        alarm_btn_row = QHBoxLayout()
        alarm_btn_row.setSpacing(14)
        self.alarm_enable_btn = QPushButton("✅ เปิดใช้งานนาฬิกาปลุก")
        self.alarm_disable_btn = QPushButton("🔕 ปิดการปลุก")

        for btn in [self.alarm_enable_btn, self.alarm_disable_btn]:
            btn.setMinimumHeight(46)
            btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            alarm_btn_row.addWidget(btn)

        alarm_layout.addStretch()
        alarm_layout.addWidget(self.alarm_title)
        alarm_layout.addWidget(self.alarm_status_label)
        alarm_layout.addLayout(time_box_row)
        alarm_layout.addLayout(sound_row)
        alarm_layout.addWidget(self.alarm_note_lbl)
        alarm_layout.addLayout(alarm_btn_row)
        alarm_layout.addStretch()

        alarm_page_layout.addWidget(self.alarm_card)
        self.pages.addWidget(alarm_page)

        # -----------------------------------------------------
        # หน้า 4 (index 3): FORTUNE COOKIES PAGE
        # -----------------------------------------------------
        fortune_page = QWidget()
        fortune_page_layout = QVBoxLayout(fortune_page)
        fortune_page_layout.setContentsMargins(0, 0, 0, 0)

        self.fortune_card = QFrame()
        fortune_layout = QVBoxLayout(self.fortune_card)
        fortune_layout.setSpacing(10)
        fortune_layout.setContentsMargins(24, 16, 24, 16)

        self.fortune_title = QLabel("🥠 FORTUNE COOKIES (คุกกี้เสี่ยงทาย) ✨")
        self.fortune_title.setAlignment(Qt.AlignCenter)
        self.fortune_title.setFont(QFont("Segoe UI", 14, QFont.Bold))

        self.fortune_counter_lbl = QLabel("กดปุ่มด้านล่างเพื่อเปิดคุกกี้เสี่ยงทายได้เลย! (สุ่มได้ไม่จำกัดครั้ง)")
        self.fortune_counter_lbl.setAlignment(Qt.AlignCenter)
        self.fortune_counter_lbl.setFont(QFont("Segoe UI", 9))

        img_row = QHBoxLayout()
        img_row.addStretch()
        self.fortune_image_label = QLabel("🐱✨\n(กดปุ่มด้านล่างเพื่อเสี่ยงทาย)")
        self.fortune_image_label.setAlignment(Qt.AlignCenter)
        self.fortune_image_label.setFixedSize(200, 200)
        self.fortune_image_label.setFont(QFont("Segoe UI", 10))
        img_row.addWidget(self.fortune_image_label)
        img_row.addStretch()

        self.fortune_text_label = QLabel("✨ พร้อมรับคำทำนายพลังบวกสำหรับวันนี้หรือยัง? ✨")
        self.fortune_text_label.setAlignment(Qt.AlignCenter)
        self.fortune_text_label.setWordWrap(True)
        self.fortune_text_label.setFont(QFont("Segoe UI", 12, QFont.Bold))

        fortune_btn_row = QHBoxLayout()
        fortune_btn_row.addStretch()
        self.fortune_draw_btn = QPushButton("🥠 เปิดคุกกี้เสี่ยงทาย!")
        self.fortune_draw_btn.setMinimumSize(250, 44)
        self.fortune_draw_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.fortune_draw_btn.setCursor(Qt.PointingHandCursor)
        fortune_btn_row.addWidget(self.fortune_draw_btn)
        fortune_btn_row.addStretch()

        self.fortune_history_title = QLabel("📜 ประวัติคำทำนายล่าสุด (5 ครั้งล่าสุด):")
        self.fortune_history_title.setFont(QFont("Segoe UI", 9, QFont.Bold))

        self.fortune_history_list = QListWidget()
        self.fortune_history_list.setMaximumHeight(115)
        self.fortune_history_list.setFont(QFont("Segoe UI", 9))

        fortune_layout.addWidget(self.fortune_title)
        fortune_layout.addWidget(self.fortune_counter_lbl)
        fortune_layout.addLayout(img_row)
        fortune_layout.addWidget(self.fortune_text_label)
        fortune_layout.addLayout(fortune_btn_row)
        fortune_layout.addWidget(self.fortune_history_title)
        fortune_layout.addWidget(self.fortune_history_list)

        fortune_page_layout.addWidget(self.fortune_card)
        self.pages.addWidget(fortune_page)

        for btn in self.findChildren(QPushButton):
            btn.setFocusPolicy(Qt.NoFocus)
        for lst in self.findChildren(QListWidget):
            lst.setFocusPolicy(Qt.NoFocus)

        self.countdown.set_time(0, 5, 0)

    def _setup_shortcuts(self):
        self.space_shortcut = QShortcut(QKeySequence(Qt.Key_Space), self)
        self.space_shortcut.setContext(Qt.ApplicationShortcut)
        self.space_shortcut.activated.connect(self._handle_spacebar_shortcut)

    def _handle_spacebar_shortcut(self):
        focused = self.focusWidget()
        if isinstance(focused, (QSpinBox, QTimeEdit)):
            focused.interpretText()
            focused.clearFocus()
        elif focused and isinstance(focused.parent(), QSpinBox):
            focused.parent().interpretText()
            focused.clearFocus()

        if self.current_mode == "stopwatch":
            if self.stopwatch._is_running:
                self._handle_sw_stop()
            else:
                self.stopwatch.start()
        elif self.current_mode == "countdown":
            if self.countdown._is_running:
                self.countdown.stop()
            else:
                spin_total = (
                    self.hour_spin.value() * 3600
                    + self.min_spin.value() * 60
                    + self.sec_spin.value()
                )
                if getattr(self.countdown, "_remaining_ms", 0) <= 0 and spin_total > 0:
                    self._handle_cd_set()
                self.countdown.start()
        elif self.current_mode == "fortune":
            self._draw_fortune()

    def _connect_signals(self):
        self.nav_sw_btn.clicked.connect(lambda: self._switch_mode("stopwatch"))
        self.nav_cd_btn.clicked.connect(lambda: self._switch_mode("countdown"))
        self.nav_alarm_btn.clicked.connect(lambda: self._switch_mode("alarm"))
        self.nav_fortune_btn.clicked.connect(lambda: self._switch_mode("fortune"))

        self.stopwatch.time_updated.connect(
            lambda _: self.sw_display.setText(self._format_hundredths(self.stopwatch.get_elapsed_ms()))
        )
        self.sw_start_btn.clicked.connect(self.stopwatch.start)
        self.sw_stop_btn.clicked.connect(self._handle_sw_stop)
        self.sw_lap_btn.clicked.connect(self._handle_sw_lap)
        self.sw_reset_btn.clicked.connect(self._handle_sw_reset)

        self.bp_export_btn.clicked.connect(self._export_best_practice_csv)
        self.bp_clear_btn.clicked.connect(self._clear_best_practice)
        self.lap_export_btn.clicked.connect(self._export_lap_csv)
        self.lap_clear_btn.clicked.connect(self._clear_lap)

        self.pomo_focus_btn.clicked.connect(lambda: self._set_pomodoro_preset(25))
        self.pomo_short_btn.clicked.connect(lambda: self._set_pomodoro_preset(5))
        self.pomo_long_btn.clicked.connect(lambda: self._set_pomodoro_preset(15))

        self.hour_spin.valueChanged.connect(self._sync_spinbox_to_countdown)
        self.min_spin.valueChanged.connect(self._sync_spinbox_to_countdown)
        self.sec_spin.valueChanged.connect(self._sync_spinbox_to_countdown)

        self.countdown.time_updated.connect(self.cd_display.setText)
        self.countdown.finished.connect(self._handle_cd_finished)
        self.cd_set_btn.clicked.connect(self._handle_cd_set)
        self.cd_start_btn.clicked.connect(self.countdown.start)
        self.cd_stop_btn.clicked.connect(self.countdown.stop)
        self.cd_reset_btn.clicked.connect(self.countdown.reset)

        self.alarm_test_btn.clicked.connect(
            lambda: self._play_alert_sound(
                self.alarm_sound_combo.currentData(),
                is_test=(self.alarm_sound_combo.currentData() != "christmas_bell"),
                loop=False,
            )
        )
        self.alarm_enable_btn.clicked.connect(self._enable_alarm)
        self.alarm_disable_btn.clicked.connect(self._disable_alarm)

        self.fortune_draw_btn.clicked.connect(self._draw_fortune)

        self.weather.weather_text_updated.connect(self.weather_label.setText)
        self.weather.weather_error.connect(self.weather_label.setText)
        self.refresh_weather_btn.clicked.connect(lambda: self.weather.fetch_weather())
        self.theme_btn.clicked.connect(self._cycle_theme)

    def _sync_spinbox_to_countdown(self):
        if not self.countdown._is_running:
            self._handle_cd_set()

    def _set_pomodoro_preset(self, minutes: int):
        self.countdown.stop()
        self.hour_spin.blockSignals(True)
        self.min_spin.blockSignals(True)
        self.sec_spin.blockSignals(True)
        self.hour_spin.setValue(0)
        self.min_spin.setValue(minutes)
        self.sec_spin.setValue(0)
        self.hour_spin.blockSignals(False)
        self.min_spin.blockSignals(False)
        self.sec_spin.blockSignals(False)
        self.countdown.set_time(0, minutes, 0)

    def _get_fortune_image_files(self):
        if not os.path.isdir(FORTUNE_IMAGES_DIR):
            return []
        valid_exts = (".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp")
        return [
            os.path.join(FORTUNE_IMAGES_DIR, fname)
            for fname in os.listdir(FORTUNE_IMAGES_DIR)
            if fname.lower().endswith(valid_exts)
        ]

    def _draw_fortune(self):
        self._play_fortune_sparkle()
        self.fortune_count += 1

        candidates = [f for f in FORTUNES if f != self.last_fortune_text] or FORTUNES
        chosen_text = random.choice(candidates)
        self.last_fortune_text = chosen_text

        self.fortune_text_label.setText(chosen_text)
        self.fortune_counter_lbl.setText(f"🍪 เปิดคุกกี้ไปแล้ว {self.fortune_count} ครั้ง (กดสุ่มต่อได้เรื่อย ๆ เลย!)")

        time_now = datetime.now().strftime("%H:%M:%S")
        self.fortune_history.insert(0, f"[{time_now}] ครั้งที่ {self.fortune_count}: {chosen_text}")
        self.fortune_history = self.fortune_history[:5]
        self.fortune_history_list.clear()
        for record in self.fortune_history:
            self.fortune_history_list.addItem(record)

        img_files = self._get_fortune_image_files()
        if img_files:
            img_candidates = [p for p in img_files if p != self.last_fortune_image] or img_files
            chosen_img = random.choice(img_candidates)
            self.last_fortune_image = chosen_img

            pixmap = QPixmap(chosen_img)
            if not pixmap.isNull():
                scaled = pixmap.scaled(
                    self.fortune_image_label.width() - 8,
                    self.fortune_image_label.height() - 8,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                )
                self.fortune_image_label.setPixmap(scaled)
                return

        self.fortune_image_label.clear()
        self.fortune_image_label.setText("🐱✨\n(ยังไม่มีรูปในโฟลเดอร์\nfortune_images)")

    def _setup_alarm_timer(self):
        self.alarm_timer = QTimer(self)
        self.alarm_timer.timeout.connect(self._check_alarm)
        self.alarm_timer.start(1000)

    def _enable_alarm(self):
        self.alarm_time = self.alarm_time_edit.time()
        self.alarm_sound_key = self.alarm_sound_combo.currentData()
        self.alarm_enabled = True
        self.last_triggered_minute = ""

        time_str = self.alarm_time.toString("HH:mm")
        self.nav_alarm_btn.setText(f"⏰ {time_str}")
        self.alarm_status_label.setText(f"✅ เปิดปลุกเวลา {time_str} น. ({self.alarm_sound_combo.currentText()})")

    def _disable_alarm(self):
        self.alarm_enabled = False
        self._stop_alert_sound()
        self.nav_alarm_btn.setText("⏰ Alarm: ปิด")
        self.alarm_status_label.setText("🔕 สถานะ: ปิดการปลุกอยู่")

    def _check_alarm(self):
        if not self.alarm_enabled:
            return

        now = QTime.currentTime()
        current_hm = now.toString("HH:mm")
        target_hm = self.alarm_time.toString("HH:mm")

        if current_hm == target_hm and self.last_triggered_minute != current_hm:
            self.last_triggered_minute = current_hm
            self._show_alarm_ringing_popup(target_hm)

    def _show_alarm_ringing_popup(self, triggered_time_str):
        self._play_alert_sound(self.alarm_sound_key, is_test=False, loop=True)

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("⏰ แจ้งเตือนนาฬิกาปลุก!")
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setText(f"🔔 ได้เวลา {triggered_time_str} น. แล้วครับ!")
        msg_box.setInformativeText("เลือก 'เลื่อนปลุก 5 นาที' หรือ 'ปิดนาฬิกาปลุก'")

        snooze_btn = msg_box.addButton("💤 เลื่อนปลุก 5 นาที", QMessageBox.ActionRole)
        dismiss_btn = msg_box.addButton("🔕 ปิดนาฬิกาปลุก", QMessageBox.AcceptRole)
        msg_box.setDefaultButton(dismiss_btn)

        msg_box.exec_()
        self._stop_alert_sound()

        if msg_box.clickedButton() == snooze_btn:
            new_time = QTime.currentTime().addSecs(5 * 60)
            self.alarm_time = QTime(new_time.hour(), new_time.minute())
            self.alarm_time_edit.setTime(self.alarm_time)
            self.alarm_enabled = True
            self.last_triggered_minute = ""

            new_str = self.alarm_time.toString("HH:mm")
            self.nav_alarm_btn.setText(f"⏰ {new_str}")
            self.alarm_status_label.setText(f"💤 เลื่อนปลุกไปเวลา {new_str} น. (อีก 5 นาที)")
        else:
            self._disable_alarm()

    def _load_longest_time(self):
        if os.path.exists(BEST_TIME_FILE):
            try:
                with open(BEST_TIME_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.longest_ms = int(data.get("longest_ms", 0))
                    self.longest_time_str = self._format_hundredths(self.longest_ms)
            except Exception:
                self.longest_ms = 0
                self.longest_time_str = "00:00:00.00"
        self.longest_label.setText(f"🏆 Longest Time: {self.longest_time_str}")

    def _check_and_save_longest_time(self, elapsed_ms: int):
        if elapsed_ms > self.longest_ms:
            self.longest_ms = elapsed_ms
            self.longest_time_str = self._format_hundredths(elapsed_ms)
            self.longest_label.setText(f"🏆 Longest Time: {self.longest_time_str}")
            try:
                with open(BEST_TIME_FILE, "w", encoding="utf-8") as f:
                    json.dump(
                        {
                            "longest_ms": self.longest_ms,
                            "longest_time_str": self.longest_time_str,
                            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        },
                        f,
                        ensure_ascii=False,
                        indent=2,
                    )
            except Exception as e:
                print("Save best time error:", e)

    def _handle_sw_stop(self):
        if not self.stopwatch._is_running:
            return
        self.stopwatch.stop(record_stop=False)
        elapsed_ms = self.stopwatch.get_elapsed_ms()
        stopped_time = self._format_hundredths(elapsed_ms)

        if elapsed_ms > 0:
            self._check_and_save_longest_time(elapsed_ms)
            self.best_practices.append({
                "time_str": stopped_time,
                "elapsed_ms": elapsed_ms,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
            self.best_practices.sort(key=lambda x: x["elapsed_ms"], reverse=True)
            self._refresh_best_practice_list()

    def _handle_sw_lap(self):
        elapsed_ms = self.stopwatch.get_elapsed_ms()
        if elapsed_ms > 0:
            entry = {
                "round": len(self.lap_records) + 1,
                "time_str": self._format_hundredths(elapsed_ms),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            self.lap_records.append(entry)
            self.lap_list.addItem(f"Lap #{entry['round']:02d} :  {entry['time_str']}")
            self.lap_list.scrollToBottom()

    def _handle_sw_reset(self):
        current_ms = self.stopwatch.get_elapsed_ms()
        if current_ms > 0:
            self._check_and_save_longest_time(current_ms)

        self.stopwatch.reset(clear_records=False)
        self.sw_display.setText("00:00:00.00")
        self._clear_lap()

    def _refresh_best_practice_list(self):
        self.bp_list.clear()
        for idx, item in enumerate(self.best_practices, start=1):
            prefix = "🥇 MAX :" if idx == 1 else f"#{idx:02d}    :"
            self.bp_list.addItem(f"{prefix}  {item['time_str']}")

    def _clear_best_practice(self):
        self.best_practices.clear()
        self.bp_list.clear()

    def _clear_lap(self):
        self.lap_records.clear()
        self.lap_list.clear()

    def _export_best_practice_csv(self):
        if not self.best_practices:
            QMessageBox.warning(self, "ไม่มีข้อมูล", "ยังไม่มีข้อมูล Best Practice สำหรับ Export ครับ")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "บันทึกไฟล์ Best Practice CSV", "best_practice_records.csv", "CSV Files (*.csv)"
        )
        if file_path:
            with open(file_path, mode="w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["อันดับ (Rank)", "เวลาที่บันทึก (Time)", "วัน-เวลาที่บันทึก (Timestamp)"])
                for idx, item in enumerate(self.best_practices, start=1):
                    writer.writerow([idx, item["time_str"], item["timestamp"]])
            QMessageBox.information(self, "บันทึกสำเร็จ", f"ส่งออก Best Practice เรียบร้อยที่:\n{file_path}")

    def _export_lap_csv(self):
        if not self.lap_records:
            QMessageBox.warning(self, "ไม่มีข้อมูล", "ยังไม่มีข้อมูล Lap สำหรับ Export ครับ")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "บันทึกไฟล์ Lap CSV", "lap_records.csv", "CSV Files (*.csv)"
        )
        if file_path:
            with open(file_path, mode="w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["รอบที่ (Lap)", "เวลาที่บันทึก (Time)", "วัน-เวลาที่บันทึก (Timestamp)"])
                for item in self.lap_records:
                    writer.writerow([item["round"], item["time_str"], item["timestamp"]])
            QMessageBox.information(self, "บันทึกสำเร็จ", f"ส่งออกประวัติ Lap เรียบร้อยที่:\n{file_path}")

    def _switch_mode(self, mode):
        self.current_mode = mode
        mode_map = {"stopwatch": 0, "countdown": 1, "alarm": 2, "fortune": 3}
        self.pages.setCurrentIndex(mode_map.get(mode, 0))
        self._update_nav_styles()

    def _update_nav_styles(self):
        t = THEMES[self.theme_order[self.current_theme_idx]]
        active_style = f"background-color: {t['tab_active']}; color: white; border: 2px solid {t['border']};"
        inactive_style = f"background-color: {t['btn_sub']}; color: {t['text']}; border: 1px solid {t['border']};"

        self.nav_sw_btn.setStyleSheet(active_style if self.current_mode == "stopwatch" else inactive_style)
        self.nav_cd_btn.setStyleSheet(active_style if self.current_mode == "countdown" else inactive_style)
        self.nav_alarm_btn.setStyleSheet(active_style if self.current_mode == "alarm" else inactive_style)
        self.nav_fortune_btn.setStyleSheet(active_style if self.current_mode == "fortune" else inactive_style)

    def _handle_cd_set(self):
        self.countdown.set_time(
            self.hour_spin.value(),
            self.min_spin.value(),
            self.sec_spin.value(),
        )

    def _handle_cd_finished(self, message):
        self._play_alert_sound(self.alarm_sound_key, is_test=False, loop=False)
        QMessageBox.information(self, "⏰ แจ้งเตือนหมดเวลา", message)
        self._stop_alert_sound()

    def _cycle_theme(self):
        self.current_theme_idx = (self.current_theme_idx + 1) % len(self.theme_order)
        self.apply_theme(self.theme_order[self.current_theme_idx])

    def apply_theme(self, theme_key):
        t = THEMES[theme_key]
        self.theme_btn.setText(f"{t['name']}")

        if theme_key == "christmas":
            self.sw_title.setText("🎅 STOPWATCH (จับเวลาเดินหน้า) 🎄")
            self.cd_title.setText("🎁 COUNTDOWN TIMER (จับเวลาถอยหลัง) ❄️")
            self.alarm_title.setText("🔔 ALARM CLOCK (ตั้งนาฬิกาปลุก) 🎄")
            self.fortune_title.setText("🎄 FORTUNE COOKIES (คุกกี้เสี่ยงทาย) 🎁")
            if hasattr(self, "snow_overlay"):
                self.snow_overlay.show()
                self.snow_overlay.raise_()
        else:
            self.sw_title.setText("⏱️ STOPWATCH (จับเวลาเดินหน้า)")
            self.cd_title.setText("⏳ COUNTDOWN TIMER (จับเวลาถอยหลัง)")
            self.alarm_title.setText("⏰ ALARM CLOCK (ตั้งนาฬิกาปลุก)")
            self.fortune_title.setText("🥠 FORTUNE COOKIES (คุกกี้เสี่ยงทาย) ✨")
            if hasattr(self, "snow_overlay"):
                self.snow_overlay.hide()

        self.setStyleSheet(f"""
            QMainWindow, QWidget {{
                background-color: {t['bg']};
                color: {t['text']};
            }}
            QFrame {{
                background-color: {t['card_bg']};
                border: 2px solid {t['border']};
                border-radius: 10px;
            }}
            QLabel {{
                border: none;
                background: transparent;
            }}
            QListWidget {{
                background-color: {t['bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 6px;
                padding: 4px;
            }}
            QSpinBox, QTimeEdit, QComboBox {{
                background-color: {t['bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 6px;
                padding: 4px 8px;
            }}
            QPushButton {{
                background-color: {t['btn_sub']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 6px;
                padding: 4px 10px;
            }}
            QPushButton:hover {{
                border: 2px solid {t['subtext']};
            }}
        """)

        self.sw_start_btn.setStyleSheet(f"background-color: {t['btn_start']}; color: white; border: none;")
        self.sw_stop_btn.setStyleSheet(f"background-color: {t['btn_stop']}; color: white; border: none;")
        self.sw_reset_btn.setStyleSheet(f"background-color: {t['btn_reset']}; color: white; border: none;")

        self.cd_start_btn.setStyleSheet(f"background-color: {t['btn_start']}; color: white; border: none;")
        self.cd_stop_btn.setStyleSheet(f"background-color: {t['btn_stop']}; color: white; border: none;")
        self.cd_reset_btn.setStyleSheet(f"background-color: {t['btn_reset']}; color: white; border: none;")

        self.alarm_enable_btn.setStyleSheet(f"background-color: {t['btn_start']}; color: white; border: none;")
        self.alarm_disable_btn.setStyleSheet(f"background-color: {t['btn_stop']}; color: white; border: none;")

        self.fortune_draw_btn.setStyleSheet(f"background-color: {t['btn_start']}; color: white; border: none;")
        self.fortune_image_label.setStyleSheet(
            f"background-color: {t['bg']}; border: 2px dashed {t['border']}; border-radius: 12px; padding: 4px;"
        )
        self.fortune_text_label.setStyleSheet(f"color: {t['subtext']};")

        self.sw_display.setStyleSheet(f"color: {t['subtext']};")
        self.cd_display.setStyleSheet(f"color: {t['subtext']};")

        up_arrow_url, down_arrow_url = self._create_arrow_icons(t['subtext'])
        self.alarm_time_edit.setStyleSheet(f"""
            QTimeEdit {{
                color: {t['subtext']};
                background-color: {t['bg']};
                border: 2px solid {t['border']};
                border-radius: 10px;
                padding-left: 16px;
                padding-right: 48px;
            }}
            QTimeEdit::up-button {{
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 40px;
                height: 36px;
                background-color: {t['btn_sub']};
                border-left: 1px solid {t['border']};
                border-bottom: 1px solid {t['border']};
                border-top-right-radius: 8px;
                margin-top: 2px;
                margin-right: 2px;
            }}
            QTimeEdit::down-button {{
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 40px;
                height: 36px;
                background-color: {t['btn_sub']};
                border-left: 1px solid {t['border']};
                border-top: 1px solid {t['border']};
                border-bottom-right-radius: 8px;
                margin-bottom: 2px;
                margin-right: 2px;
            }}
            QTimeEdit::up-button:hover, QTimeEdit::down-button:hover {{
                background-color: {t['accent']};
            }}
            QTimeEdit::up-arrow {{
                image: url({up_arrow_url});
                width: 18px;
                height: 12px;
            }}
            QTimeEdit::down-arrow {{
                image: url({down_arrow_url});
                width: 18px;
                height: 12px;
            }}
        """)

        self.alarm_status_label.setStyleSheet(f"color: {t['subtext']};")
        self.longest_label.setStyleSheet(f"color: {t['subtext']};")
        self.weather_label.setStyleSheet(f"color: {t['subtext']};")
        self._update_nav_styles()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FortuneCookiesApp()
    window.show()
    sys.exit(app.exec_())