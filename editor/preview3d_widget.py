import math

import pygame
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from engine.player import Player
from engine.raycaster import Raycaster
from engine.renderer3d import Renderer3D
from engine.textures import TextureManager


class Preview3DWidget(QWidget):
    """Embedded live 3D raycast preview widget for the level editor."""

    def __init__(self, width=320, height=200, parent=None):
        super().__init__(parent)
        if not pygame.get_init():
            pygame.init()

        self.preview_width = width
        self.preview_height = height
        self._surface = pygame.Surface((width, height))

        self.raycaster = Raycaster(fov_degrees=66.0)
        self.texture_manager = TextureManager()
        self.renderer = Renderer3D(self.raycaster, self.texture_manager, ray_step=2)
        self._loaded_textures = None

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setFixedSize(width, height)
        self.image_label.setStyleSheet(
            "background-color: #161822; color: #C9BCE8; "
            "border: 1px solid #6D4AA0; border-radius: 8px; font-size: 13px;"
        )

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.image_label, alignment=Qt.AlignCenter)
        self.setLayout(layout)

        self.show_placeholder()

    def show_placeholder(self, message="Place a Player on the grid\nto preview the 3D view"):
        """Show placeholder text when no player is placed yet."""
        self.image_label.setPixmap(QPixmap())
        self.image_label.setText(message)

    def update_preview(self, level):
        """Render the 3D raycast view for `level`, or show placeholder if incomplete."""
        if level is None:
            self.show_placeholder()
            return

        textures_key = tuple(sorted((str(k), str(v)) for k, v in level.get("textures", {}).items()))
        if textures_key != self._loaded_textures:
            self.texture_manager.load_from_level(level)
            self._loaded_textures = textures_key

        spawn = level["player"]
        player = Player(spawn["x"], spawn["y"], math.radians(spawn.get("angle", 0)))
        self.renderer.render(self._surface, player, level["map"])

        raw = pygame.image.tobytes(self._surface, "RGB")
        qimage = QImage(
            raw,
            self.preview_width,
            self.preview_height,
            self.preview_width * 3,
            QImage.Format_RGB888,
        ).copy()
        self.image_label.setText("")
        self.image_label.setPixmap(QPixmap.fromImage(qimage))
