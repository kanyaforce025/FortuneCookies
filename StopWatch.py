import csv
from datetime import datetime
from PyQt5.QtCore import QObject, QTimer, QElapsedTimer, pyqtSignal


def format_time(total_ms: int) -> str:
    """Convert milliseconds into 00:00:00.0 (HH:MM:SS.d) format."""
    if total_ms < 0:
        total_ms = 0

    hours = total_ms // 3_600_000
    minutes = (total_ms % 3_600_000) // 60_000
    seconds = (total_ms % 60_000) // 1_000
    tenths = (total_ms % 1_000) // 100

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{tenths}"


class StopwatchLogic(QObject):
    """
    Person 1: Core Stopwatch Logic & CSV Export
    Designed to be imported into main.py by Person 3.
    """

    # Emits formatted time string ("00:00:00.0") every tick for the UI label
    time_updated = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer(self)
        self.timer.setInterval(10)  # 10ms tick per workbook specification
        self.timer.timeout.connect(self._on_tick)

        self._elapsed_timer = QElapsedTimer()
        self._accumulated_ms = 0
        self._is_running = False
        self.records = []  # Stores recorded stop/lap statistics

    def _on_tick(self) -> None:
        """Update and emit the formatted time on each timer tick."""
        self.time_updated.emit(self.get_formatted_time())

    def get_elapsed_ms(self) -> int:
        """Return total elapsed time in milliseconds."""
        if self._is_running:
            return self._accumulated_ms + self._elapsed_timer.elapsed()
        return self._accumulated_ms

    def get_formatted_time(self) -> str:
        """Return current elapsed time formatted as 00:00:00.0."""
        return format_time(self.get_elapsed_ms())

    def start(self) -> None:
        """Start or resume the stopwatch."""
        if not self._is_running:
            self._elapsed_timer.start()
            self._is_running = True
            self.timer.start()

    def stop(self, record_stop: bool = True) -> str:
        """
        Pause/stop the stopwatch and optionally log the stop time to records.
        Returns the formatted time at the moment it stopped.
        """
        if self._is_running:
            self._accumulated_ms += self._elapsed_timer.elapsed()
            self._is_running = False
            self.timer.stop()

            current_str = self.get_formatted_time()
            self.time_updated.emit(current_str)

            if record_stop and self._accumulated_ms > 0:
                self.record_time(note="Stop")

            return current_str

        return self.get_formatted_time()

    def reset(self, clear_records: bool = False) -> str:
        """
        Stop the stopwatch and reset elapsed time to 00:00:00.0.
        Set clear_records=True if you also want to wipe saved statistics.
        """
        self.timer.stop()
        self._is_running = False
        self._accumulated_ms = 0

        if clear_records:
            self.records.clear()

        default_str = "00:00:00.0"
        self.time_updated.emit(default_str)
        return default_str

    def record_time(self, note: str = "Lap") -> dict:
        """Record the current stopwatch time into the statistics list."""
        entry = {
            "round": len(self.records) + 1,
            "type": note,
            "elapsed_time": self.get_formatted_time(),
            "elapsed_ms": self.get_elapsed_ms(),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.records.append(entry)
        return entry

    def clear_records(self) -> None:
        """Clear all saved time records without affecting the running timer."""
        self.records.clear()

    def export_to_csv(self, file_path: str = "stopwatch_records.csv") -> str:
        """
        Export recorded statistics to a .csv file readable in Microsoft Excel.
        Returns the saved file path.
        """
        # utf-8-sig adds a BOM so Microsoft Excel displays Thai text cleanly
        with open(file_path, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ลำดับ (Round)", "ประเภท (Type)", "เวลาที่บันทึก (Time)", "วัน-เวลาที่บันทึก (Timestamp)"])

            for item in self.records:
                writer.writerow([
                    item["round"],
                    item["type"],
                    item["elapsed_time"],
                    item["timestamp"],
                ])

        return file_path


# Quick standalone test when running this file directly
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)
    sw = StopwatchLogic()

    sw.start()
    QTimer.singleShot(1250, lambda: print("Stopped at:", sw.stop()))
    QTimer.singleShot(1500, lambda: print("Exported to:", sw.export_to_csv()))
    QTimer.singleShot(1800, app.quit)

    sys.exit(app.exec_())