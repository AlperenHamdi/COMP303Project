import math
import sys
import pygame

from level.loader import load_level, resolve_door_target
from engine.constants import DOOR_TILE_ID
from engine.map_renderer import compute_fit_tile_size, draw_map, draw_minimap
from engine.player import Player
from engine.movement import find_touched_tile, move_player
from engine.input_handler import CLASSIC_MODE, FPS_MODE, InputHandler
from engine.raycaster import Raycaster
from engine.textures import TextureManager
from engine.renderer3d import Renderer3D
from engine.settings import load_settings

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
TILE_SIZE = 70


def try_door_transition(level, player, current_level_path, texture_manager):

    target_ref = level.get("door_target")

    if not target_ref:
        return None

    if find_touched_tile(
        level["map"],
        player.x,
        player.y,
        player.radius,
        DOOR_TILE_ID
    ) is None:
        return None

    target_path = resolve_door_target(
        target_ref,
        current_level_path=current_level_path
    )

    if target_path is None:
        return None

    try:
        new_level = load_level(target_path)

    except (ValueError, OSError, KeyError, TypeError):
        return None

    spawn = new_level["player"]

    new_player = Player(
        spawn["x"],
        spawn["y"],
        math.radians(spawn.get("angle", 0))
    )

    texture_manager.load_from_level(new_level)

    return new_level, new_player, str(target_path)

def run_game(level_path="levels/example.json"):

    # Load global settings
    settings = load_settings()

    pygame.init()

    # Apply screen settings
    width = settings["screen_width"]
    height = settings["screen_height"]

    flags = pygame.FULLSCREEN if settings["fullscreen"] else 0

    screen = pygame.display.set_mode((width, height), flags)

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 14) or pygame.font.Font(None, 18)

    current_level_path = level_path
    level = load_level(current_level_path)
    pygame.display.set_caption(f"COMP303 Project - {level['name']}")

    spawn = level["player"]
    player = Player(spawn["x"], spawn["y"], math.radians(spawn.get("angle", 0)))

    input_handler = InputHandler(
    mode=settings["control_mode"],
    mouse_sensitivity=settings["mouse_sensitivity"]
)

    if input_handler.mode == FPS_MODE:
     input_handler.lock_mouse()
    else:
     input_handler.unlock_mouse()

    raycaster = Raycaster(fov_degrees=66.0)
    texture_manager = TextureManager()
    texture_manager.load_from_level(level)
    renderer = Renderer3D(raycaster, texture_manager, ray_step=2)

    view_3d = True
    show_minimap = True

    running = True

    while running:

        # Apply FPS settings
        dt = clock.tick(settings["fps"]) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_v:
                    view_3d = not view_3d

                elif event.key == pygame.K_m:
                    show_minimap = not show_minimap

                elif event.key == pygame.K_t:
                    renderer.textured = not renderer.textured

                elif event.key == pygame.K_c:
                    if input_handler.mode == FPS_MODE:
                        input_handler.mode = CLASSIC_MODE
                        input_handler.unlock_mouse()
                    else:
                        input_handler.mode = FPS_MODE
                        input_handler.lock_mouse()

            input_handler.handle_event(event)

        forward, strafe, turn = input_handler.get_intent(player, dt)

        player.rotate(turn)
        speed = input_handler.get_speed_multiplier()
        move_player(player, level["map"], forward, strafe, dt, speed)

        transition = try_door_transition(
            level, player, current_level_path, texture_manager
        )

        if transition is not None:
            level, player, current_level_path = transition
            pygame.display.set_caption(f"COMP303 Project - {level['name']}")

        level["player"]["x"] = player.x
        level["player"]["y"] = player.y

        if view_3d:
            hits = renderer.render(screen, player, level["map"])

            draw_crosshair(screen)

            if show_minimap:
                draw_minimap(screen, level, player, hits=hits)

        else:
            screen.fill((20, 20, 25))

            fit_tile = compute_fit_tile_size(screen, level)

            draw_map(screen, level, tile_size=fit_tile)
            draw_direction(screen, level, player, tile_size=fit_tile)

        draw_hud(screen, font, clock, renderer, input_handler, view_3d)

        pygame.display.flip()

    pygame.quit()
    

def draw_crosshair(screen):
    cx = screen.get_width() // 2
    cy = screen.get_height() // 2
    color = (230, 235, 245)
    pygame.draw.line(screen, color, (cx - 7, cy), (cx + 7, cy), 1)
    pygame.draw.line(screen, color, (cx, cy - 7), (cx, cy + 7), 1)


def draw_hud(screen, font, clock, renderer, input_handler, view_3d):
    mode_label = "3D" if view_3d else "2D"
    tex_label = "Textured" if renderer.textured else "Flat"
    ctrl_label = input_handler.mode.upper()
    info = (
        f"FPS: {clock.get_fps():5.1f} | "
        f"Render: {renderer.last_render_ms:4.1f}ms | "
        f"View[V]: {mode_label} | Tex[T]: {tex_label} | "
        f"Minimap[M] | Ctrl[C]: {ctrl_label}"
    )
    text_surf = font.render(info, True, (240, 240, 245))
    pad_x, pad_y = 10, 6
    box_w = text_surf.get_width() + pad_x * 2
    box_h = text_surf.get_height() + pad_y * 2
    box_x = screen.get_width() - box_w - 12
    box_y = screen.get_height() - box_h - 12

    bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    bg.fill((12, 14, 20, 185))
    screen.blit(bg, (box_x, box_y))
    screen.blit(text_surf, (box_x + pad_x, box_y + pad_y))


def draw_direction(screen, level, player, tile_size=TILE_SIZE):
    screen_w, screen_h = screen.get_size()
    offset_x = (screen_w - level["width"] * tile_size) // 2
    offset_y = (screen_h - level["height"] * tile_size) // 2
    start_x = offset_x + player.x * tile_size
    start_y = offset_y + player.y * tile_size
    dir_x, dir_y = player.direction()
    end = (start_x + dir_x * max(12, tile_size * 0.4), start_y + dir_y * max(12, tile_size * 0.4))
    pygame.draw.line(screen, (255, 220, 80), (start_x, start_y), end, 3)


if __name__ == "__main__":
    target_level = sys.argv[1] if len(sys.argv) > 1 else "levels/example.json"
    run_game(target_level)
