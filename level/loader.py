import json
from pathlib import Path


def load_level(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Level file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        level = json.load(file)

    validate_level(level)

    return level


def validate_level(level):
    required_fields = [
        "name",
        "width",
        "height",
        "player",
        "map"
    ]

    for field in required_fields:
        if field not in level:
            raise ValueError(f"Missing level field: {field}")

    width = level["width"]
    height = level["height"]
    game_map = level["map"]

    if len(game_map) != height:
        raise ValueError("Map height does not match its definition.")

    for row in game_map:
        if len(row) != width:
            raise ValueError("Map width does not match its definition.")

        for cell in row:
            if cell not in (0, 1):
                raise ValueError(f"Invalid map cell: {cell}")

    player = level["player"]

    if "x" not in player or "y" not in player:
        raise ValueError("Player position is missing.")

    player_x = int(player["x"])
    player_y = int(player["y"])

    if not (0 <= player_x < width and 0 <= player_y < height):
        raise ValueError("Player position is outside the map.")

    if game_map[player_y][player_x] != 0:
        raise ValueError("Player cannot start inside a wall.")