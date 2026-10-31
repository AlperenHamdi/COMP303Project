import pygame

from level.loader import load_level
from engine.map_renderer import draw_map


SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    pygame.display.set_caption("COMP303 Project")

    clock = pygame.time.Clock()

    level = load_level("levels/example.json")

    running = True

    while running:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((20, 20, 25))

        draw_map(screen, level)

        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()