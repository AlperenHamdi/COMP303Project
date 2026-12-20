import pytest

from level.validator import validate_level, validate_editor_level


def create_level():

    return {
        "name": "Test Level",
        "width": 3,
        "height": 3,
        "map": [
            [1, 1, 1],
            [1, 0, 1],
            [1, 1, 1]
        ],
        "player": {
            "x": 1.5,
            "y": 1.5,
            "angle": 0
        }
    }


def test_valid_level():

    level = create_level()

    validate_level(level)


def test_player_outside_map():

    level = create_level()
    level["player"]["x"] = -0.5

    with pytest.raises(ValueError):
        validate_level(level)


def test_player_inside_wall():

    level = create_level()
    level["player"]["x"] = 0.5

    with pytest.raises(ValueError):
        validate_level(level)


def test_valid_editor_level():

    data = {
        "rows": 5,
        "columns": 5,
        "walls": [[1, 3]],
        "player": {
            "position": [2, 2],
            "direction": "right"
        }
    }

    validate_editor_level(data)


def test_invalid_wall_position():

    data = {
        "rows": 5,
        "columns": 5,
        "walls": [[10, 3]],
        "player": {
            "position": [2, 2],
            "direction": "right"
        }
    }

    with pytest.raises(ValueError):
        validate_editor_level(data)