from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication

from editor.main_window import MainWindow


DEFAULT_LEVEL = Path(__file__).resolve().parent / "levels" / "example.json"


def main():
    app = QApplication(sys.argv)

    if len(sys.argv) > 1:
        initial_level = sys.argv[1]
    elif DEFAULT_LEVEL.is_file():
        initial_level = str(DEFAULT_LEVEL)
    else:
        initial_level = None

    window = MainWindow(initial_level_path=initial_level)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
