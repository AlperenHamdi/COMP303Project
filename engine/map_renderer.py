import pygame


WALL_COLOR = (110, 110, 120)
FLOOR_COLOR = (35, 35, 40)
GRID_COLOR = (70, 70, 75)
PLAYER_COLOR = (255, 80, 80)


def draw_map(surface, level, tile_size=70):
    game_map = level["map"]

    height = level["height"]
    width = level["width"]

    screen_width, screen_height = surface.get_size()

    map_pixel_width = width * tile_size
    map_pixel_height = height * tile_size

    offset_x = (screen_width - map_pixel_width) // 2
    offset_y = (screen_height - map_pixel_height) // 2

    for y, row in enumerate(game_map):
        for x, cell in enumerate(row):

            color = WALL_COLOR if cell == 1 else FLOOR_COLOR

            rect = pygame.Rect(
                offset_x + x * tile_size,
                offset_y + y * tile_size,
                tile_size,
                tile_size
            )

            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, GRID_COLOR, rect, 1)

    player = level["player"]

    player_x = offset_x + player["x"] * tile_size
    player_y = offset_y + player["y"] * tile_size

    pygame.draw.circle(
        surface,
        PLAYER_COLOR,
        (int(player_x), int(player_y)),
        8
    )