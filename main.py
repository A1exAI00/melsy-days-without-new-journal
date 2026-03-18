import sys
import os
from datetime import datetime, date

from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QKeyEvent, QMouseEvent


class JournalTracker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.entry_file = os.path.join(
            os.path.expanduser("~/Desktop"), "journal_entries.txt"
        )
        self.init_ui()
        self.load_entries()
        self.setup_close_timer()

    def init_ui(self):
        # Make window borderless and always on top
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)

        # Set window to full screen
        self.showFullScreen()

        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Create label
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)

        # Set large font
        font = QFont()
        font.setPointSize(48)
        font.setBold(True)
        self.label.setFont(font)

        # Add label to layout
        layout.addWidget(self.label)

        # Set dark background with light text for better visibility
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #2b2b2b;
            }
            QLabel {
                color: #ffffff;
            }
        """
        )

    def setup_close_timer(self):
        # Timer to check for inactivity (used for mouse movement)
        self.inactivity_timer = QTimer()
        self.inactivity_timer.setSingleShot(True)
        self.inactivity_timer.timeout.connect(self.check_mouse_stopped)

        # Store last mouse position
        self.last_mouse_pos = None

    def load_entries(self):
        """Load entries from file and update display"""
        entries = []

        # Check if file exists
        if not os.path.exists(self.entry_file):
            # Create file with today's date
            entries = [date.today()]
            self.save_entries(entries)
        else:
            # Read existing entries
            try:
                with open(self.entry_file, "r") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            try:
                                entry_date = datetime.strptime(line, "%Y-%m-%d").date()
                                entries.append(entry_date)
                            except ValueError:
                                # Skip invalid dates
                                continue

                # Sort entries
                entries.sort()

                # If no entries, add today
                if not entries:
                    entries = [date.today()]
                    self.save_entries(entries)

            except Exception as e:
                print(f"Error reading file: {e}")
                entries = [date.today()]
                self.save_entries(entries)

        self.entries = entries
        self.update_display()

    def save_entries(self, entries=None):
        """Save entries to file"""
        if entries is None:
            entries = self.entries

        try:
            with open(self.entry_file, "w") as f:
                for entry_date in entries:
                    f.write(entry_date.strftime("%Y-%m-%d") + "\n")
        except Exception as e:
            print(f"Error saving file: {e}")

    def update_display(self):
        """Update the label with days since last entry"""
        if self.entries:
            last_entry = max(self.entries)
            days_since = (date.today() - last_entry).days
            self.label.setText(f"Дней без нового журнала: {days_since}")
        else:
            self.label.setText("Дней без нового журнала: 0")

    def add_new_entry(self):
        """Add today's date as a new entry"""
        today = date.today()

        # Check if today is already in entries
        if today not in self.entries:
            self.entries.append(today)
            self.entries.sort()
            self.save_entries()
            self.update_display()

    def keyPressEvent(self, event: QKeyEvent):
        """Handle key press events"""
        key = event.key()

        # Check if key is zero (Qt.Key_0)
        if key == Qt.Key_0:
            self.add_new_entry()
        else:
            # Any other key closes the window
            self.close()

    def mousePressEvent(self, event: QMouseEvent):
        """Handle mouse press events"""
        self.close()

    def mouseMoveEvent(self, event: QMouseEvent):
        """Handle mouse movement"""
        # Close on mouse movement
        self.close()

    def check_mouse_stopped(self):
        """This method is not needed but kept for compatibility"""
        pass


def main():
    app = QApplication(sys.argv)

    # Create and show the tracker
    tracker = JournalTracker()
    tracker.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
