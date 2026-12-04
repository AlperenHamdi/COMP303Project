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
from PySide6.QtCore import Qt

from editor.grid_widget import GridWidget


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Level Editor")
        self.resize(1250, 750)

        self.grid = GridWidget()

        # -------------------------
        # Tool buttons
        # -------------------------

        self.wall_button = QPushButton("Wall")
        self.player_button = QPushButton("Player")

        self.wall_button.setCheckable(True)
        self.player_button.setCheckable(True)

        self.wall_button.setChecked(True)

        self.wall_button.clicked.connect(self.select_wall_tool)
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

        tools_box = QGroupBox("Tools")

        tools_layout = QVBoxLayout()
        tools_layout.setSpacing(10)

        tools_layout.addWidget(self.wall_button)
        tools_layout.addWidget(self.player_button)

        tools_box.setLayout(tools_layout)

        # -------------------------
        # Player direction panel
        # -------------------------

        direction_box = QGroupBox("Player Direction")

        direction_layout = QVBoxLayout()
        direction_layout.setSpacing(10)

        direction_layout.addWidget(self.up_button)
        direction_layout.addWidget(self.down_button)
        direction_layout.addWidget(self.left_button)
        direction_layout.addWidget(self.right_button)

        direction_box.setLayout(direction_layout)

        # -------------------------
        # Level panel
        # -------------------------

        level_box = QGroupBox("Level")

        level_layout = QVBoxLayout()
        level_layout.setSpacing(10)

        level_layout.addWidget(self.clear_button)
        level_layout.addWidget(self.save_button)
        level_layout.addWidget(self.load_button)

        level_box.setLayout(level_layout)

        # -------------------------
        # Right sidebar
        # -------------------------

        sidebar = QVBoxLayout()
        sidebar.setSpacing(16)

        sidebar.addWidget(tools_box)
        sidebar.addWidget(direction_box)
        sidebar.addWidget(level_box)

        sidebar.addStretch()

        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar)
        sidebar_widget.setFixedWidth(300)

        # -------------------------
        # Grid container
        # -------------------------

        grid_container = QWidget()

        grid_layout = QVBoxLayout()
        grid_layout.setContentsMargins(0, 0, 0, 0)

        grid_layout.addWidget(
            self.grid,
            alignment=Qt.AlignCenter
        )

        grid_container.setLayout(grid_layout)

        # -------------------------
        # Main layout
        # -------------------------

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(18)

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
                font-size: 14px;
                color: #30243F;
            }

            QGroupBox {
                background-color: #F8F5FF;
                border: 1px solid #C9BCE8;
                border-radius: 12px;
                margin-top: 12px;
                padding: 16px 12px 12px 12px;
                font-weight: bold;
                color: #4B3869;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
                color: #5B3F8C;
            }

            QPushButton {
                background-color: #DDD5EE;
                border: 1px solid #C4B5DF;
                border-radius: 9px;
                padding: 10px 12px;
                min-height: 24px;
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
        """)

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