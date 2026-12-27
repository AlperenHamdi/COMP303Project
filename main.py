import os
from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication

from editor.main_window import MainWindow


def get_base_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def main():
    base_dir = get_base_dir()
    if getattr(sys, "frozen", False):
        os.chdir(base_dir)

    if len(sys.argv) >= 3 and sys.argv[1] == "--play":
        from game import run_game

        run_game(sys.argv[2])
        return 0

    app = QApplication(sys.argv)

    default_level = base_dir / "levels" / "example.json"
    if len(sys.argv) > 1:
        initial_level = sys.argv[1]
    elif default_level.is_file():
        initial_level = str(default_level)
    else:
        initial_level = None

    window = MainWindow(initial_level_path=initial_level)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
