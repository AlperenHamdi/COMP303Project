import json
from pathlib import Path

from level.validator import validate_level, validate_editor_level


DIRECTION_ANGLES = {
    "right": 0,
    "down": 90,
    "left": 180,
    "up": 270,
}


def load_level(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Level file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        level = json.load(file)

    if "rows" in level and "columns" in level and "walls" in level:
        level = convert_editor_level(level, name=file_path.stem)

    validate_level(level)

    return level


def convert_editor_level(data, name="Editor Level"):
    validate_editor_level(data)
    height = data["rows"]
    width = data["columns"]
    game_map = [[0 for _ in range(width)] for _ in range(height)]
    raw_wall_types = data.get("wall_types", {})

    for row, col in data["walls"]:
        if 0 <= row < height and 0 <= col < width:
            wall_id = raw_wall_types.get(f"{row},{col}", 1)
            game_map[row][col] = int(wall_id)

    player_data = data.get("player") or {}
    pos = player_data.get("position")
    if pos is None:
        raise ValueError("Player position is missing.")

    row, col = pos
    direction = player_data.get("direction", "right")
    angle = DIRECTION_ANGLES.get(direction, 0)

    return {
        "name": name,
        "width": width,
        "height": height,
        "player": {
            "x": col + 0.5,
            "y": row + 0.5,
            "angle": angle,
        },
        "map": game_map,
        "textures": dict(data.get("textures") or {"1": "brick.png"}),
        "door_target": data.get("door_target"),
    }


def angle_to_direction(angle_deg):
    """Map an angle in degrees to the closest editor cardinal direction."""
    normalized = angle_deg % 360
    best_dir = "right"
    best_diff = 360.0
    for direction, target in DIRECTION_ANGLES.items():
        diff = abs((normalized - target + 180) % 360 - 180)
        if diff < best_diff:
            best_diff = diff
            best_dir = direction
    return best_dir


def to_editor_level(level):
    """Convert an engine-format level dict into editor grid fields."""
    validate_level(level)
    height = level["height"]
    width = level["width"]
    walls = set()
    wall_types = {}
    for row_idx, row in enumerate(level["map"]):
        for col_idx, cell in enumerate(row):
            if cell != 0:
                walls.add((row_idx, col_idx))
                wall_types[(row_idx, col_idx)] = cell

    player = level["player"]
    player_position = (int(player["y"]), int(player["x"]))
    player_direction = angle_to_direction(player.get("angle", 0))
    return {
        "rows": height,
        "columns": width,
        "walls": walls,
        "wall_types": wall_types,
        "textures": dict(level.get("textures", {})),
        "door_target": level.get("door_target"),
        "player_position": player_position,
        "player_direction": player_direction,
    }


def resolve_door_target(door_target, current_level_path=None, levels_dir="levels"):
    """Resolve a configured `door_target` string to an existing level Path, or None."""
    if not door_target:
        return None

    target_path = Path(door_target)
    candidates = [target_path]
    if current_level_path is not None:
        candidates.append(Path(current_level_path).resolve().parent / target_path)
    candidates.append(Path(levels_dir) / target_path)
    candidates.append(Path(levels_dir) / target_path.name)

    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def load_level_for_editor(file_path):

    file_path = Path(file_path)

    with file_path.open("r", encoding="utf-8") as file:
        level = json.load(file)

    if not isinstance(level, dict):
        raise ValueError("Invalid level data")

    if "rows" in level and "columns" in level:

        validate_editor_level(level, allow_draft=True)

        if level["player"]["position"] is not None:
            converted_level = convert_editor_level(level)
            validate_level(converted_level)

    else:
        validate_level(level)

    return level