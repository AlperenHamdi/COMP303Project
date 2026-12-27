import json
from pathlib import Path
import sys


if getattr(sys, "frozen", False):
    _BASE_DIR = Path(sys.executable).resolve().parent
else:
    _BASE_DIR = Path(__file__).resolve().parent.parent

SETTINGS_PATH = _BASE_DIR / "settings.json"


DEFAULT_SETTINGS = {
    "screen_width": 1000,
    "screen_height": 700,
    "fps": 60,
    "mouse_sensitivity": 0.003,
    "fullscreen": False,
    "control_mode": "fps"
}


def validate_settings(settings):

   
    for key in ["screen_width", "screen_height", "fps"]:
        if type(settings[key]) != int or settings[key] <= 0:
            raise ValueError(f"Invalid setting: {key}")

   
    sensitivity = settings["mouse_sensitivity"]

    if type(sensitivity) not in (int, float) or not 0 < sensitivity <= 10:
        raise ValueError("Invalid mouse sensitivity")

  
    if type(settings["fullscreen"]) != bool:
        raise ValueError("Invalid fullscreen setting")

   
    if settings["control_mode"] not in ["fps", "classic"]:
        raise ValueError("Invalid control mode")


def load_settings(file_path=SETTINGS_PATH):

    file_path = Path(file_path)
    settings = DEFAULT_SETTINGS.copy()

    if file_path.exists():
        with file_path.open("r", encoding="utf-8") as file:
            saved_settings = json.load(file)

        if not isinstance(saved_settings, dict):
            raise ValueError("Invalid settings file")

        settings.update(saved_settings)

    validate_settings(settings)

    return settings


def save_settings(settings, file_path=SETTINGS_PATH):

    file_path = Path(file_path)

    validate_settings(settings)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)