import math

from engine.player import Player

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



def compute_move(player, forward, strafe, dt):
    dir_x, dir_y = player.direction()
    right_x, right_y = player.right()

    move_x = dir_x * forward + right_x * strafe
    move_y = dir_y * forward + right_y * strafe

    length = math.hypot(move_x, move_y)
    if length == 0:
        return 0.0, 0.0

    move_x /= length
    move_y /= length

    distance = player.move_speed * dt
    return move_x * distance, move_y * distance

def move_player(player, game_map, forward, strafe, dt):
    dx, dy = compute_move(player, forward, strafe, dt)

    if can_stand(game_map, player.x + dx, player.y, player.radius):
        player.x += dx

    if can_stand(game_map, player.x, player.y + dy, player.radius):
        player.y += dy
