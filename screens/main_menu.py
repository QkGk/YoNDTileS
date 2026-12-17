import os
import pygame
from screens.layar_dasar import LayarDasar

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(BASE_DIR, "assets", "font")


# Class halaman Menu Utama dengan navigasi tombol bergaya teks perspektif
class MainMenu(LayarDasar):
    # Menyiapkan daftar tombol menu, pre-render teks perspektif, background, dan gradien kiri
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)

        self.white = (255, 255, 255)
        self.exit_color = (210, 210, 210)
        self.hover_color = (0, 200, 255)

        # Pastikan path ini sesuai dengan lokasi & nama file asli di laptopmu
        font_menu = os.path.join(FONT_DIR, "Rajdhani-Bold.ttf")
        font_title = os.path.join(FONT_DIR, "Orbitron-Medium.ttf")

        # Format: (action, label, x, y, font_name, font_size, bold, color, top_shift, bottom_shift)
        menu_specs = [
            ("START", "START", 40, 215, font_menu, 56, True, self.white, 3, -2),
            ("PLAYLIST", "PLAYLIST", 40, 275, font_menu, 38, True, self.white, 2, -2),
            ("SETTINGS", "SETTINGS", 40, 368, font_menu, 22, True, self.white, 0, -1),
            ("CREDITS", "CREDITS", 40, 404, font_menu, 22, True, self.white, -1, -2),
            ("EXIT", "EXIT GAME", 40, 515, font_menu, 20, True, self.exit_color, -4, -8),
        ]

        # Encapsulation: daftar item menu disimpan sebagai atribut protected
        self._menu_items = []
        for action, label, x, y, font_name, size, bold, color, top_shift, bottom_shift in menu_specs:
            surf_normal = self._render_perspective_text(
                font_name, size, bold, label, color, top_shift, bottom_shift
            )
            surf_hover = self._render_perspective_text(
                font_name, size, bold, label, self.hover_color, top_shift, bottom_shift
            )
            rect = surf_normal.get_rect(topleft=(x, y))
            self._menu_items.append({
                "action": action,
                "x": x,
                "y": y,
                "surf_normal": surf_normal,
                "surf_hover": surf_hover,
                "rect": rect,
            })

        self._bg_image = self.muat_background("bgMainMenu.jpg")

        # Pre-render overlay gradien dari kiri hingga tengah layar (50% lebar)
        self._left_gradient = self._buat_gradient_kiri(screen_width, screen_height, max_alpha=175)

        # Pre-render judul dengan 4x supersampling agar tepi huruf mulus
        self._title_surf = self._render_perspective_text(
            font_title, 85, False, "YoNDTileS", self.white, top_shift=10, bottom_shift=-4
        )

    def _muat_font(self, font_path, size, bold=False):
        """Memuat font dari file .ttf dengan fallback ke SysFont jika file tidak ditemukan."""
        # Cek path relatif dari root project
        if os.path.exists(font_path):
            try:
                font = pygame.font.Font(font_path, size)
                return font
            except pygame.error as e:
                print(f"[WARNING] Gagal memuat font '{font_path}': {e}")
        else:
            print(f"[WARNING] File font tidak ditemukan: '{font_path}'. Menggunakan font default.")

        # Fallback ke font sistem jika .ttf gagal dimuat
        return pygame.font.SysFont("Arial", size, bold=bold)

    def _buat_gradient_kiri(self, width, height, max_alpha=175):
        """Membuat overlay gradien hitam dari tepi kiri (gelap) memudar hingga tengah layar."""
        grad_width = max(1, width // 2)
        strip = pygame.Surface((grad_width, 1), pygame.SRCALPHA)

        for x in range(grad_width):
            t = x / max(1, grad_width - 1)
            alpha = int(max_alpha * ((1.0 - t) ** 1.8))
            strip.set_at((x, 0), (0, 0, 0, alpha))

        return pygame.transform.smoothscale(strip, (grad_width, height))

    def _render_perspective_text(self, font_name, font_size, bold, text, color, top_shift, bottom_shift):
        """Merender teks perspektif dengan 4x supersampling agar garis huruf halus."""
        scale = 4
        hi_font = self._muat_font(font_name, font_size * scale, bold=bold)
        src = hi_font.render(text, True, color).convert_alpha()
        hi_w, hi_h = src.get_size()

        s_top = top_shift * scale
        s_bot = bottom_shift * scale

        min_y = min(0.0, s_top)
        max_y = max(float(hi_h), float(hi_h) + s_bot)
        hi_out_h = max(1, int(round(max_y - min_y)))

        hi_dest = pygame.Surface((hi_w, hi_out_h), pygame.SRCALPHA)
        for x in range(hi_w):
            t = x / max(1, hi_w - 1)
            y_top = t * s_top
            y_bot = hi_h + t * s_bot
            col_h = max(1, int(round(y_bot - y_top)))

            col_slice = src.subsurface((x, 0, 1, hi_h))
            scaled_col = pygame.transform.smoothscale(col_slice, (1, col_h))
            hi_dest.blit(scaled_col, (x, int(round(y_top - min_y))))

        out_w = max(1, round(hi_w / scale))
        out_h = max(1, round(hi_out_h / scale))
        return pygame.transform.smoothscale(hi_dest, (out_w, out_h))

    def handle_event(self, event):
        """Override method abstrak handle_event untuk mendeteksi klik pada menu."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for item in self._menu_items:
                if item["rect"].collidepoint(event.pos):
                    return item["action"]
        return None

    def draw(self, surface, **kwargs):
        """Override method abstrak draw dengan **kwargs untuk polimorfisme."""
        surface.blit(self._bg_image, (0, 0))
        self.gambar_overlay_gelap(surface, alpha=95)
        surface.blit(self._left_gradient, (0, 0))
        surface.blit(self._title_surf, (40, 52))

        mouse_pos = pygame.mouse.get_pos()
        for item in self._menu_items:
            is_hovered = item["rect"].collidepoint(mouse_pos)
            surf = item["surf_hover"] if is_hovered else item["surf_normal"]
            offset_x = 10 if is_hovered else 0
            surface.blit(surf, (item["x"] + offset_x, item["y"]))