import json
from pathlib import Path
import shutil
import pygame

from engine.constants import DOOR_TILE_ID


DEFAULT_TEXTURE_SIZE = 64
REGISTRY_FILENAME = "textures.json"


def discover_textures(resources_dir="resources"):
    """Return `{wall_id: filename}` from `textures.json` and any PNGs in `resources_dir`."""
    res_path = Path(resources_dir)
    if not res_path.is_dir():
        return {"1": "brick.png"}

    registry_path = res_path / REGISTRY_FILENAME
    registry = {}

    if registry_path.is_file():
        try:
            raw = json.loads(registry_path.read_text(encoding="utf-8"))
            for raw_id, filename in raw.items():
                if (res_path / filename).is_file():
                    registry[str(int(raw_id))] = filename
        except (ValueError, OSError, json.JSONDecodeError):
            registry = {}

    registered_files = set(registry.values())
    extra_pngs = sorted(
        p.name for p in res_path.glob("*.png")
        if p.name not in registered_files and p.name != "door.png"
    )

    if not registry and extra_pngs:
        ordered = []
        for preferred in ("brick.png", "stone.png"):
            if preferred in extra_pngs:
                ordered.append(preferred)
                extra_pngs.remove(preferred)
        ordered.extend(extra_pngs)
        extra_pngs = ordered

    next_id = max((int(k) for k in registry), default=0) + 1
    for filename in extra_pngs:
        registry[str(next_id)] = filename
        next_id += 1

    if not registry:
        return {"1": "brick.png"}

    return dict(sorted(registry.items(), key=lambda kv: int(kv[0])))


def save_texture_registry(registry, resources_dir="resources"):
    """Save `{wall_id: filename}` mapping to `<resources_dir>/textures.json`."""
    res_path = Path(resources_dir)
    res_path.mkdir(parents=True, exist_ok=True)
    ordered = dict(sorted(registry.items(), key=lambda kv: int(kv[0])))
    (res_path / REGISTRY_FILENAME).write_text(
        json.dumps(ordered, indent=2) + "\n",
        encoding="utf-8",
    )


def import_texture(source_path, resources_dir="resources"):
    """Copy an image into `resources_dir` as PNG, register its ID, and return `(id, filename)`."""
    src = Path(source_path)
    if not src.is_file():
        raise FileNotFoundError(f"Texture file not found: {source_path}")

    res_path = Path(resources_dir)
    res_path.mkdir(parents=True, exist_ok=True)

    registry = discover_textures(res_path)
    registry = {k: v for k, v in registry.items() if (res_path / v).is_file()}

    if src.parent.resolve() == res_path.resolve() and src.suffix.lower() == ".png":
        for raw_id, filename in registry.items():
            if filename == src.name:
                save_texture_registry(registry, res_path)
                return int(raw_id), filename

    dest_name = f"{src.stem}.png"
    dest_path = res_path / dest_name
    counter = 2
    while dest_path.exists():
        dest_name = f"{src.stem}_{counter}.png"
        dest_path = res_path / dest_name
        counter += 1

    if src.suffix.lower() == ".png":
        shutil.copy2(src, dest_path)
    else:
        surface = pygame.image.load(str(src))
        pygame.image.save(surface, str(dest_path))

    new_id = max((int(k) for k in registry), default=0) + 1
    registry[str(new_id)] = dest_name
    save_texture_registry(registry, res_path)
    return new_id, dest_name


class WallTexture:
    """Holds one wall PNG surface and a darker copy for shaded wall sides."""

    def __init__(self, surface):
        self.size = surface.get_width()
        self.surface = surface
        self.dark_surface = surface.copy()
        self.dark_surface.fill((180, 180, 180), special_flags=pygame.BLEND_RGB_MULT)

    def get_column(self, u, side=0):
        """Return a 1px-wide vertical strip from the texture."""
        tex_x = int(u * self.size) % self.size
        src = self.dark_surface if side == 1 else self.surface
        return src.subsurface((tex_x, 0, 1, self.size))


class TextureManager:
    """Loads wall PNG textures from `resources_dir`."""

    def __init__(self, resources_dir="resources", tex_size=DEFAULT_TEXTURE_SIZE):
        self.resources_dir = Path(resources_dir)
        self.tex_size = tex_size
        self.textures = {}
        self.default_texture = self._create_fallback_texture()
        self.door_texture = self._create_door_texture()

    def _create_fallback_texture(self):
        default_png = self.resources_dir / "brick.png"
        if default_png.is_file():
            return WallTexture(self._load_png(default_png))
        surface = pygame.Surface((self.tex_size, self.tex_size))
        surface.fill((135, 135, 145))
        return WallTexture(surface)

    def _create_door_texture(self):
        door_png = self.resources_dir / "door.png"
        if door_png.is_file():
            return WallTexture(self._load_png(door_png))
        s = self.tex_size
        surface = pygame.Surface((s, s))
        surface.fill((185, 140, 52))
        pygame.draw.rect(surface, (82, 48, 28), (5, 5, s - 10, s - 5))
        pygame.draw.circle(surface, (235, 195, 75), (s - 14, s // 2 + 4), max(3, s // 16))
        return WallTexture(surface)

    def _load_png(self, path):
        loaded = pygame.image.load(str(path))
        if pygame.display.get_surface() is not None:
            loaded = loaded.convert()
        return pygame.transform.scale(loaded, (self.tex_size, self.tex_size))

    def load_from_level(self, level):
        """Load all PNG textures referenced in `level['textures']`."""
        self.textures.clear()
        texture_map = level.get("textures") or discover_textures(self.resources_dir)

        for raw_id, filename in texture_map.items():
            wall_id = int(raw_id)
            path = self._resolve_path(filename)
            if path is None:
                raise FileNotFoundError(
                    f"Texture file not found: {filename} (checked {self.resources_dir})"
                )
            self.textures[wall_id] = WallTexture(self._load_png(path))

        if 1 not in self.textures:
            self.textures[1] = self.default_texture
        if DOOR_TILE_ID not in self.textures:
            self.textures[DOOR_TILE_ID] = self.door_texture

    def _resolve_path(self, filename):
        for candidate in (Path(filename), self.resources_dir / filename):
            if candidate.is_file():
                return candidate
        return None

    def get(self, wall_type):
        """Return the WallTexture for a given wall ID."""
        return self.textures.get(wall_type, self.default_texture)
