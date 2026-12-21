import json
from pathlib import Path

from level.validator import validate_level, validate_editor_level
from level.loader import convert_editor_level


def save_level(level, file_path, allow_draft=False):

    file_path = Path(file_path)

    if "rows" in level and "columns" in level:

        validate_editor_level(level, allow_draft=allow_draft)

        if level["player"]["position"] is not None:

            converted_level = convert_editor_level(level)

            validate_level(converted_level)

    else:

        validate_level(level)

    json_data = json.dumps(level, indent=4, ensure_ascii=False)

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        file.write(json_data)

    return file_path