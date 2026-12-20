import pytest

from engine.settings import load_settings, save_settings


def test_default_settings(tmp_path):

    file_path = tmp_path / "settings.json"

    settings = load_settings(file_path)

    assert settings["fps"] == 60
    assert settings["fullscreen"] is False


def test_save_settings(tmp_path):

    file_path = tmp_path / "settings.json"

    settings = load_settings(file_path)

    settings["fps"] = 120
    settings["fullscreen"] = True

    save_settings(settings, file_path)

    loaded = load_settings(file_path)

    assert loaded == settings


def test_invalid_settings(tmp_path):

    file_path = tmp_path / "settings.json"

    settings = load_settings(file_path)

    settings["fps"] = -10

    with pytest.raises(ValueError):
        save_settings(settings, file_path)

    assert not file_path.exists()