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


def test_clear_level_removes_walls_and_player(app):
    window = MainWindow()

    window.grid.walls.add((2, 3))
    window.grid.walls.add((4, 5))
    window.grid.player_position = (6, 7)
    window.grid.player_direction = "left"

    window.clear_level()

    assert window.grid.walls == set()
    assert window.grid.player_position is None
    assert window.grid.player_direction == "right"

    window.close()


def test_select_wall_tool(app):
    window = MainWindow()

    window.select_player_tool()
    assert window.grid.current_tool == "player"

    window.select_wall_tool()

    assert window.grid.current_tool == "wall"
    assert window.wall_button.isChecked()
    assert not window.player_button.isChecked()

    window.close()


def test_select_player_tool(app):
    window = MainWindow()

    window.select_player_tool()

    assert window.grid.current_tool == "player"
    assert window.player_button.isChecked()
    assert not window.wall_button.isChecked()

    window.close()


def test_player_direction_buttons(app):
    window = MainWindow()

    window.set_player_direction("up")
    assert window.grid.player_direction == "up"

    window.set_player_direction("down")
    assert window.grid.player_direction == "down"

    window.set_player_direction("left")
    assert window.grid.player_direction == "left"

    window.set_player_direction("right")
    assert window.grid.player_direction == "right"

    window.close()


def test_level_data_supports_no_player(app):
    window = MainWindow()

    window.grid.walls.add((2, 3))
    window.grid.player_position = None
    window.grid.player_direction = "right"

    level_data = {
        "rows": window.grid.rows,
        "columns": window.grid.columns,
        "walls": [
            [row, column]
            for row, column in sorted(window.grid.walls)
        ],
        "player": {
            "position": None,
            "direction": window.grid.player_direction
        }
    }

    assert level_data["player"]["position"] is None

    window.close()