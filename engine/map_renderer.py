import pygame

from engine.constants import DOOR_TILE_ID


WALL_COLOR = (110, 110, 120)
DOOR_COLOR = (235, 175, 55)
FLOOR_COLOR = (35, 35, 40)
GRID_COLOR = (70, 70, 75)
PLAYER_COLOR = (255, 80, 80)

MINIMAP_WALL_COLORS = {
    1: (165, 96, 82),
    2: (135, 142, 156),
    DOOR_TILE_ID: DOOR_COLOR,
}


def compute_fit_tile_size(surface, level, max_tile=70, padding=40):
    """Compute a tile size that fits the entire level inside `surface`."""
    screen_width, screen_height = surface.get_size()
    avail_w = max(1, screen_width - padding * 2)
    avail_h = max(1, screen_height - padding * 2)
    fit_w = avail_w // max(1, level["width"])
    fit_h = avail_h // max(1, level["height"])
    return max(4, min(max_tile, fit_w, fit_h))


def draw_map(surface, level, tile_size=None):
    game_map = level["map"]

    height = level["height"]
    width = level["width"]

    if tile_size is None:
        tile_size = compute_fit_tile_size(surface, level)

    screen_width, screen_height = surface.get_size()

    map_pixel_width = width * tile_size
    map_pixel_height = height * tile_size

    offset_x = (screen_width - map_pixel_width) // 2
    offset_y = (screen_height - map_pixel_height) // 2

    for y, row in enumerate(game_map):
        for x, cell in enumerate(row):

            if cell == DOOR_TILE_ID:
                color = DOOR_COLOR
            elif cell != 0:
                color = WALL_COLOR
            else:
                color = FLOOR_COLOR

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
        max(4, min(8, tile_size // 4))
    )


def draw_minimap(
    surface,
    level,
    player,
    hits=None,
    pos=(16, 16),
    tile_size=None,
    max_width=220,
    max_height=165,
):
    """Draw a compact top-down minimap overlay with accurate raycast FOV cone."""
    game_map = level["map"]
    height = level["height"]
    width = level["width"]

    if tile_size is None:
        tile_size = max(4, min(18, max_width // max(1, width), max_height // max(1, height)))

    map_w = width * tile_size
    map_h = height * tile_size
    ox, oy = pos

    overlay = pygame.Surface((map_w + 8, map_h + 8), pygame.SRCALPHA)
    overlay.fill((12, 14, 20, 200))
    surface.blit(overlay, (ox - 4, oy - 4))
    pygame.draw.rect(surface, (90, 95, 115), (ox - 4, oy - 4, map_w + 8, map_h + 8), 1)

    for y, row in enumerate(game_map):
        for x, cell in enumerate(row):
            if cell != 0:
                color = MINIMAP_WALL_COLORS.get(cell, (140, 145, 160))
            else:
                color = (35, 38, 48)
            rect = pygame.Rect(ox + x * tile_size, oy + y * tile_size, tile_size, tile_size)
            pygame.draw.rect(surface, color, rect)
            if tile_size >= 8:
                pygame.draw.rect(surface, (55, 58, 70), rect, 1)

    px = ox + player.x * tile_size
    py = oy + player.y * tile_size

    if hits:
        # Use every cast ray so the visibility polygon follows wall corners accurately
        cone_points = [(px - ox + 4, py - oy + 4)]
        for hit in hits:
            cone_points.append((hit.hit_x * tile_size + 4, hit.hit_y * tile_size + 4))
        if len(cone_points) >= 3:
            cone_surface = pygame.Surface((map_w + 8, map_h + 8), pygame.SRCALPHA)
            pygame.draw.polygon(cone_surface, (255, 220, 90, 70), cone_points)
            surface.blit(cone_surface, (ox - 4, oy - 4))

    dir_x, dir_y = player.direction()
    pygame.draw.line(
        surface,
        (255, 220, 80),
        (px, py),
        (px + dir_x * max(8, tile_size * 0.9), py + dir_y * max(8, tile_size * 0.9)),
        2,
    )
    pygame.draw.circle(surface, PLAYER_COLOR, (int(px), int(py)), max(3, tile_size // 3))
