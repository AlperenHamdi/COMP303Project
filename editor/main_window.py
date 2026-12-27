import json
from pathlib import Path
import subprocess
import sys
import tempfile
from level.loader import convert_editor_level, to_editor_level
from level.loader import load_level_for_editor
from level.saver import save_level as save_level_to_file

from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap

from editor.grid_widget import GridWidget
from editor.preview3d_widget import Preview3DWidget
from engine.textures import discover_textures, import_texture
from level.loader import convert_editor_level, to_editor_level


if getattr(sys, "frozen", False):
    PROJECT_ROOT = Path(sys.executable).resolve().parent
else:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
LEVELS_DIR = PROJECT_ROOT / "levels"
RESOURCES_DIR = PROJECT_ROOT / "resources"


class MainWindow(QMainWindow):

    def __init__(self, initial_level_path=None):
        super().__init__()

        self.setWindowTitle("COMP303 Raycast Game Engine")
        self.resize(1340, 820)
        self.current_level_path = None
        self._active_game_process = None

        self.grid = GridWidget()
        self.grid.level_changed.connect(self.refresh_3d_preview)
        self.available_textures = discover_textures(RESOURCES_DIR)
        self.grid.set_texture_map(self.available_textures, resources_dir=RESOURCES_DIR)

        # -------------------------
        # Live 3D Preview
        # -------------------------

        self.preview3d = Preview3DWidget(width=320, height=200)

        preview_box = QGroupBox("Live 3D View")
        preview_layout = QVBoxLayout()
        preview_layout.setSpacing(8)
        preview_layout.addWidget(self.preview3d)
        preview_box.setLayout(preview_layout)

        # -------------------------
        # Engine & Maps panel
        # -------------------------

        self.map_selector = QComboBox()
        self.door_target_selector = QComboBox()
        self.refresh_map_list()
        self.map_selector.currentIndexChanged.connect(self._on_map_selected)

        self.play_button = QPushButton("Play 3D (F5)")
        self.play_button.setShortcut("F5")
        self.play_button.setObjectName("playButton")
        self.play_button.clicked.connect(self.play_level)

        engine_box = QGroupBox("Game Engine")
        engine_layout = QVBoxLayout()
        engine_layout.setSpacing(8)
        engine_layout.addWidget(self.map_selector)
        engine_layout.addWidget(self.play_button)
        engine_box.setLayout(engine_layout)

        # -------------------------
        # Tool buttons
        # -------------------------

        self.wall_button = QPushButton("Wall")
        self.door_button = QPushButton("Door")
        self.player_button = QPushButton("Player")

        self.wall_button.setCheckable(True)
        self.door_button.setCheckable(True)
        self.player_button.setCheckable(True)

        self.wall_button.setChecked(True)

        self.wall_button.clicked.connect(self.select_wall_tool)
        self.door_button.clicked.connect(self.select_door_tool)
        self.player_button.clicked.connect(self.select_player_tool)

        # -------------------------
        # Direction buttons
        # -------------------------

        self.up_button = QPushButton("Up")
        self.down_button = QPushButton("Down")
        self.left_button = QPushButton("Left")
        self.right_button = QPushButton("Right")

        self.up_button.clicked.connect(
            lambda: self.set_player_direction("up")
        )
        self.down_button.clicked.connect(
            lambda: self.set_player_direction("down")
        )
        self.left_button.clicked.connect(
            lambda: self.set_player_direction("left")
        )
        self.right_button.clicked.connect(
            lambda: self.set_player_direction("right")
        )

        # -------------------------
        # Level buttons
        # -------------------------

        self.clear_button = QPushButton("Clear Level")
        self.save_button = QPushButton("Save Level")
        self.load_button = QPushButton("Load Level")

        self.clear_button.clicked.connect(self.clear_level)
        self.save_button.clicked.connect(self.save_level)
        self.load_button.clicked.connect(self.load_level)

        self.grid.set_tool("wall")

        # -------------------------
        # Tools panel
        # -------------------------

        self.texture_selector = QComboBox()
        self.refresh_texture_list()
        self.texture_selector.currentIndexChanged.connect(self._on_texture_selected)

        self.import_texture_button = QPushButton("Import")
        self.import_texture_button.setToolTip("Import a wall texture image into resources/")
        self.import_texture_button.clicked.connect(self.import_texture_dialog)

        tools_box = QGroupBox("Tools")
        tools_buttons_layout = QHBoxLayout()
        tools_buttons_layout.setSpacing(6)
        tools_buttons_layout.addWidget(self.wall_button)
        tools_buttons_layout.addWidget(self.door_button)
        tools_buttons_layout.addWidget(self.player_button)

        texture_row = QHBoxLayout()
        texture_row.setSpacing(6)
        texture_row.addWidget(QLabel("Texture:"))
        texture_row.addWidget(self.texture_selector, 1)
        texture_row.addWidget(self.import_texture_button)

        door_row = QHBoxLayout()
        door_row.setSpacing(6)
        door_row.addWidget(QLabel("Door Map:"))
        door_row.addWidget(self.door_target_selector, 1)

        tools_layout = QVBoxLayout()
        tools_layout.setSpacing(8)
        tools_layout.addLayout(tools_buttons_layout)
        tools_layout.addLayout(texture_row)
        tools_layout.addLayout(door_row)
        tools_box.setLayout(tools_layout)

        # -------------------------
        # Player direction panel
        # -------------------------

        direction_box = QGroupBox("Player Direction")
        direction_layout = QGridLayout()
        direction_layout.setSpacing(6)
        direction_layout.addWidget(self.up_button, 0, 0)
        direction_layout.addWidget(self.down_button, 0, 1)
        direction_layout.addWidget(self.left_button, 1, 0)
        direction_layout.addWidget(self.right_button, 1, 1)
        direction_box.setLayout(direction_layout)

        # -------------------------
        # Level size & file panel
        # -------------------------

        self.width_spin = QSpinBox()
        self.width_spin.setRange(5, 50)
        self.width_spin.setValue(self.grid.columns)
        self.width_spin.setKeyboardTracking(False)
        self.width_spin.valueChanged.connect(self._on_size_changed)

        self.height_spin = QSpinBox()
        self.height_spin.setRange(5, 50)
        self.height_spin.setValue(self.grid.rows)
        self.height_spin.setKeyboardTracking(False)
        self.height_spin.valueChanged.connect(self._on_size_changed)

        size_layout = QHBoxLayout()
        size_layout.setSpacing(6)
        size_layout.addWidget(QLabel("Width:"))
        size_layout.addWidget(self.width_spin)
        size_layout.addWidget(QLabel("Height:"))
        size_layout.addWidget(self.height_spin)

        level_box = QGroupBox("Level")
        file_layout = QHBoxLayout()
        file_layout.setSpacing(6)
        file_layout.addWidget(self.clear_button)
        file_layout.addWidget(self.save_button)
        file_layout.addWidget(self.load_button)

        level_layout = QVBoxLayout()
        level_layout.setSpacing(8)
        level_layout.addLayout(size_layout)
        level_layout.addLayout(file_layout)
        level_box.setLayout(level_layout)

        # -------------------------
        # Right sidebar
        # -------------------------

        sidebar = QVBoxLayout()
        sidebar.setSpacing(10)

        sidebar.addWidget(preview_box)
        sidebar.addWidget(engine_box)
        sidebar.addWidget(tools_box)
        sidebar.addWidget(direction_box)
        sidebar.addWidget(level_box)
        sidebar.addStretch()

        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar)
        sidebar_widget.setFixedWidth(360)

        # -------------------------
        # Grid container
        # -------------------------

        grid_container = QScrollArea()
        grid_container.setWidget(self.grid)
        grid_container.setWidgetResizable(False)
        grid_container.setAlignment(Qt.AlignCenter)
        grid_container.setFrameShape(QScrollArea.NoFrame)
        grid_container.setStyleSheet("QScrollArea { background-color: transparent; }")

        # -------------------------
        # Main layout
        # -------------------------

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)
        main_layout.addWidget(grid_container, 1)
        main_layout.addWidget(sidebar_widget)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # -------------------------
        # Purple theme
        # -------------------------

        self.setStyleSheet("""
            QMainWindow {
                background-color: #EDE7F6;
            }

            QWidget {
                font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display";
                font-size: 13px;
                color: #30243F;
            }

            QGroupBox {
                background-color: #F8F5FF;
                border: 1px solid #C9BCE8;
                border-radius: 12px;
                margin-top: 10px;
                padding: 12px 10px 10px 10px;
                font-weight: bold;
                color: #4B3869;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
                color: #5B3F8C;
            }

            QComboBox, QSpinBox {
                background-color: #FFFFFF;
                border: 1px solid #C4B5DF;
                border-radius: 8px;
                padding: 6px 10px;
                min-height: 22px;
                color: #30243F;
            }

            QPushButton {
                background-color: #DDD5EE;
                border: 1px solid #C4B5DF;
                border-radius: 9px;
                padding: 8px 10px;
                min-height: 22px;
                font-weight: 600;
                color: #44345A;
            }

            QPushButton:hover {
                background-color: #D0C3E8;
            }

            QPushButton:pressed {
                background-color: #C2B1DF;
            }

            QPushButton:checked {
                background-color: #9B5DE5;
                border: 1px solid #7B3FC6;
                color: white;
            }

            QPushButton:checked:hover {
                background-color: #8D4DD4;
            }

            QPushButton#playButton {
                background-color: #7B3FC6;
                border: 1px solid #642DAE;
                color: white;
                font-size: 14px;
            }

            QPushButton#playButton:hover {
                background-color: #6B32B3;
            }
        """)

        if initial_level_path is not None:
            self.load_level_from_path(initial_level_path, show_dialog=False)

        self.show()
        self.raise_()
        self.activateWindow()

    def refresh_map_list(self):
        """Populate map and door-target dropdowns from the `levels/` folder."""
        current_door = self.door_target_selector.currentData()

        self.map_selector.blockSignals(True)
        self.door_target_selector.blockSignals(True)
        self.map_selector.clear()
        self.door_target_selector.clear()
        self.map_selector.addItem("-- Select a Map --", None)
        self.door_target_selector.addItem("-- None --", None)

        if LEVELS_DIR.is_dir():
            for path in sorted(LEVELS_DIR.glob("*.json")):
                self.map_selector.addItem(path.name, str(path))
                self.door_target_selector.addItem(path.name, f"levels/{path.name}")

        if current_door:
            idx = self.door_target_selector.findData(current_door)
            if idx >= 0:
                self.door_target_selector.setCurrentIndex(idx)

        self.map_selector.blockSignals(False)
        self.door_target_selector.blockSignals(False)

    def _sync_door_target_selector(self, door_target):
        self.door_target_selector.blockSignals(True)
        if not door_target:
            self.door_target_selector.setCurrentIndex(0)
        else:
            idx = self.door_target_selector.findData(door_target)
            if idx < 0:
                # Also match by filename if stored differently
                target_name = Path(door_target).name
                for i in range(1, self.door_target_selector.count()):
                    data = self.door_target_selector.itemData(i)
                    if data and Path(data).name == target_name:
                        idx = i
                        break
            if idx < 0:
                self.door_target_selector.addItem(Path(door_target).name, door_target)
                idx = self.door_target_selector.count() - 1
            self.door_target_selector.setCurrentIndex(idx)
        self.door_target_selector.blockSignals(False)

    def _sync_map_selector(self, file_path):
        target = str(Path(file_path).resolve())
        self.map_selector.blockSignals(True)
        matched = 0
        for idx in range(1, self.map_selector.count()):
            item_path = self.map_selector.itemData(idx)
            if item_path and str(Path(item_path).resolve()) == target:
                matched = idx
                break
        self.map_selector.setCurrentIndex(matched)
        self.map_selector.blockSignals(False)

    def _on_size_changed(self):
        self.set_map_size(self.width_spin.value(), self.height_spin.value())

    def set_map_size(self, width, height):
        """Resize the map grid to `width` columns by `height` rows."""
        self.grid.resize_grid(rows=height, columns=width)
        self._sync_size_spinboxes()

    def _sync_size_spinboxes(self):
        self.width_spin.blockSignals(True)
        self.height_spin.blockSignals(True)
        self.width_spin.setValue(self.grid.columns)
        self.height_spin.setValue(self.grid.rows)
        self.width_spin.blockSignals(False)
        self.height_spin.blockSignals(False)

    def refresh_texture_list(self, resources_dir=RESOURCES_DIR):
        """Populate the wall texture dropdown from `self.available_textures`."""
        current_id = self.grid.current_wall_type
        self.texture_selector.blockSignals(True)
        self.texture_selector.clear()

        for raw_id, filename in sorted(self.available_textures.items(), key=lambda kv: int(kv[0])):
            wall_id = int(raw_id)
            label = f"{wall_id}: {Path(filename).stem}"
            icon = QIcon()
            for candidate in (Path(filename), Path(resources_dir) / filename):
                if candidate.is_file():
                    pix = QPixmap(str(candidate))
                    if not pix.isNull():
                        icon = QIcon(pix.scaled(20, 20, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
                    break
            self.texture_selector.addItem(icon, label, wall_id)

        idx = self.texture_selector.findData(current_id)
        if idx >= 0:
            self.texture_selector.setCurrentIndex(idx)
        self.texture_selector.blockSignals(False)

    def _on_texture_selected(self, index):
        wall_id = self.texture_selector.itemData(index)
        if wall_id is not None:
            self.grid.set_wall_type(wall_id)
            self.select_wall_tool()

    def import_texture_from_path(self, file_path, resources_dir=RESOURCES_DIR):
        """Import an image file into `resources_dir`, register it, and select it."""
        wall_id, _ = import_texture(file_path, resources_dir=resources_dir)
        self.available_textures = discover_textures(resources_dir)
        self.grid.set_texture_map(self.available_textures, resources_dir=resources_dir)
        self.grid.set_wall_type(wall_id)
        self.refresh_texture_list(resources_dir=resources_dir)
        self.select_wall_tool()
        return wall_id

    def import_texture_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Wall Texture",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )
        if not file_path:
            return

        try:
            self.import_texture_from_path(file_path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(
                self,
                "Import Texture",
                f"Could not import texture: {exc}"
            )

    def _on_map_selected(self, index):
        path = self.map_selector.itemData(index)
        if path:
            self.load_level_from_path(path, show_dialog=False)

    def to_engine_level(self, name="Current Level"):
        """Convert the current grid state into an engine-ready level dict."""
        if self.grid.player_position is None:
            return None

        editor_data = {
            "rows": self.grid.rows,
            "columns": self.grid.columns,
            "walls": [[row, col] for row, col in sorted(self.grid.walls)],
            "wall_types": {
                f"{row},{col}": self.grid.get_wall_type((row, col))
                for row, col in sorted(self.grid.walls)
            },
            "textures": dict(self.available_textures),
            "door_target": self.door_target_selector.currentData(),
            "player": {
                "position": list(self.grid.player_position),
                "direction": self.grid.player_direction,
            },
        }
        return convert_editor_level(editor_data, name=name)

    def refresh_3d_preview(self):
        """Re-render the embedded 3D preview from the current grid state."""
        level = self.to_engine_level()
        self.preview3d.update_preview(level)

    def play_level(self):
        """Launch the interactive 3D Pygame window on the current map."""
        level = self.to_engine_level(
            name=Path(self.current_level_path).stem if self.current_level_path else "Editor Level"
        )
        if level is None:
            QMessageBox.warning(
                self,
                "Play 3D",
                "Place the player on the grid before starting the 3D game."
            )
            return

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            prefix="comp303_level_",
            delete=False,
            encoding="utf-8",
        ) as tmp:
            json.dump(level, tmp, indent=2)
            temp_path = tmp.name

        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--play", temp_path]
        else:
            game_script = PROJECT_ROOT / "game.py"
            cmd = [sys.executable, str(game_script), temp_path]

        self._active_game_process = subprocess.Popen(
            cmd,
            cwd=str(PROJECT_ROOT),
        )

    def select_wall_tool(self):
        self.wall_button.setChecked(True)
        self.door_button.setChecked(False)
        self.player_button.setChecked(False)
        self.grid.set_tool("wall")

    def select_door_tool(self):
        self.wall_button.setChecked(False)
        self.door_button.setChecked(True)
        self.player_button.setChecked(False)
        self.grid.set_tool("door")

    def select_player_tool(self):
        self.wall_button.setChecked(False)
        self.door_button.setChecked(False)
        self.player_button.setChecked(True)
        self.grid.set_tool("player")

    def set_player_direction(self, direction):
        self.grid.player_direction = direction
        self.grid.update()
        self.grid.setFocus()
        self.refresh_3d_preview()

    def clear_level(self):
        self.grid.walls.clear()
        self.grid.wall_types.clear()
        self.grid.player_position = None
        self.grid.player_direction = "right"
        self.current_level_path = None
        self.map_selector.blockSignals(True)
        self.map_selector.setCurrentIndex(0)
        self.map_selector.blockSignals(False)
        self._sync_door_target_selector(None)

        self.grid.update()
        self.grid.setFocus()
        self.refresh_3d_preview()

    
    def save_level(self):
        LEVELS_DIR.mkdir(parents=True, exist_ok=True)
    
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Level",
            str(LEVELS_DIR),
            "JSON Files (*.json)"
        )
    
        if not file_path:
            return
    
        if not file_path.lower().endswith(".json"):
            file_path += ".json"
    
        level_data = {
            "rows": self.grid.rows,
            "columns": self.grid.columns,
            "walls": [
                [row, column]
                for row, column in sorted(self.grid.walls)
            ],
            "wall_types": {
                f"{row},{column}": self.grid.get_wall_type((row, column))
                for row, column in sorted(self.grid.walls)
            },
            "textures": dict(self.available_textures),
            "door_target": self.door_target_selector.currentData(),
            "player": {
                "position": list(self.grid.player_position)
                if self.grid.player_position is not None
                else None,
                "direction": self.grid.player_direction
            }
        }
    
        try:
            save_level_to_file(
                level_data,
                file_path,
                allow_draft=True
            )
    
        except (ValueError, OSError, TypeError, KeyError) as error:
            QMessageBox.warning(
                self,
                "Save Level",
                str(error)
            )
            return
    
        # Save successful
        self.current_level_path = file_path
    
        # Refresh both dropdowns
        self.refresh_map_list()
    
        # Select the newly saved level
        self._sync_map_selector(file_path)
    
        QMessageBox.information(
            self,
            "Save Level",
            "Level saved successfully."
        )


    def load_level_from_path(self, file_path, show_dialog=True):
        """Load either an editor-format or engine-format JSON level into the UI."""

        try:
            level_data = load_level_for_editor(file_path)

            if "rows" in level_data and "columns" in level_data:
                self.grid.rows = level_data["rows"]
                self.grid.columns = level_data["columns"]

                self.grid.walls = {
                    tuple(wall)
                    for wall in level_data["walls"]
                }

                raw_wall_types = level_data.get("wall_types", {})

                self.grid.wall_types = {
                    cell: int(raw_wall_types.get(
                        f"{cell[0]},{cell[1]}", 1))
                    for cell in self.grid.walls
                }

                level_textures = level_data.get("textures")

                if level_textures:
                    self.available_textures = {
                        **discover_textures(RESOURCES_DIR),
                        **{str(k): v for k, v in level_textures.items()},
                    }

                    self.grid.set_texture_map(
                        self.available_textures,
                        resources_dir=RESOURCES_DIR
                    )

                    self.refresh_texture_list()

                player_data = level_data["player"]

                if player_data["position"] is not None:
                    self.grid.player_position = tuple(
                        player_data["position"]
                    )
                else:
                    self.grid.player_position = None

                self.grid.player_direction = player_data.get(
                    "direction", "right"
                )

                self._sync_door_target_selector(
                    level_data.get("door_target")
                )

            elif "width" in level_data and "height" in level_data and "map" in level_data:

                converted = to_editor_level(level_data)

                self.grid.rows = converted["rows"]
                self.grid.columns = converted["columns"]
                self.grid.walls = converted["walls"]
                self.grid.wall_types = converted["wall_types"]

                if converted["textures"]:
                    self.available_textures = {
                        **discover_textures(RESOURCES_DIR),
                        **{str(k): v for k, v in converted["textures"].items()},
                    }

                    self.grid.set_texture_map(
                        self.available_textures,
                        resources_dir=RESOURCES_DIR
                    )

                    self.refresh_texture_list()

                self.grid.player_position = converted["player_position"]
                self.grid.player_direction = converted["player_direction"]

                self._sync_door_target_selector(
                    converted.get("door_target")
                )

            else:
                raise KeyError("Unrecognized level schema")

            self.current_level_path = str(file_path)

            self._sync_map_selector(file_path)
            self._sync_size_spinboxes()

            self.grid.setFixedSize(
                self.grid.columns * self.grid.cell_size,
                self.grid.rows * self.grid.cell_size
            )

            self.grid.update()
            self.refresh_3d_preview()

            if show_dialog:
                QMessageBox.information(
                    self,
                    "Load Level",
                    "Level loaded successfully."
                )

            return True

        except (KeyError, ValueError, TypeError, OSError) as error:

            print(f"Load error: {error}")

            if show_dialog:
                QMessageBox.warning(
                    self,
                    "Load Level",
                    str(error)
                )

            return False
        
    def load_level(self):
         file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Load Level",
            str(LEVELS_DIR) if LEVELS_DIR.is_dir() else "",
            "JSON Files (*.json)"
        )

         if not file_path:
            return

         self.load_level_from_path(file_path, show_dialog=True)
