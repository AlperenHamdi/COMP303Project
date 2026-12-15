import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from engine.map_renderer import compute_fit_tile_size, draw_map, draw_minimap
from engine.player import Player
from engine.raycaster import Raycaster
from engine.renderer3d import Renderer3D
from engine.textures import TextureManager, discover_textures
from level.loader import convert_editor_level, load_level


@pytest.fixture(scope="module", autouse=True)
def pygame_headless():
    pygame.init()
    yield
    pygame.quit()


def test_texture_manager_loads_real_pngs_and_errors_when_missing():
    discovered = discover_textures("resources")
    assert discovered["1"] == "brick.png"
    assert discovered["2"] == "stone.png"

    level = load_level("levels/example.json")
    manager = TextureManager(resources_dir="resources")
    manager.load_from_level(level)

    for wall_id in (1, 2):
        tex = manager.get(wall_id)
        assert tex.size == 64
        col = tex.get_column(0.25, 0)
        assert col.get_size() == (1, 64)

    missing_manager = TextureManager(resources_dir="nonexistent_dir")
    with pytest.raises(FileNotFoundError):
        missing_manager.load_from_level(level)


def test_renderer3d_draws_textured_and_flat_frames():
    level = load_level("levels/example.json")
    player = Player(level["player"]["x"], level["player"]["y"], 0.0)
    raycaster = Raycaster()
    manager = TextureManager()
    manager.load_from_level(level)

    renderer = Renderer3D(raycaster, manager, ray_step=2, textured=True)
    surface = pygame.Surface((320, 200))

    hits = renderer.render(surface, player, level["map"])
    assert len(hits) == 160
    assert renderer.last_render_ms >= 0.0
    assert renderer.last_raycast_ms >= 0.0

    # Center pixel should hit the brick wall ahead, not remain pure black
    center_color = surface.get_at((160, 100))[:3]
    assert center_color != (0, 0, 0)

    # Flat-shaded mode should also render cleanly
    renderer.textured = False
    hits_flat = renderer.render(surface, player, level["map"])
    assert len(hits_flat) == 160

    # Minimap overlay with raycast cone should render without error
    draw_minimap(surface, level, player, hits=hits)


def test_renderer3d_close_to_wall_clips_cleanly():
    level = load_level("levels/example.json")
    # Place player very close to the west wall at x=1.0
    player = Player(1.21, 2.5, angle=3.14159)
    raycaster = Raycaster()
    manager = TextureManager()
    manager.load_from_level(level)

    renderer = Renderer3D(raycaster, manager, ray_step=2)
    surface = pygame.Surface((320, 200))
    hits = renderer.render(surface, player, level["map"])
    assert len(hits) == 160


def test_convert_editor_level_format():
    editor_data = {
        "rows": 5,
        "columns": 6,
        "walls": [[0, 0], [0, 1], [2, 3]],
        "player": {"position": [2, 1], "direction": "down"},
    }
    converted = convert_editor_level(editor_data, name="custom")
    assert converted["width"] == 6
    assert converted["height"] == 5
    assert converted["map"][2][3] == 1
    assert converted["player"]["x"] == pytest.approx(1.5)
    assert converted["player"]["y"] == pytest.approx(2.5)
    assert converted["player"]["angle"] == 90


def test_minimap_and_2d_map_fit_large_levels():
    big_map = [[1 if (r in (0, 29) or c in (0, 39)) else 0 for c in range(40)] for r in range(30)]
    big_map[10][10] = 2
    level = {
        "name": "big",
        "width": 40,
        "height": 30,
        "player": {"x": 5.5, "y": 5.5, "angle": 0},
        "map": big_map,
    }
    surface = pygame.Surface((1000, 700))
    player = Player(5.5, 5.5, 0.0)
    hits = Raycaster().cast_rays(player, big_map, 200)

    fit_tile = compute_fit_tile_size(surface, level)
    assert fit_tile * level["width"] <= 920
    assert fit_tile * level["height"] <= 620

    draw_map(surface, level)
    draw_minimap(surface, level, player, hits=hits)
    # Bottom-right corner of the 1000x700 screen should remain untouched by minimap
    assert surface.get_at((995, 695))[:3] == (0, 0, 0)
