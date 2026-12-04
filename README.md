# COMP303 Project — Level Editor

A Python-based visual level editor for creating grid-based game levels.

The Level Editor allows users to create and edit levels visually without writing code. Users can place walls, set the player's starting position and direction, and save or load levels as JSON files.

## Features

- Grid-based level editing
- Add and remove walls with the mouse
- Draw multiple walls by dragging
- Place the player on the grid
- Prevent placing the player on a wall
- Prevent placing a wall on the player
- Set the player's starting direction
- Clear the current level
- Save levels as JSON
- Load levels from JSON
- Automated tests with pytest
- PySide6 graphical user interface

## Project Structure

```text
COMP303_project/
├── editor/
│   ├── main_window.py
│   └── grid_widget.py
├── tests/
│   ├── test_grid_widget.py
│   └── test_main_window.py
├── main.py
├── README.md
└── .gitignore
```

## Requirements

- Python 3.14
- PySide6
- pytest

Install the required packages with:

```bash
python3.14 -m pip install PySide6 pytest
```

## Running the Level Editor

From the project directory, run:

```bash
python3.14 main.py
```

The Level Editor window will open.

## Using the Editor

### Wall Tool

Select **Wall** and click on a grid cell to add a wall.

Click an existing wall to remove it.

You can also hold the mouse button and drag across the grid to add or remove multiple walls.

### Player Tool

Select **Player** and click an empty grid cell to place the player.

The player cannot be placed on a wall.

### Player Direction

Use the direction buttons or arrow keys to change the player's starting direction.

Available directions:

- Up
- Down
- Left
- Right

### Clear Level

Click **Clear Level** to remove all walls and the player and reset the player's direction.

### Save Level

Click **Save Level** and choose a location for the JSON file.

The saved level contains:

- Grid dimensions
- Wall positions
- Player position
- Player direction

### Load Level

Click **Load Level** and select a previously saved JSON level file.

The editor restores the saved grid, walls, player position, and player direction.

## JSON Level Format

The editor uses the following level structure:

```json
{
    "rows": 15,
    "columns": 20,
    "walls": [
        [2, 3],
        [2, 4],
        [2, 5]
    ],
    "player": {
        "position": [5, 7],
        "direction": "right"
    }
}
```

## Running Tests

Run all automated tests with:

```bash
python3.14 -m pytest
```

The current test suite checks the grid editor, wall placement and removal, player placement, player direction, tool selection, level clearing, and level data handling.

## Role in the Project

This module is responsible for the **Visual Level Editor** component of the COMP303 project.

The editor creates the level data that can later be used by the level system and game engine.