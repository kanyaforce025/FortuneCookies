import requests
from PyQt5.QtCore import QObject, QTimer, QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication


def format_countdown(total_ms: int) -> str:
    """แปลงหน่วยมิลลิวินาทีเป็นรูปแบบ 00:00:00 (HH:MM:SS)"""
    if total_ms < 0:
        total_ms = 0

    # ปัดเศษวินาทีขึ้นเล็กน้อยขณะนับถอยหลังเพื่อให้ตัวเลขไม่กระโดดข้ามวินาทีแรกเร็วเกินไป
    total_seconds = (total_ms + 999) // 1000 if total_ms > 0 else 0
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


class CountdownLogic(QObject):
    """
    Person 2 (Part 1): Countdown Timer Logic
    รับค่า ชั่วโมง:นาที:วินาที แล้วนับถอยหลังจนเป็น 0 พร้อมส่งสัญญาณแจ้งเตือน
    """

    # ส่งข้อความเวลาที่เหลือ ("00:00:00") ไปอัปเดตบน UI ทุกๆ Tick
    time_updated = pyqtSignal(str)
    # ส่งสัญญาณเมื่อนับถอยหลังครบ 0 แล้ว (ให้ main.py นำไปแสดง Popup หรือเล่นเสียง)
    finished = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer(self)
        self.timer.setInterval(100)  # อัปเดตทุก 100ms (0.1 วินาที)
        self.timer.timeout.connect(self._on_tick)

        self._initial_ms = 0
        self._remaining_ms = 0
        self._is_running = False

    def set_time(self, hours: int = 0, minutes: int = 0, seconds: int = 0) -> str:
        """ตั้งค่าเวลานับถอยหลังเริ่มต้นจาก ชั่วโมง, นาที, วินาที"""
        self.timer.stop()
        self._is_running = False

        total_seconds = max(0, (hours * 3600) + (minutes * 60) + seconds)
        self._initial_ms = total_seconds * 1000
        self._remaining_ms = self._initial_ms

        formatted = format_countdown(self._remaining_ms)
        self.time_updated.emit(formatted)
        return formatted

    def get_formatted_time(self) -> str:
        """คืนค่าเวลาที่เหลือปัจจุบันในรูปแบบ 00:00:00"""
        return format_countdown(self._remaining_ms)

    def start(self) -> None:
        """เริ่มหรือนับถอยหลังต่อ"""
        if not self._is_running and self._remaining_ms > 0:
            self._is_running = True
            self.timer.start()

    def stop(self) -> str:
        """หยุดนับถอยหลังชั่วคราว (Pause)"""
        if self._is_running:
            self._is_running = False
            self.timer.stop()
        return self.get_formatted_time()

    def reset(self) -> str:
        """รีเซ็ตกลับไปยังเวลาเริ่มต้นที่ตั้งไว้"""
        self.timer.stop()
        self._is_running = False
        self._remaining_ms = self._initial_ms

        formatted = format_countdown(self._remaining_ms)
        self.time_updated.emit(formatted)
        return formatted

    def _on_tick(self) -> None:
        """ลดเวลาลงทีละ 100ms และตรวจสอบเมื่อครบ 0"""
        self._remaining_ms -= 100

        if self._remaining_ms <= 0:
            self._remaining_ms = 0
            self._is_running = False
            self.timer.stop()

            self.time_updated.emit("00:00:00")
            QApplication.beep()  # ส่งเสียงแจ้งเตือนของระบบ
            self.finished.emit("หมดเวลาแล้ว! (Time's up!)")
        else:
            self.time_updated.emit(self.get_formatted_time())


class _WeatherWorker(QThread):
    """Thread แยกสำหรับดึงข้อมูล API เพื่อไม่ให้หน้าจอ UI ค้างระหว่างรอเน็ต"""
    result_ready = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    def __init__(self, latitude: float, longitude: float, city_name: str):
        super().__init__()
        self.latitude = latitude
        self.longitude = longitude
        self.city_name = city_name

    def run(self):
        try:
            url = (
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={self.latitude}&longitude={self.longitude}&current_weather=true"
            )
            response = requests.get(url, timeout=6)
            response.raise_for_status()
            data = response.json().get("current_weather", {})

            temp = data.get("temperature")
            wind = data.get("windspeed")

            result = {
                "city": self.city_name,
                "temperature": temp,
                "windspeed": wind,
                "summary": f"{self.city_name}: {temp}°C (ลม {wind} km/h)"
            }
            self.result_ready.emit(result)
        except Exception as e:
            self.error_occurred.emit(f"ไม่สามารถดึงข้อมูลสภาพอากาศได้: {e}")


class WeatherLogic(QObject):
    """
    Person 2 (Part 2): Weather API Logic (Open-Meteo)
    ค่าเริ่มต้นอยู่ที่ ศาลายา / นครปฐม ตามโจทย์ของกลุ่ม
    """

    # ส่งข้อมูลสภาพอากาศกลับไปให้ UI (dict และข้อความสรุป)
    weather_updated = pyqtSignal(dict)
    weather_text_updated = pyqtSignal(str)
    weather_error = pyqtSignal(str)

    # พิกัด ศาลายา อ.พุทธมณฑล จ.นครปฐม
    DEFAULT_LAT = 13.7946
    DEFAULT_LON = 100.3235
    DEFAULT_CITY = "ศาลายา, นครปฐม"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._worker = None

    def fetch_weather(
        self,
        latitude: float = DEFAULT_LAT,
        longitude: float = DEFAULT_LON,
        city_name: str = DEFAULT_CITY
    ) -> None:
        """สั่งดึงข้อมูลสภาพอากาศปัจจุบันแบบ Asynchronous (ไม่ทำให้แอปค้าง)"""
        if self._worker is not None and self._worker.isRunning():
            return

        self.weather_text_updated.emit(f"กำลังโหลดสภาพอากาศ ({city_name})...")
        self._worker = _WeatherWorker(latitude, longitude, city_name)
        self._worker.result_ready.connect(self._handle_success)
        self._worker.error_occurred.connect(self.weather_error.emit)
        self._worker.start()

    def _handle_success(self, data: dict) -> None:
        self.weather_updated.emit(data)
        self.weather_text_updated.emit(data["summary"])


# ทดสอบการทำงานของไฟล์ extra_logic.py แบบเดี่ยวๆ ก่อนส่งขึ้น GitHub
if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)

    # 1. ทดสอบระบบนับถอยหลัง 3 วินาที
    cd = CountdownLogic()
    cd.time_updated.connect(lambda t: print("Countdown:", t))
    cd.finished.connect(lambda msg: print("Alert:", msg))
    cd.set_time(hours=0, minutes=0, seconds=3)
    cd.start()

    # 2. ทดสอบดึงสภาพอากาศ ศาลายา / นครปฐม
    weather = WeatherLogic()
    weather.weather_text_updated.connect(lambda text: print("Weather:", text))
    weather.weather_error.connect(lambda err: print("Error:", err))
    weather.fetch_weather()

    QTimer.singleShot(4500, app.quit)
    sys.exit(app.exec_())