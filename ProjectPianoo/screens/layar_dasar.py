from abc import ABC, abstractmethod
from pathlib import Path
import sys
import pygame

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


class LayarDasar(ABC):
    def __init__(self, screen_width: int, screen_height: int):
        # Encapsulation: atribut dasar bersifat protected dengan akses read-only property
        self._width = screen_width
        self._height = screen_height
        self._root_dir = ROOT_DIR

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def root_dir(self) -> Path:
        return self._root_dir

    def muat_background(
        self,
        filenames,
        fallback_color=(12, 20, 34),
        cover_scale: bool = False,
        return_none_if_missing: bool = False,
    ):
        """Method warisan untuk mencari, memuat, dan menskalakan gambar latar belakang."""
        if isinstance(filenames, str):
            filenames = [filenames]

        search_dirs = [
            self._root_dir / "assets" / "images",
            self._root_dir / "assets" / "backgrounds",
            self._root_dir / "assets",
            self._root_dir / "asset",
            self._root_dir / "public" / "assets" / "python",
            self._root_dir,
            Path.cwd() / "assets" / "images",
            Path.cwd() / "assets",
            Path("asset"),
            Path("."),
        ]

        for folder in search_dirs:
            if not folder.exists():
                continue
            for fname in filenames:
                img_path = folder / fname
                if img_path.is_file():
                    try:
                        raw_bg = pygame.image.load(str(img_path)).convert()
                        if cover_scale:
                            iw, ih = raw_bg.get_size()
                            scale = max(self._width / iw, self._height / ih)
                            nw, nh = int(iw * scale), int(ih * scale)
                            scaled = pygame.transform.smoothscale(raw_bg, (nw, nh))
                            canvas = pygame.Surface((self._width, self._height)).convert()
                            canvas.blit(scaled, ((self._width - nw) // 2, (self._height - nh) // 2))
                            return canvas
                        return pygame.transform.smoothscale(raw_bg, (self._width, self._height))
                    except pygame.error:
                        continue

        if return_none_if_missing:
            return None

        surf = pygame.Surface((self._width, self._height))
        surf.fill(fallback_color)
        return surf

    def gambar_overlay_gelap(self, surface, alpha: int = 210, color=(0, 0, 0)):
        """Method warisan untuk menggambar lapisan transparan gelap agar teks lebih terbaca."""
        overlay = pygame.Surface((self._width, self._height), pygame.SRCALPHA)
        overlay.fill((*color, alpha))
        surface.blit(overlay, (0, 0))

    @abstractmethod
    def handle_event(self, event):
        """Method abstrak: wajib di-override oleh setiap Child Class untuk menangani input."""
        pass

    def update(self, **kwargs):
        """Hook method opsional untuk pembaruan logika tiap frame (dapat di-override)."""
        pass

    @abstractmethod
    def draw(self, surface, **kwargs):
        """Method abstrak: wajib di-override oleh setiap Child Class untuk merender UI."""
        pass
