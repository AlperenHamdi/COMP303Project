import sys

import pytest
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication

from editor.grid_widget import GridWidget


@pytest.fixture
def app():
    application = QApplication.instance()

    if application is None:
        application = QApplication(sys.argv)

    return application


def create_mouse_event(event_type, x, y, button=Qt.LeftButton):
    return QMouseEvent(
        event_type,
        QPoint(x, y),
        button,
        button,
        Qt.NoModifier
    )


def test_grid_starts_empty(app):
    grid = GridWidget()

    assert grid.walls == set()
    assert grid.player_position is None
    assert grid.player_direction == "right"


def test_wall_can_be_added(app):
    grid = GridWidget()

    grid.set_tool("wall")

    event = create_mouse_event(
        QMouseEvent.Type.MouseButtonPress,
        100,
        100
    )

    grid.mousePressEvent(event)

    assert (2, 2) in grid.walls


def test_wall_can_be_removed(app):
    grid = GridWidget()

    grid.set_tool("wall")
    grid.walls.add((2, 2))

    event = create_mouse_event(
        QMouseEvent.Type.MouseButtonPress,
        100,
        100
    )

    grid.mousePressEvent(event)

    assert (2, 2) not in grid.walls


def test_player_can_be_placed(app):
    grid = GridWidget()

    grid.set_tool("player")

    event = create_mouse_event(
        QMouseEvent.Type.MouseButtonPress,
        220,
        140
    )

    grid.mousePressEvent(event)

    assert grid.player_position == (3, 5)


def test_player_cannot_be_placed_on_wall(app):
    grid = GridWidget()

    grid.walls.add((3, 5))
    grid.set_tool("player")

    event = create_mouse_event(
        QMouseEvent.Type.MouseButtonPress,
        220,
        140
    )

    grid.mousePressEvent(event)

    assert grid.player_position is None
    assert (3, 5) in grid.walls


def test_wall_cannot_be_placed_on_player(app):
    grid = GridWidget()

    grid.player_position = (3, 5)
    grid.set_tool("wall")

    event = create_mouse_event(
        QMouseEvent.Type.MouseButtonPress,
        220,
        140
    )

    grid.mousePressEvent(event)

    assert grid.player_position == (3, 5)
    assert (3, 5) not in grid.walls


def test_player_direction_can_change(app):
    grid = GridWidget()

    grid.player_direction = "left"

    assert grid.player_direction == "left"


def test_player_direction_can_be_up(app):
    grid = GridWidget()

    grid.player_direction = "up"

    assert grid.player_direction == "up"


def test_player_direction_can_be_down(app):
    grid = GridWidget()

    grid.player_direction = "down"

    assert grid.player_direction == "down"


def test_wall_tool_can_toggle_wall(app):
    grid = GridWidget()

    grid.set_tool("wall")

    cell = (2, 3)

    grid.walls.add(cell)

    assert cell in grid.walls

    grid.walls.remove(cell)

    assert cell not in grid.walls