from pathlib import Path

from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPixmap, QPolygon, QColor, QPen
from PySide6.QtCore import Qt, QPoint, Signal

from engine.constants import DOOR_TILE_ID


class GridWidget(QWidget):
    level_changed = Signal()

    def __init__(self):
        super().__init__()

        self.cell_size = 40
        self.rows = 15
        self.columns = 20

        self.walls = set()
        self.wall_types = {}
        self.current_wall_type = 1
        self.texture_pixmaps = {}
        self.player_position = None
        self.player_direction = "right"

        self.current_tool = "wall"

        self.setMinimumSize(
            self.columns * self.cell_size,
            self.rows * self.cell_size
        )

        self.setFocusPolicy(Qt.StrongFocus)
        self.setMouseTracking(True)

        self.is_drawing = False
        self.drawing_mode = None

    def set_tool(self, tool):
        self.current_tool = tool
        self.setFocus()

    def set_wall_type(self, wall_type):
        self.current_wall_type = int(wall_type)

    def get_wall_type(self, cell):
        if cell not in self.walls:
            return 0
        return self.wall_types.get(cell, 1)

    def set_texture_map(self, texture_map, resources_dir="resources"):
        """Load scaled QPixmap thumbnails for each wall ID in `texture_map`."""
        self.texture_pixmaps.clear()
        res_path = Path(resources_dir)
        thumb_size = self.cell_size - 4
        for raw_id, filename in texture_map.items():
            wall_id = int(raw_id)
            for candidate in (Path(filename), res_path / filename):
                if candidate.is_file():
                    pixmap = QPixmap(str(candidate))
                    if not pixmap.isNull():
                        self.texture_pixmaps[wall_id] = pixmap.scaled(
                            thumb_size,
                            thumb_size,
                            Qt.IgnoreAspectRatio,
                            Qt.SmoothTransformation,
                        )
                    break
        self.update()

    def resize_grid(self, rows, columns):
        """Resize grid dimensions and discard walls/player outside new bounds."""
        rows = max(3, int(rows))
        columns = max(3, int(columns))
        self.rows = rows
        self.columns = columns
        self.walls = {
            (r, c) for (r, c) in self.walls
            if 0 <= r < rows and 0 <= c < columns
        }
        self.wall_types = {
            cell: wtype for cell, wtype in self.wall_types.items()
            if cell in self.walls
        }
        if self.player_position is not None:
            pr, pc = self.player_position
            if not (0 <= pr < rows and 0 <= pc < columns):
                self.player_position = None

        self.setFixedSize(self.columns * self.cell_size, self.rows * self.cell_size)
        self.update()
        self.level_changed.emit()

    def paintEvent(self, event):
        painter = QPainter(self)

        # Main grid background
        painter.fillRect(
            self.rect(),
            QColor("#F6F2FF")
        )

        # Grid lines
        grid_pen = QPen(QColor("#C5B7E3"))
        grid_pen.setWidth(1)
        painter.setPen(grid_pen)

        for row in range(self.rows):
            for column in range(self.columns):

                x = column * self.cell_size
                y = row * self.cell_size

                # Wall or Door
                if (row, column) in self.walls:
                    wall_id = self.get_wall_type((row, column))
                    if wall_id == DOOR_TILE_ID:
                        painter.fillRect(
                            x + 2,
                            y + 2,
                            self.cell_size - 4,
                            self.cell_size - 4,
                            QColor("#D9A13B"),
                        )
                        painter.fillRect(
                            x + 6,
                            y + 6,
                            self.cell_size - 12,
                            self.cell_size - 10,
                            QColor("#5B341E"),
                        )
                        painter.setBrush(QColor("#F7D060"))
                        painter.setPen(Qt.NoPen)
                        painter.drawEllipse(
                            x + self.cell_size - 14,
                            y + self.cell_size // 2 - 2,
                            5,
                            5,
                        )
                        painter.setBrush(Qt.NoBrush)
                    else:
                        pixmap = self.texture_pixmaps.get(wall_id)
                        if pixmap is not None:
                            painter.drawPixmap(x + 2, y + 2, pixmap)
                        else:
                            fallback_color = (
                                QColor("#8066A8") if wall_id == 1 else QColor("#64748B")
                            )
                            painter.fillRect(
                                x + 2,
                                y + 2,
                                self.cell_size - 4,
                                self.cell_size - 4,
                                fallback_color,
                            )
                            painter.setPen(QPen(QColor("#9B84BE"), 1))
                            painter.drawLine(
                                x + 3,
                                y + 3,
                                x + self.cell_size - 4,
                                y + 3,
                            )

                    painter.setPen(grid_pen)

                painter.drawRect(
                    x,
                    y,
                    self.cell_size,
                    self.cell_size
                )

        # Player
        if self.player_position is not None:

            row, column = self.player_position

            x = column * self.cell_size
            y = row * self.cell_size

            center_x = x + self.cell_size // 2
            center_y = y + self.cell_size // 2

            if self.player_direction == "right":

                player_shape = QPolygon([
                    QPoint(center_x + 13, center_y),
                    QPoint(center_x - 9, center_y - 11),
                    QPoint(center_x - 9, center_y + 11)
                ])

            elif self.player_direction == "left":

                player_shape = QPolygon([
                    QPoint(center_x - 13, center_y),
                    QPoint(center_x + 9, center_y - 11),
                    QPoint(center_x + 9, center_y + 11)
                ])

            elif self.player_direction == "up":

                player_shape = QPolygon([
                    QPoint(center_x, center_y - 13),
                    QPoint(center_x - 11, center_y + 9),
                    QPoint(center_x + 11, center_y + 9)
                ])

            else:

                player_shape = QPolygon([
                    QPoint(center_x, center_y + 13),
                    QPoint(center_x - 11, center_y - 9),
                    QPoint(center_x + 11, center_y - 9)
                ])

            painter.setBrush(QColor("#A855F7"))
            painter.setPen(
                QPen(QColor("#7136A8"), 2)
            )

            painter.drawPolygon(player_shape)

        # Thick visual border around the editor grid
        border_pen = QPen(QColor("#6D4AA0"))
        border_pen.setWidth(6)

        painter.setPen(border_pen)
        painter.setBrush(Qt.NoBrush)

        painter.drawRect(
            3,
            3,
            self.columns * self.cell_size - 6,
            self.rows * self.cell_size - 6
        )

    def get_cell_from_position(self, position):

        column = int(position.x() // self.cell_size)
        row = int(position.y() // self.cell_size)

        if not (0 <= row < self.rows and 0 <= column < self.columns):
            return None

        return row, column

    def _active_paint_wall_type(self):
        return DOOR_TILE_ID if self.current_tool == "door" else self.current_wall_type

    def paint_wall(self, cell):

        if cell is None:
            return

        if cell == self.player_position:
            return

        if self.drawing_mode == "add":
            self.walls.add(cell)
            self.wall_types[cell] = self._active_paint_wall_type()

        elif self.drawing_mode == "remove":
            self.walls.discard(cell)
            self.wall_types.pop(cell, None)

        self.update()
        self.level_changed.emit()

    def mousePressEvent(self, event):

        cell = self.get_cell_from_position(event.position())

        if cell is None:
            return

        if self.current_tool in ("wall", "door"):

            if event.button() == Qt.LeftButton:

                if cell == self.player_position:
                    return

                self.is_drawing = True

                target_type = self._active_paint_wall_type()
                if cell in self.walls and self.get_wall_type(cell) == target_type:
                    self.drawing_mode = "remove"
                else:
                    self.drawing_mode = "add"

                self.paint_wall(cell)

        elif self.current_tool == "player":

            if event.button() == Qt.LeftButton:

                if cell in self.walls:
                    return

                self.player_position = cell
                self.level_changed.emit()

        self.setFocus()
        self.update()

    def mouseMoveEvent(self, event):

        if self.current_tool in ("wall", "door") and self.is_drawing:

            cell = self.get_cell_from_position(event.position())

            self.paint_wall(cell)

    def mouseReleaseEvent(self, event):

        if event.button() == Qt.LeftButton:

            self.is_drawing = False
            self.drawing_mode = None

    def keyPressEvent(self, event):

        if self.current_tool == "player":

            if event.key() == Qt.Key_Right:
                self.player_direction = "right"

            elif event.key() == Qt.Key_Left:
                self.player_direction = "left"

            elif event.key() == Qt.Key_Up:
                self.player_direction = "up"

            elif event.key() == Qt.Key_Down:
                self.player_direction = "down"

            self.update()
            self.level_changed.emit()