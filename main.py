import sys
import os
import json
import csv
from datetime import datetime
from PyQt5.QtCore import Qt, QLocale
from PyQt5.QtGui import QFont, QKeySequence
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
)

# บังคับใช้เลขอารบิก (0-9) ทั่วทั้งโปรแกรม
QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates))

# นำเข้าไฟล์ Logic ของเพื่อนทั้ง 2 คน
from StopWatch import StopwatchLogic, format_time
from extra_logic import CountdownLogic, WeatherLogic

BEST_TIME_FILE = "best_time.json"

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


class FortuneCookiesApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎄 FortuneCookies Stopwatch & Timer")
        self.setMinimumSize(720, 650)

        self.theme_order = ["christmas", "dark", "light"]
        self.current_theme_idx = 0
        self.current_mode = "stopwatch"

        # เก็บประวัติ Best Practice (Stop) และ Lap Records
        self.best_practices = []
        self.lap_records = []

        # ค่าสถิติเวลาที่นานที่สุดที่บันทึกถาวรลงไฟล์ (Longest Time)
        self.longest_ms = 0
        self.longest_time_str = "00:00:00.0"

        # สร้างตัวแปรควบคุม Logic จากไฟล์เพื่อน
        self.stopwatch = StopwatchLogic(self)
        self.countdown = CountdownLogic(self)
        self.weather = WeatherLogic(self)

        self._init_ui()
        self._setup_shortcuts()
        self._connect_signals()

        # โหลดสถิติเวลาที่นานที่สุดจากไฟล์ best_time.json ตอนเปิดโปรแกรม
        self._load_longest_time()

        self.apply_theme("christmas")
        self._switch_mode("stopwatch")
        self.weather.fetch_weather()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        self.main_layout = QVBoxLayout(central)
        self.main_layout.setSpacing(14)
        self.main_layout.setContentsMargins(18, 16, 18, 18)

        # =========================================================
        # 1. TOP BAR: สภาพอากาศ | สลับ Stopwatch <-> Countdown | ธีม
        # =========================================================
        self.top_bar_card = QFrame()
        top_layout = QHBoxLayout(self.top_bar_card)
        top_layout.setContentsMargins(12, 8, 12, 8)
        top_layout.setSpacing(10)

        self.weather_label = QLabel("กำลังโหลดอากาศ...")
        self.weather_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.refresh_weather_btn = QPushButton("🔄")
        self.refresh_weather_btn.setFixedSize(30, 30)
        self.refresh_weather_btn.setToolTip("อัปเดตสภาพอากาศ")

        self.nav_sw_btn = QPushButton("⏱️ Stopwatch")
        self.nav_cd_btn = QPushButton("⏳ Countdown Timer")
        for btn in [self.nav_sw_btn, self.nav_cd_btn]:
            btn.setMinimumHeight(34)
            btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)

        self.theme_btn = QPushButton("🎄 Christmas")
        self.theme_btn.setMinimumHeight(34)
        self.theme_btn.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.theme_btn.setCursor(Qt.PointingHandCursor)

        top_layout.addWidget(self.weather_label)
        top_layout.addWidget(self.refresh_weather_btn)
        top_layout.addStretch()
        top_layout.addWidget(self.nav_sw_btn)
        top_layout.addWidget(self.nav_cd_btn)
        top_layout.addStretch()
        top_layout.addWidget(self.theme_btn)

        self.main_layout.addWidget(self.top_bar_card)

        # =========================================================
        # 2. STACKED PAGES: สลับหน้าหลักระหว่าง Stopwatch กับ Countdown
        # =========================================================
        self.pages = QStackedWidget()
        self.main_layout.addWidget(self.pages)

        # ---------------------------------------------------------
        # หน้า 1: STOPWATCH PAGE
        # ---------------------------------------------------------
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

        # ป้ายแสดงสถิติเวลาที่นานที่สุดที่จำไว้ในไฟล์ (Challenge ข้อ 2)
        self.longest_label = QLabel("🏆 Longest Time: 00:00:00.0")
        self.longest_label.setAlignment(Qt.AlignCenter)
        self.longest_label.setFont(QFont("Consolas", 12, QFont.Bold))

        self.sw_display = QLabel("00:00:00.0")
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

        # ส่วนตาราง 2 ฝั่ง: Best Practice (Stop) & Lap Records
        records_split = QHBoxLayout()
        records_split.setSpacing(12)

        # --- กล่องซ้าย: Best Practice (เรียงเวลานานที่สุดขึ้นก่อน) ---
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

        # --- กล่องขวา: Lap Records ---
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

        # ---------------------------------------------------------
        # หน้า 2: COUNTDOWN TIMER PAGE
        # ---------------------------------------------------------
        cd_page = QWidget()
        cd_page_layout = QVBoxLayout(cd_page)
        cd_page_layout.setContentsMargins(0, 0, 0, 0)

        self.cd_card = QFrame()
        cd_layout = QVBoxLayout(self.cd_card)
        cd_layout.setSpacing(16)
        cd_layout.setContentsMargins(24, 28, 24, 28)

        self.cd_title = QLabel("🎁 COUNTDOWN TIMER (จับเวลาถอยหลัง) ❄️")
        self.cd_title.setAlignment(Qt.AlignCenter)
        self.cd_title.setFont(QFont("Segoe UI", 14, QFont.Bold))

        self.cd_display = QLabel("00:05:00")
        self.cd_display.setAlignment(Qt.AlignCenter)
        self.cd_display.setFont(QFont("Consolas", 56, QFont.Bold))

        self.cd_hint = QLabel("⌨️ กดปุ่ม [Spacebar] เพื่อ Start / Stop การนับถอยหลังได้เช่นกัน")
        self.cd_hint.setAlignment(Qt.AlignCenter)
        self.cd_hint.setFont(QFont("Segoe UI", 9))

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
            w.setMinimumHeight(40)
            w.setFont(QFont("Consolas", 11, QFont.Bold))
            spin_row.addWidget(w)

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
        cd_layout.addLayout(spin_row)
        cd_layout.addLayout(cd_btn_row)
        cd_layout.addStretch()

        cd_page_layout.addWidget(self.cd_card)
        self.pages.addWidget(cd_page)

        # ปิด Focus ของปุ่มทั้งหมด เพื่อไม่ให้ปุ่ม Spacebar ไปกดปุ่มซ้ำซ้อน
        for btn in self.findChildren(QPushButton):
            btn.setFocusPolicy(Qt.NoFocus)
        for lst in self.findChildren(QListWidget):
            lst.setFocusPolicy(Qt.NoFocus)

        self.countdown.set_time(0, 5, 0)

    # =========================================================
    # Challenge ข้อ 3: ใช้คลาส QShortcut กับ Qt.Key_Space
    # =========================================================
    def _setup_shortcuts(self):
        self.space_shortcut = QShortcut(QKeySequence(Qt.Key_Space), self)
        self.space_shortcut.activated.connect(self._handle_spacebar_shortcut)

    def _handle_spacebar_shortcut(self):
        focused = self.focusWidget()
        if isinstance(focused, QSpinBox):
            focused.clearFocus()

        if self.current_mode == "stopwatch":
            if self.stopwatch._is_running:
                self._handle_sw_stop()
            else:
                self.stopwatch.start()
        else:
            if self.countdown._is_running:
                self.countdown.stop()
            else:
                self.countdown.start()

    def _connect_signals(self):
        self.nav_sw_btn.clicked.connect(lambda: self._switch_mode("stopwatch"))
        self.nav_cd_btn.clicked.connect(lambda: self._switch_mode("countdown"))

        self.stopwatch.time_updated.connect(self.sw_display.setText)
        self.sw_start_btn.clicked.connect(self.stopwatch.start)
        self.sw_stop_btn.clicked.connect(self._handle_sw_stop)
        self.sw_lap_btn.clicked.connect(self._handle_sw_lap)
        self.sw_reset_btn.clicked.connect(self._handle_sw_reset)

        self.bp_export_btn.clicked.connect(self._export_best_practice_csv)
        self.bp_clear_btn.clicked.connect(self._clear_best_practice)
        self.lap_export_btn.clicked.connect(self._export_lap_csv)
        self.lap_clear_btn.clicked.connect(self._clear_lap)

        self.countdown.time_updated.connect(self.cd_display.setText)
        self.countdown.finished.connect(self._handle_cd_finished)
        self.cd_set_btn.clicked.connect(self._handle_cd_set)
        self.cd_start_btn.clicked.connect(self.countdown.start)
        self.cd_stop_btn.clicked.connect(self.countdown.stop)
        self.cd_reset_btn.clicked.connect(self.countdown.reset)

        self.weather.weather_text_updated.connect(self.weather_label.setText)
        self.weather.weather_error.connect(self.weather_label.setText)
        self.refresh_weather_btn.clicked.connect(lambda: self.weather.fetch_weather())
        self.theme_btn.clicked.connect(self._cycle_theme)

    # =========================================================
    # Challenge ข้อ 2: บันทึกและโหลดสถิติเวลาที่นานที่สุดลงไฟล์
    # =========================================================
    def _load_longest_time(self):
        if os.path.exists(BEST_TIME_FILE):
            try:
                with open(BEST_TIME_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.longest_ms = int(data.get("longest_ms", 0))
                    self.longest_time_str = data.get("longest_time_str", format_time(self.longest_ms))
            except Exception:
                self.longest_ms = 0
                self.longest_time_str = "00:00:00.0"
        self.longest_label.setText(f"🏆 Longest Time: {self.longest_time_str}")

    def _check_and_save_longest_time(self, elapsed_ms: int):
        if elapsed_ms > self.longest_ms:
            self.longest_ms = elapsed_ms
            self.longest_time_str = format_time(elapsed_ms)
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

    # =========================================================
    # จัดการ Stop (Best Practice), Lap และ Reset ตามโจทย์ข้อ 1-2
    # =========================================================
    def _handle_sw_stop(self):
        if not self.stopwatch._is_running:
            return
        stopped_time = self.stopwatch.stop(record_stop=False)
        elapsed_ms = self.stopwatch.get_elapsed_ms()

        if elapsed_ms > 0:
            # ตรวจสอบและอัปเดตสถิติเวลานานที่สุดลงไฟล์ทันทีที่กด Stop
            self._check_and_save_longest_time(elapsed_ms)

            self.best_practices.append({
                "time_str": stopped_time,
                "elapsed_ms": elapsed_ms,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
            # เรียงลำดับจากเวลาที่นานที่สุด (มากที่สุด) ไปน้อยที่สุด
            self.best_practices.sort(key=lambda x: x["elapsed_ms"], reverse=True)
            self._refresh_best_practice_list()

    def _handle_sw_lap(self):
        # กด Lap เพิ่มเวลาต่อท้ายโดยที่นาฬิกาหลักยังเดินหน้าต่อไม่หยุด
        if self.stopwatch.get_elapsed_ms() > 0:
            entry = {
                "round": len(self.lap_records) + 1,
                "time_str": self.stopwatch.get_formatted_time(),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            self.lap_records.append(entry)
            self.lap_list.addItem(f"Lap #{entry['round']:02d} :  {entry['time_str']}")
            self.lap_list.scrollToBottom()

    def _handle_sw_reset(self):
        # ตรวจสอบสถิติเวลานานที่สุดก่อนรีเซ็ต (ตามโจทย์ข้อ 2: เมื่อกด Stop หรือ Reset)
        current_ms = self.stopwatch.get_elapsed_ms()
        if current_ms > 0:
            self._check_and_save_longest_time(current_ms)

        self.stopwatch.reset(clear_records=False)
        # ล้างรายการ Lap ให้ว่างเมื่อกด Reset (ตามโจทย์ข้อ 1)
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

    # =========================================================
    # สลับหน้า Top Bar และ Countdown
    # =========================================================
    def _switch_mode(self, mode):
        self.current_mode = mode
        self.pages.setCurrentIndex(0 if mode == "stopwatch" else 1)
        self._update_nav_styles()

    def _update_nav_styles(self):
        t = THEMES[self.theme_order[self.current_theme_idx]]
        active_style = f"background-color: {t['tab_active']}; color: white; border: 2px solid {t['border']};"
        inactive_style = f"background-color: {t['btn_sub']}; color: {t['text']}; border: 1px solid {t['border']};"

        if self.current_mode == "stopwatch":
            self.nav_sw_btn.setStyleSheet(active_style)
            self.nav_cd_btn.setStyleSheet(inactive_style)
        else:
            self.nav_sw_btn.setStyleSheet(inactive_style)
            self.nav_cd_btn.setStyleSheet(active_style)

    def _handle_cd_set(self):
        self.countdown.set_time(
            self.hour_spin.value(),
            self.min_spin.value(),
            self.sec_spin.value(),
        )

    def _handle_cd_finished(self, message):
        QMessageBox.information(self, "⏰ แจ้งเตือนหมดเวลา", message)

    # =========================================================
    # ระบบสลับ 3 ธีม (Christmas -> Dark -> Light)
    # =========================================================
    def _cycle_theme(self):
        self.current_theme_idx = (self.current_theme_idx + 1) % len(self.theme_order)
        self.apply_theme(self.theme_order[self.current_theme_idx])

    def apply_theme(self, theme_key):
        t = THEMES[theme_key]
        self.theme_btn.setText(f"{t['name']}")

        if theme_key == "christmas":
            self.sw_title.setText("🎅 STOPWATCH (จับเวลาเดินหน้า) 🎄")
            self.cd_title.setText("🎁 COUNTDOWN TIMER (จับเวลาถอยหลัง) ❄️")
        else:
            self.sw_title.setText("⏱️ STOPWATCH (จับเวลาเดินหน้า)")
            self.cd_title.setText("⏳ COUNTDOWN TIMER (จับเวลาถอยหลัง)")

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
            QSpinBox {{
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

        self.sw_display.setStyleSheet(f"color: {t['subtext']};")
        self.cd_display.setStyleSheet(f"color: {t['subtext']};")
        self.longest_label.setStyleSheet(f"color: {t['subtext']};")
        self.weather_label.setStyleSheet(f"color: {t['subtext']};")
        self._update_nav_styles()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FortuneCookiesApp()
    window.show()
    sys.exit(app.exec_())