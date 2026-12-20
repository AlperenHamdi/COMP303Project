from level.loader import resolve_door_target
from engine.movement import find_touched_tile
from engine.constants import DOOR_TILE_ID
from engine.player import Player
from game import try_door_transition


def test_existing_door_target(tmp_path):

    target = tmp_path / "target.json"
    target.write_text("{}")

    result = resolve_door_target(str(target))

    assert result == target


def test_missing_door_target(tmp_path):

    target = tmp_path / "missing.json"

    result = resolve_door_target(str(target))

    assert result is None


def test_door_contact():

    game_map = [
        [1, 1, 1],
        [1, 0, 99],
        [1, 1, 1]
    ]

    result = find_touched_tile(
        game_map, 1.75, 1.5, 0.2, DOOR_TILE_ID
    )

    assert result == (1, 2)


def test_invalid_door_transition(tmp_path):

    target = tmp_path / "invalid.json"
    target.write_text("{}")

    level = {
        "map": [
            [1, 1, 1],
            [1, 0, 99],
            [1, 1, 1]
        ],
        "door_target": str(target)
    }

    player = Player(1.75, 1.5)

    result = try_door_transition(
        level, player, None, None
    )

    assert result is None