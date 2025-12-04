import sys
from PyQt6.QtWidgets import QApplication
from ui_mainwindow import MainWindow
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Rick Morty")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()