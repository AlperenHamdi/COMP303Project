from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPolygon, QColor, QPen
from PySide6.QtCore import Qt, QPoint


class GridWidget(QWidget):

    def __init__(self):
        super().__init__()

        self.cell_size = 40
        self.rows = 15
        self.columns = 20

        self.walls = set()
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

                # Wall
                if (row, column) in self.walls:

                    painter.fillRect(
                        x + 2,
                        y + 2,
                        self.cell_size - 4,
                        self.cell_size - 4,
                        QColor("#8066A8")
                    )

                    painter.setPen(
                        QPen(QColor("#9B84BE"), 1)
                    )

                    painter.drawLine(
                        x + 3,
                        y + 3,
                        x + self.cell_size - 4,
                        y + 3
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

    def paint_wall(self, cell):

        if cell is None:
            return

        if cell == self.player_position:
            return

        if self.drawing_mode == "add":
            self.walls.add(cell)

        elif self.drawing_mode == "remove":
            self.walls.discard(cell)

        self.update()

    def mousePressEvent(self, event):

        cell = self.get_cell_from_position(event.position())

        if cell is None:
            return

        if self.current_tool == "wall":

            if event.button() == Qt.LeftButton:

                if cell == self.player_position:
                    return

                self.is_drawing = True

                if cell in self.walls:
                    self.drawing_mode = "remove"
                else:
                    self.drawing_mode = "add"

                self.paint_wall(cell)

        elif self.current_tool == "player":

            if event.button() == Qt.LeftButton:

                if cell in self.walls:
                    return

                self.player_position = cell

        self.setFocus()
        self.update()

    def mouseMoveEvent(self, event):

        if self.current_tool == "wall" and self.is_drawing:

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