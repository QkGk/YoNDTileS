from pathlib import Path
import sys
import pygame

# Menambahkan folder root proyek ke sys.path agar import lintas folder berjalan lancar
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


class LayarDasar:
    """
    Parent Class (Kelas Induk) untuk seluruh layar antarmuka pada YoNDTileS.
    Menyediakan atribut ukuran layar dan method pembantu yang diwariskan ke semua Child Class.
    """

    def __init__(self, screen_width, screen_height):
        # Atribut dasar yang otomatis dimiliki oleh semua kelas anak
        self.width = screen_width
        self.height = screen_height
        self.root_dir = ROOT_DIR

    def muat_background(self, filenames, fallback_color=(12, 20, 34)):
        """Method warisan untuk mencari, memuat, dan menskalakan gambar latar belakang."""
        if isinstance(filenames, str):
            filenames = [filenames]

        # Daftar folder kandidat tempat gambar aset disimpan
        search_dirs = [
            self.root_dir / "assets" / "images",
            self.root_dir / "assets",
            self.root_dir / "asset",
            self.root_dir / "public" / "assets" / "python",
            self.root_dir,
            Path("asset"),
            Path("."),
        ]

        # Cari file gambar; jika ditemukan, sesuaikan ukurannya dengan layar
        for folder in search_dirs:
            for fname in filenames:
                img_path = folder / fname
                if img_path.exists():
                    raw_bg = pygame.image.load(str(img_path)).convert()
                    return pygame.transform.smoothscale(raw_bg, (self.width, self.height))

        # Jika file gambar tidak ditemukan, buat latar belakang warna polos sebagai cadangan
        surf = pygame.Surface((self.width, self.height))
        surf.fill(fallback_color)
        return surf

    def gambar_overlay_gelap(self, surface, alpha=210, color=(0, 0, 0)):
        """Method warisan untuk menggambar lapisan transparan gelap agar teks lebih terbaca."""
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((*color, alpha))
        surface.blit(overlay, (0, 0))

    def handle_event(self, event):
        """Method default untuk menangani input; akan di-override oleh masing-masing Child Class."""
        return None

    def update(self, *args, **kwargs):
        """Method default untuk pembaruan logika tiap frame; dapat di-override bila diperlukan."""
        pass

    def draw(self, surface):
        """Method default untuk menggambar elemen UI ke layar; akan di-override oleh Child Class."""
        pass