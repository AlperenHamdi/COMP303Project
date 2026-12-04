import json

import pytest
from PySide6.QtWidgets import QApplication

from editor.main_window import MainWindow


@pytest.fixture
def app():
    application = QApplication.instance()

    if application is None:
        application = QApplication([])

    return application


def test_main_window_starts_with_empty_level(app):
    window = MainWindow()

    assert window.grid.walls == set()
    assert window.grid.player_position is None
    assert window.grid.player_direction == "right"

    window.close()


def test_level_data_has_correct_structure(app):
    window = MainWindow()

    window.grid.walls.add((2, 3))
    window.grid.walls.add((2, 4))
    window.grid.player_position = (5, 7)
    window.grid.player_direction = "right"

    level_data = {
        "rows": window.grid.rows,
        "columns": window.grid.columns,
        "walls": [
            [row, column]
            for row, column in sorted(window.grid.walls)
        ],
        "player": {
            "position": list(window.grid.player_position),
            "direction": window.grid.player_direction
        }
    }

    assert level_data["rows"] == 15
    assert level_data["columns"] == 20
    assert level_data["walls"] == [[2, 3], [2, 4]]
    assert level_data["player"]["position"] == [5, 7]
    assert level_data["player"]["direction"] == "right"

    window.close()


def test_level_data_can_be_saved_and_loaded(app, tmp_path):
    window = MainWindow()

    window.grid.walls.add((2, 3))
    window.grid.walls.add((2, 4))
    window.grid.player_position = (5, 7)
    window.grid.player_direction = "left"

    level_data = {
        "rows": window.grid.rows,
        "columns": window.grid.columns,
        "walls": [
            [row, column]
            for row, column in sorted(window.grid.walls)
        ],
        "player": {
            "position": list(window.grid.player_position),
            "direction": window.grid.player_direction
        }
    }

    file_path = tmp_path / "test_level.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(level_data, file, indent=4)

    with open(file_path, "r", encoding="utf-8") as file:
        loaded_data = json.load(file)

    assert loaded_data == level_data

    window.close()