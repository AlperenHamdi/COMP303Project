import json
from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from editor.main_window import MainWindow
from level.loader import load_level, to_editor_level


@pytest.fixture
def app():
    application = QApplication.instance()
    if application is None:
        application = QApplication([])
    return application


def test_to_editor_level_roundtrip():
    engine_level = load_level("levels/example.json")
    editor_fields = to_editor_level(engine_level)

    assert editor_fields["rows"] == 8
    assert editor_fields["columns"] == 8
    assert (0, 0) in editor_fields["walls"]
    assert (3, 3) in editor_fields["walls"]
    assert editor_fields["player_position"] == (2, 2)
    assert editor_fields["player_direction"] == "right"


def test_main_window_loads_engine_level_and_renders_3d_preview(app):
    window = MainWindow(initial_level_path="levels/example.json")

    assert window.grid.rows == 8
    assert window.grid.columns == 8
    assert window.grid.player_position == (2, 2)
    assert window.map_selector.currentText() == "example.json"

    pixmap = window.preview3d.image_label.pixmap()
    assert not pixmap.isNull()
    assert pixmap.width() == window.preview3d.preview_width
    assert pixmap.height() == window.preview3d.preview_height

    engine_data = window.to_engine_level()
    assert engine_data is not None
    assert engine_data["width"] == 8
    assert engine_data["height"] == 8
    assert engine_data["map"][3][3] == 1

    window.close()


def test_main_window_clear_resets_3d_preview_to_placeholder(app):
    window = MainWindow(initial_level_path="levels/example.json")
    window.clear_level()

    assert window.grid.player_position is None
    assert window.preview3d.image_label.pixmap().isNull()
    assert "Place a Player" in window.preview3d.image_label.text()

    window.close()


def test_main_window_play_launches_game_with_valid_level(app, monkeypatch):
    launched = {}

    class DummyProcess:
        pass

    def fake_popen(cmd, cwd=None):
        launched["cmd"] = cmd
        launched["cwd"] = cwd
        return DummyProcess()

    monkeypatch.setattr("editor.main_window.subprocess.Popen", fake_popen)

    window = MainWindow(initial_level_path="levels/example.json")
    window.play_level()

    assert "cmd" in launched
    assert Path(launched["cmd"][1]).name == "game.py"
    temp_level_path = Path(launched["cmd"][2])
    try:
        loaded = load_level(temp_level_path)
        assert loaded["width"] == 8
        assert loaded["height"] == 8
    finally:
        temp_level_path.unlink(missing_ok=True)
        window.close()


def test_main_window_map_size_controls(app):
    window = MainWindow()
    assert window.width_spin.value() == 20
    assert window.height_spin.value() == 15

    window.grid.walls.add((1, 1))
    window.grid.walls.add((14, 19))
    window.grid.player_position = (12, 18)

    # Shrink map to 10x10: in-bounds wall stays, out-of-bounds wall & player drop
    window.width_spin.setValue(10)
    window.height_spin.setValue(10)

    assert window.grid.columns == 10
    assert window.grid.rows == 10
    assert (1, 1) in window.grid.walls
    assert (14, 19) not in window.grid.walls
    assert window.grid.player_position is None

    # Loading example.json syncs spinboxes to 8x8
    window.load_level_from_path("levels/example.json", show_dialog=False)
    assert window.width_spin.value() == 8
    assert window.height_spin.value() == 8

    window.close()


def test_main_window_multi_texture_painting_and_roundtrip(app, tmp_path):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtGui import QMouseEvent

    window = MainWindow()
    assert window.texture_selector.count() >= 2

    # Select texture 2 (stone) and paint at cell (2, 2)
    stone_idx = window.texture_selector.findData(2)
    assert stone_idx >= 0
    window.texture_selector.setCurrentIndex(stone_idx)
    assert window.grid.current_wall_type == 2

    press = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(100, 100),
        Qt.LeftButton,
        Qt.LeftButton,
        Qt.NoModifier,
    )
    window.grid.mousePressEvent(press)
    assert (2, 2) in window.grid.walls
    assert window.grid.get_wall_type((2, 2)) == 2

    # Place player and verify engine conversion preserves wall type 2
    window.grid.player_position = (4, 4)
    engine_level = window.to_engine_level()
    assert engine_level["map"][2][2] == 2
    assert engine_level["textures"]["2"] == "stone.png"

    # Save and reload editor JSON preserving wall_types
    save_path = tmp_path / "multi_tex.json"
    editor_payload = {
        "rows": window.grid.rows,
        "columns": window.grid.columns,
        "walls": [[r, c] for r, c in sorted(window.grid.walls)],
        "wall_types": {
            f"{r},{c}": window.grid.get_wall_type((r, c))
            for r, c in sorted(window.grid.walls)
        },
        "textures": dict(window.available_textures),
        "player": {
            "position": list(window.grid.player_position),
            "direction": window.grid.player_direction,
        },
    }
    save_path.write_text(json.dumps(editor_payload), encoding="utf-8")

    reloaded = MainWindow()
    assert reloaded.load_level_from_path(str(save_path), show_dialog=False)
    assert reloaded.grid.get_wall_type((2, 2)) == 2

    window.close()
    reloaded.close()


def test_main_window_play_uses_play_flag_when_frozen(app, monkeypatch):
    import sys

    launched = {}

    def fake_popen(cmd, cwd=None):
        launched["cmd"] = cmd
        return object()

    monkeypatch.setattr("editor.main_window.subprocess.Popen", fake_popen)
    monkeypatch.setattr(sys, "frozen", True, raising=False)

    window = MainWindow(initial_level_path="levels/example.json")
    window.play_level()

    assert launched["cmd"][0] == sys.executable
    assert launched["cmd"][1] == "--play"
    temp_path = Path(launched["cmd"][2])
    temp_path.unlink(missing_ok=True)
    window.close()


def test_import_texture_registers_as_id_3_and_persists(app, tmp_path):
    import pygame

    from engine.textures import discover_textures

    pygame.init()
    res_dir = tmp_path / "resources"
    res_dir.mkdir()
    for name in ("brick.png", "stone.png"):
        surf = pygame.Surface((16, 16))
        surf.fill((120, 80, 60))
        pygame.image.save(surf, str(res_dir / name))

    external_img = tmp_path / "wood.png"
    wood_surf = pygame.Surface((16, 16))
    wood_surf.fill((140, 100, 50))
    pygame.image.save(wood_surf, str(external_img))

    window = MainWindow()
    new_id = window.import_texture_from_path(str(external_img), resources_dir=res_dir)

    assert new_id == 3
    assert (res_dir / "wood.png").is_file()
    assert (res_dir / "textures.json").is_file()

    persisted = discover_textures(res_dir)
    assert persisted == {"1": "brick.png", "2": "stone.png", "3": "wood.png"}
    assert window.grid.current_wall_type == 3
    assert window.texture_selector.currentData() == 3
    assert window.texture_selector.currentText() == "3: wood"

    window.close()
