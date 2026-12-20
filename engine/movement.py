import math

from engine.constants import DOOR_TILE_ID
from engine.player import Player

MAX_DT = 0.1


def is_wall(game_map, x, y):
    cell_x = math.floor(x)
    cell_y = math.floor(y)

    if cell_y < 0 or cell_y >= len(game_map):
        return True
    if cell_x < 0 or cell_x >= len(game_map[0]):
        return True

    return game_map[cell_y][cell_x] != 0

def can_stand(game_map, x, y, radius):
    for offset_x in (-radius, radius):
        for offset_y in (-radius, radius):
            if is_wall(game_map, x + offset_x, y + offset_y):
                return False
    return True



def compute_move(player, forward, strafe, dt, speed_multiplier=1.0):
    dir_x, dir_y = player.direction()
    right_x, right_y = player.right()

    move_x = dir_x * forward + right_x * strafe
    move_y = dir_y * forward + right_y * strafe

    length = math.hypot(move_x, move_y)
    if length == 0:
        return 0.0, 0.0

    move_x /= length
    move_y /= length

    distance = player.move_speed * speed_multiplier * dt
    return move_x * distance, move_y * distance

def move_player(player, game_map, forward, strafe, dt, speed_multiplier=1.0):
    dt = min(dt, MAX_DT)
    dx, dy = compute_move(player, forward, strafe, dt, speed_multiplier)

    if can_stand(game_map, player.x + dx, player.y, player.radius):
        player.x += dx

    if can_stand(game_map, player.x, player.y + dy, player.radius):
        player.y += dy


def find_touched_tile(game_map, x, y, radius, target_tile=DOOR_TILE_ID, margin=0.08):
    """Return `(row, col)` if the player's reach touches `target_tile`, else `None`."""
    height = len(game_map)
    width = len(game_map[0]) if height else 0
    reach = radius + margin

    for offset_y in (-reach, 0.0, reach):
        for offset_x in (-reach, 0.0, reach):
            cell_x = math.floor(x + offset_x)
            cell_y = math.floor(y + offset_y)
            if 0 <= cell_y < height and 0 <= cell_x < width:
                if game_map[cell_y][cell_x] == target_tile:
                    return (cell_y, cell_x)
    return None
