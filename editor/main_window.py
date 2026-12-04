import json

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QGroupBox
)

from editor.grid_widget import GridWidget


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Level Editor")
        self.resize(1000, 700)

        self.grid = GridWidget()

        self.wall_button = QPushButton("Wall")
        self.player_button = QPushButton("Player")

        self.up_button = QPushButton("Up")
        self.down_button = QPushButton("Down")
        self.left_button = QPushButton("Left")
        self.right_button = QPushButton("Right")

        self.clear_button = QPushButton("Clear Level")
        self.save_button = QPushButton("Save Level")
        self.load_button = QPushButton("Load Level")

        self.wall_button.setCheckable(True)
        self.player_button.setCheckable(True)

        self.wall_button.setChecked(True)

        self.wall_button.clicked.connect(self.select_wall_tool)
        self.player_button.clicked.connect(self.select_player_tool)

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

        self.clear_button.clicked.connect(self.clear_level)
        self.save_button.clicked.connect(self.save_level)
        self.load_button.clicked.connect(self.load_level)

        self.grid.set_tool("wall")

        tools_box = QGroupBox("Tools")
        tools_layout = QHBoxLayout()
        tools_layout.addWidget(self.wall_button)
        tools_layout.addWidget(self.player_button)
        tools_box.setLayout(tools_layout)

        direction_box = QGroupBox("Player Direction")
        direction_layout = QHBoxLayout()
        direction_layout.addWidget(self.up_button)
        direction_layout.addWidget(self.down_button)
        direction_layout.addWidget(self.left_button)
        direction_layout.addWidget(self.right_button)
        direction_box.setLayout(direction_layout)

        level_box = QGroupBox("Level")
        level_layout = QHBoxLayout()
        level_layout.addWidget(self.clear_button)
        level_layout.addWidget(self.save_button)
        level_layout.addWidget(self.load_button)
        level_box.setLayout(level_layout)

        toolbar = QHBoxLayout()
        toolbar.addWidget(tools_box)
        toolbar.addWidget(direction_box)
        toolbar.addWidget(level_box)

        layout = QVBoxLayout()
        layout.addLayout(toolbar)
        layout.addWidget(self.grid)

        container = QWidget()
        container.setLayout(layout)

        self.setCentralWidget(container)

        self.show()
        self.raise_()
        self.activateWindow()

    def select_wall_tool(self):
        self.wall_button.setChecked(True)
        self.player_button.setChecked(False)

        self.grid.set_tool("wall")

    def select_player_tool(self):
        self.wall_button.setChecked(False)
        self.player_button.setChecked(True)

        self.grid.set_tool("player")

    def set_player_direction(self, direction):
        self.grid.player_direction = direction
        self.grid.update()
        self.grid.setFocus()

    def clear_level(self):
        self.grid.walls.clear()
        self.grid.player_position = None
        self.grid.player_direction = "right"

        self.grid.update()
        self.grid.setFocus()

    def save_level(self):

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Level",
            "",
            "JSON Files (*.json)"
        )

        if not file_path:
            return

        if not file_path.endswith(".json"):
            file_path += ".json"

        level_data = {
            "rows": self.grid.rows,
            "columns": self.grid.columns,
            "walls": [
                [row, column]
                for row, column in sorted(self.grid.walls)
            ],
            "player": {
                "position": list(self.grid.player_position)
                if self.grid.player_position is not None
                else None,
                "direction": self.grid.player_direction
            }
        }

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(level_data, file, indent=4)

        QMessageBox.information(
            self,
            "Save Level",
            "Level saved successfully."
        )

    def load_level(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Load Level",
            "",
            "JSON Files (*.json)"
        )

        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                level_data = json.load(file)

            self.grid.rows = level_data["rows"]
            self.grid.columns = level_data["columns"]

            self.grid.walls = {
                tuple(wall)
                for wall in level_data["walls"]
            }

            player_data = level_data["player"]

            if player_data["position"] is not None:
                self.grid.player_position = tuple(
                    player_data["position"]
                )
            else:
                self.grid.player_position = None

            self.grid.player_direction = player_data["direction"]

            self.grid.setMinimumSize(
                self.grid.columns * self.grid.cell_size,
                self.grid.rows * self.grid.cell_size
            )

            self.grid.update()

            QMessageBox.information(
                self,
                "Load Level",
                "Level loaded successfully."
            )

        except (KeyError, json.JSONDecodeError, OSError):
            QMessageBox.warning(
                self,
                "Load Level",
                "The selected file is not a valid level file."
            )