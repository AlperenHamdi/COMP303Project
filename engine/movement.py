import math

from engine.player import Player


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

def move_player(player, forward, strafe, dt):
    dx, dy = compute_move(player, forward, strafe, dt)
    player.x += dx
    player.y += dy
