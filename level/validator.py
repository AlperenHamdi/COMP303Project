
import math


def is_valid_number(value):
    """Check whether a value is a finite number."""

    if type(value) not in (int, float):
        return False

    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def validate_level(level):
    """Validate a level in the engine's JSON format."""

    
    if not isinstance(level, dict):
        raise ValueError("Level must be a dictionary.")

    
    required_fields = [
        "name",
        "width",
        "height",
        "player",
        "map",
    ]

    for field in required_fields:
        if field not in level:
            raise ValueError(f"Missing level field: {field}")

   
    name = level["name"]

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Level name must be a non-empty string.")

   
    width = level["width"]
    height = level["height"]

    if type(width) is not int or width <= 0:
        raise ValueError("Width must be a positive integer.")

    if type(height) is not int or height <= 0:
        raise ValueError("Height must be a positive integer.")

   
    game_map = level["map"]

    if not isinstance(game_map, list):
        raise ValueError("Map must be a list.")

    if len(game_map) != height:
        raise ValueError(
            "Map height does not match its definition."
        )

    for row_index, row in enumerate(game_map):

        if not isinstance(row, list):
            raise ValueError(
                f"Map row {row_index} must be a list."
            )

        if len(row) != width:
            raise ValueError(
                "Map width does not match its definition."
            )

        for col_index, cell in enumerate(row):

            if type(cell) is not int or cell < 0:
                raise ValueError(
                    f"Invalid map cell: {cell} "
                    f"at ({row_index}, {col_index})"
                )


    player = level["player"]

    if not isinstance(player, dict):
        raise ValueError("Player must be a dictionary.")

    if "x" not in player or "y" not in player:
        raise ValueError("Player position is missing.")

    player_x = player["x"]
    player_y = player["y"]

   
    if not is_valid_number(player_x):
        raise ValueError("Player x must be a finite number.")

    if not is_valid_number(player_y):
        raise ValueError("Player y must be a finite number.")

   
    if not (0 <= player_x < width and
            0 <= player_y < height):

        raise ValueError(
            "Player position is outside the map."
        )

   
    col = int(player_x)
    row = int(player_y)

    if game_map[row][col] != 0:
        raise ValueError(
            "Player cannot start inside a wall."
        )

   
    angle = player.get("angle", 0)

    if not is_valid_number(angle):
        raise ValueError(
            "Player angle must be a finite number."
        )

  
    textures = level.get("textures", {})

    if not isinstance(textures, dict):
        raise ValueError("Textures must be a dictionary.")

    for tile_id, texture_path in textures.items():

        if (
            not isinstance(tile_id, str)
            or not tile_id.isascii()
            or not tile_id.isdecimal()
            or tile_id.startswith("0")
        ):
            raise ValueError(
                f"Invalid texture tile ID: {tile_id}"
            )

        if (
            not isinstance(texture_path, str)
            or not texture_path.strip()
        ):
            raise ValueError(
                f"Invalid texture path for tile {tile_id}."
            )

    door_target = level.get("door_target")

    if door_target is not None:
        if not isinstance(door_target, str):
            raise ValueError(
                "Door target must be a string or None."
            )

def validate_editor_level(data, allow_draft=False):

    if not isinstance(data, dict):
        raise ValueError("Invalid editor data")
    
    for field in ["rows", "columns", "walls", "player"]:
        if field not in data:
            raise ValueError(f"Missing field: {field}")

    rows = data["rows"]
    columns = data["columns"]
    walls = data["walls"]
    player = data["player"]

    if type(rows) != int or type(columns) != int:
        raise ValueError("Invalid grid size")

    if rows <= 0 or columns <= 0:
        raise ValueError("Invalid grid size")

    for row, col in walls:

        if type(row) != int or type(col) != int:
            raise ValueError("Invalid wall coordinates")

        if not (0 <= row < rows and 0 <= col < columns):
            raise ValueError("Wall is outside the map")
        
    direction = player.get("direction", "right")

    if direction not in ["up", "down", "left", "right"]:
        raise ValueError("Invalid player direction")
    
    position = player["position"]

    if position is None:

        if allow_draft:
            return

        raise ValueError("Player position is missing")

    player_row, player_col = position

    if type(player_row) != int or type(player_col) != int:
        raise ValueError("Invalid player coordinates")

    if not (0 <= player_row < rows and 0 <= player_col < columns):
        raise ValueError("Player is outside the map")

    for row, col in walls:

        if player_row == row and player_col == col:
            raise ValueError("Player cannot start inside a wall")