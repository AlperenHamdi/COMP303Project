import math
import pygame

from level.loader import load_level
from engine.map_renderer import draw_map
from engine.player import Player
from engine.movement import move_player
from engine.input_handler import InputHandler


SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
TILE_SIZE = 70


def run_game(level_path="levels/example.json"):
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("COMP303 Project")
    clock = pygame.time.Clock()

    level = load_level(level_path)

    spawn = level["player"]
    player = Player(spawn["x"], spawn["y"], math.radians(spawn.get("angle", 0)))
    input_handler = InputHandler()
    input_handler.lock_mouse()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            input_handler.handle_event(event)

        forward, strafe, turn = input_handler.get_intent(player, dt)
        player.rotate(turn)
        move_player(player, level["map"], forward, strafe, dt)

        # Gecici: draw_map oyuncuyu level["player"]'dan okuyor
        level["player"]["x"] = player.x
        level["player"]["y"] = player.y

        screen.fill((20, 20, 25))
        draw_map(screen, level)
        draw_direction(screen, level, player)
        pygame.display.flip()

    pygame.quit()


def draw_direction(screen, level, player):
    offset_x = (SCREEN_WIDTH - level["width"] * TILE_SIZE) // 2
    offset_y = (SCREEN_HEIGHT - level["height"] * TILE_SIZE) // 2
    start_x = offset_x + player.x * TILE_SIZE
    start_y = offset_y + player.y * TILE_SIZE
    dir_x, dir_y = player.direction()
    end = (start_x + dir_x * 25, start_y + dir_y * 25)
    pygame.draw.line(screen, (255, 220, 80), (start_x, start_y), end, 3)


if __name__ == "__main__":
    run_game()