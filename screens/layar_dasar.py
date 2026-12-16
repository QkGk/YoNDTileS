from pathlib import Path
import sys
import pygame

<<<<<<< Updated upstream
# Menambahkan folder root proyek ke sys.path agar import lintas folder berjalan lancar
=======
# Menentukan direktori root proyek (naik 2 tingkat dari file screens/layar_dasar.py)
# dan menambahkannya ke sys.path agar modul lain dapat di-import dari mana saja
>>>>>>> Stashed changes
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


<<<<<<< Updated upstream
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
=======
class LayarDasar(ABC):
    """
    Abstract Base Class (Parent Class) untuk seluruh tampilan/layar di dalam game.
    Menyediakan atribut dimensi layar, pemuatan aset gambar, dan kerangka method standar.
    """

    def __init__(self, screen_width: int, screen_height: int):
        # Encapsulation: atribut dasar bersifat protected dengan akses read-only property
        self._width = screen_width
        self._height = screen_height
        self._root_dir = ROOT_DIR

    @property
    def width(self) -> int:
        """Mengembalikan lebar layar (read-only)."""
        return self._width

    @property
    def height(self) -> int:
        """Mengembalikan tinggi layar (read-only)."""
        return self._height

    @property
    def root_dir(self) -> Path:
        """Mengembalikan path folder utama proyek (read-only)."""
        return self._root_dir

    def muat_background(
        self,
        filenames,
        fallback_color=(12, 20, 34),
        cover_scale: bool = False,
        return_none_if_missing: bool = False,
    ):
>>>>>>> Stashed changes
        """Method warisan untuk mencari, memuat, dan menskalakan gambar latar belakang."""
        # Jika parameter filenames berupa string tunggal, ubah menjadi list
        if isinstance(filenames, str):
            filenames = [filenames]

<<<<<<< Updated upstream
        # Daftar folder kandidat tempat gambar aset disimpan
=======
        # Daftar folder kandidat tempat penyimpanan aset gambar
>>>>>>> Stashed changes
        search_dirs = [
            self.root_dir / "assets" / "images",
            self.root_dir / "assets",
            self.root_dir / "asset",
            self.root_dir / "public" / "assets" / "python",
            self.root_dir,
            Path("asset"),
            Path("."),
        ]

<<<<<<< Updated upstream
        # Cari file gambar; jika ditemukan, sesuaikan ukurannya dengan layar
=======
        # Telusuri setiap folder untuk menemukan file gambar yang sesuai
>>>>>>> Stashed changes
        for folder in search_dirs:
            for fname in filenames:
                img_path = folder / fname
<<<<<<< Updated upstream
                if img_path.exists():
                    raw_bg = pygame.image.load(str(img_path)).convert()
                    return pygame.transform.smoothscale(raw_bg, (self.width, self.height))

        # Jika file gambar tidak ditemukan, buat latar belakang warna polos sebagai cadangan
        surf = pygame.Surface((self.width, self.height))
=======
                if img_path.is_file():
                    try:
                        # Muat gambar dan konversi format piksel agar ringan dirender
                        raw_bg = pygame.image.load(str(img_path)).convert()

                        if cover_scale:
                            # Mode cover: skala proporsional penuh layar lalu potong bagian berlebih (center crop)
                            iw, ih = raw_bg.get_size()
                            scale = max(self._width / iw, self._height / ih)
                            nw, nh = int(iw * scale), int(ih * scale)
                            scaled = pygame.transform.smoothscale(raw_bg, (nw, nh))
                            canvas = pygame.Surface((self._width, self._height)).convert()
                            canvas.blit(scaled, ((self._width - nw) // 2, (self._height - nh) // 2))
                            return canvas

                        # Mode stretch: sesuaikan langsung ke dimensi lebar x tinggi layar
                        return pygame.transform.smoothscale(raw_bg, (self._width, self._height))
                    except pygame.error:
                        # Lewati jika file gambar rusak atau gagal dimuat oleh Pygame
                        continue

        # Jika gambar tidak ditemukan dan pemanggil meminta None, kembalikan None
        if return_none_if_missing:
            return None

        # Fallback: buat kanvas warna solid jika file gambar tidak ditemukan
        surf = pygame.Surface((self._width, self._height))
>>>>>>> Stashed changes
        surf.fill(fallback_color)
        return surf

    def gambar_overlay_gelap(self, surface, alpha=210, color=(0, 0, 0)):
        """Method warisan untuk menggambar lapisan transparan gelap agar teks lebih terbaca."""
<<<<<<< Updated upstream
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
=======
        # Buat surface baru dengan dukungan transparansi (SRCALPHA)
        overlay = pygame.Surface((self._width, self._height), pygame.SRCALPHA)
        # Isi dengan warna RGB dan tingkat transparansi (alpha 0-255)
>>>>>>> Stashed changes
        overlay.fill((*color, alpha))
        # Tempelkan lapisan gelap ke layar utama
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