import math                                              # YENI
import pygame

from level.loader import load_level
from engine.map_renderer import draw_map
from engine.player import Player                         # YENI
from engine.movement import move_player                  # YENI
from engine.input_handler import InputHandler            # YENI


SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
TILE_SIZE = 70                                           # YENI


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    pygame.display.set_caption("COMP303 Project")

    clock = pygame.time.Clock()

    level = load_level("levels/example.json")

    spawn = level["player"]                                          # YENI
    player = Player(spawn["x"], spawn["y"],                          # YENI
                    math.radians(spawn.get("angle", 0)))             # YENI
    input_handler = InputHandler()                                   # YENI
    input_handler.lock_mouse()                                       # YENI

    running = True

    while running:
        dt = clock.tick(FPS) / 1000                                  # YENI

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            input_handler.handle_event(event)                        # YENI

        forward, strafe, turn = input_handler.get_intent(player, dt)  # YENI
        player.rotate(turn)                                           # YENI
        move_player(player, level["map"], forward, strafe, dt)        # YENI

        # Gecici: draw_map oyuncuyu level["player"]'dan okuyor     # YENI
        level["player"]["x"] = player.x                              # YENI
        level["player"]["y"] = player.y                              # YENI

        screen.fill((20, 20, 25))

        draw_map(screen, level)
        draw_direction(screen, level, player)                        # YENI

        pygame.display.flip()

    pygame.quit()


def draw_direction(screen, level, player):                           # YENI
    offset_x = (SCREEN_WIDTH - level["width"] * TILE_SIZE) // 2      # YENI
    offset_y = (SCREEN_HEIGHT - level["height"] * TILE_SIZE) // 2    # YENI
    start_x = offset_x + player.x * TILE_SIZE                        # YENI
    start_y = offset_y + player.y * TILE_SIZE                        # YENI
    dir_x, dir_y = player.direction()                                # YENI
    end = (start_x + dir_x * 25, start_y + dir_y * 25)               # YENI
    pygame.draw.line(screen, (255, 220, 80), (start_x, start_y), end, 3)  # YENI


if __name__ == "__main__":
    main()