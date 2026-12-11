from pathlib import Path
import sys
import pygame

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


class LayarDasar:
    """Parent Class untuk seluruh layar antarmuka YoNDTileS (OOP Inheritance)."""

    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height
        self.root_dir = ROOT_DIR

    def muat_background(self, filenames, fallback_color=(12, 20, 34)):
        """Method warisan untuk mencari dan menskalakan gambar background."""
        if isinstance(filenames, str):
            filenames = [filenames]

        search_dirs = [
            self.root_dir / "assets" / "images",
            self.root_dir / "assets",
            self.root_dir / "asset",
            self.root_dir / "public" / "assets" / "python",
            self.root_dir,
            Path("asset"),
            Path("."),
        ]

        for folder in search_dirs:
            for fname in filenames:
                img_path = folder / fname
                if img_path.exists():
                    raw_bg = pygame.image.load(str(img_path)).convert()
                    return pygame.transform.smoothscale(raw_bg, (self.width, self.height))

        surf = pygame.Surface((self.width, self.height))
        surf.fill(fallback_color)
        return surf

    def gambar_overlay_gelap(self, surface, alpha=210, color=(0, 0, 0)):
        """Method warisan untuk menggambar lapisan semi-transparan di atas layar."""
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((*color, alpha))
        surface.blit(overlay, (0, 0))

    def handle_event(self, event):
        return None

    def update(self, *args, **kwargs):
        pass

    def draw(self, surface):
        pass