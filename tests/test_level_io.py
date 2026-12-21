import json
import pytest

from level.loader import load_level
from level.saver import save_level


def test_save_and_load(tmp_path):

    original = load_level("levels/example.json")

    file_path = tmp_path / "test_level.json"

    save_level(original, file_path)

    loaded = load_level(file_path)

    assert loaded == original


def test_editor_save_and_load(tmp_path):

    data = {
        "rows": 5,
        "columns": 5,
        "walls": [[1, 3]],
        "player": {
            "position": [2, 2],
            "direction": "right"
        }
    }

    file_path = tmp_path / "editor_level.json"

    save_level(data, file_path)

    loaded = load_level(file_path)

    assert loaded["player"]["x"] == 2.5
    assert loaded["player"]["y"] == 2.5
    assert loaded["map"][1][3] == 1


def test_missing_level(tmp_path):

    file_path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        load_level(file_path)


def test_invalid_level_save(tmp_path):

    level = load_level("levels/example.json")

    level["player"]["x"] = -5

    file_path = tmp_path / "invalid.json"

    with pytest.raises(ValueError):
        save_level(level, file_path)

    assert not file_path.exists()


def test_invalid_editor_load(tmp_path):

    data = {
        "rows": 5,
        "columns": 5,
        "walls": [[10, 3]],
        "player": {
            "position": [2, 2],
            "direction": "right"
        }
    }

    file_path = tmp_path / "invalid_editor.json"

    file_path.write_text(json.dumps(data))

    with pytest.raises(ValueError):
        load_level(file_path)