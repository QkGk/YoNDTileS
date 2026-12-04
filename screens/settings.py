import os
import pygame


class SettingsScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height

        # Palet warna dari desain Figma
        self.colors = {
            "bg": (7, 16, 22),                  # #071016
            "primary": (245, 248, 252),         # #f5f8fc
            "secondary": (182, 194, 205),       # #b6c2cd
            "muted": (113, 131, 144),           # #718390
            "divider": (57, 73, 85),            # #394955
            "sidebar_selected": (16, 28, 38),   # #101c26
            "accent": (129, 224, 235),          # #81e0eb
        }

        # Cari direktori aset secara dinamis dari root ProjectPianoo
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.asset_dir = os.path.join(base_dir, "assets")
        self.font_dir = os.path.join(base_dir, "assets", "fonts")

        self.fonts = self._load_fonts()
        self.bg_image = self._load_optional_image("settings-audio-background.png", (self.width, self.height))
        self.back_image = self._load_optional_image("back.png")
        self.handle_image = self._load_optional_image("slider-handle.png")

        # Skala proporsional agar pas dengan resolusi layar Pygame di main.py
        self.sidebar_w = int(self.width * 0.25)
        self.content_x = self.sidebar_w + 48
        self.content_right = self.width - 48

        # Area tombol Back di pojok kiri atas
        self.back_rect = pygame.Rect(24, 28, 190, 48)

        # Inisialisasi 3 slider audio
        spacing_y = max(130, (self.height - 210) // 3)
        start_y = 165

        self.sliders = [
            AudioSlider(
                self.content_x,
                self.content_right,
                start_y,
                "Master volume",
                "Overall volume for all game audio.",
                80,
                self.fonts,
                self.colors,
                self.handle_image,
            ),
            AudioSlider(
                self.content_x,
                self.content_right,
                start_y + spacing_y,
                "Music volume",
                "Playback volume of the selected track.",
                70,
                self.fonts,
                self.colors,
                self.handle_image,
            ),
            AudioSlider(
                self.content_x,
                self.content_right,
                start_y + spacing_y * 2,
                "Tiles effect",
                "Sound effects when you hit or miss a tile.",
                90,
                self.fonts,
                self.colors,
                self.handle_image,
            ),
        ]

        # Terapkan volume awal ke pygame.mixer
        self._apply_audio_volumes()

    def _get_font(self, filename, fallback_name, size, bold=False):
        font_path = os.path.join(self.font_dir, filename)
        if os.path.exists(font_path):
            return pygame.font.Font(font_path, size)
        return pygame.font.SysFont(fallback_name, size, bold=bold)

    def _load_fonts(self):
        return {
            "settings": self._get_font("Goldman-Regular.ttf", "arial", 26, bold=True),
            "eyebrow": self._get_font("JetBrainsMono-Regular.ttf", "consolas", 13, bold=True),
            "category": self._get_font("Goldman-Bold.ttf", "arial", 22, bold=True),
            "brand": self._get_font("JetBrainsMono-Regular.ttf", "consolas", 16),
            "heading": self._get_font("Goldman-Bold.ttf", "arial", 34, bold=True),
            "subtitle": self._get_font("Goldman-Regular.ttf", "arial", 17),
            "item_title": self._get_font("Goldman-Regular.ttf", "arial", 22),
            "value": self._get_font("JetBrainsMono-Regular.ttf", "consolas", 20, bold=True),
            "description": self._get_font("Goldman-Regular.ttf", "arial", 15),
        }

    def _load_optional_image(self, filename, scale_to=None):
        """Mencari gambar di folder assets/ atau assets/images/ tanpa error jika file belum ada."""
        candidates = [
            os.path.join(self.asset_dir, filename),
            os.path.join(self.asset_dir, "images", filename),
            os.path.join(self.asset_dir, "screens", filename),
        ]
        for path in candidates:
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                if scale_to:
                    img = pygame.transform.smoothscale(img, scale_to)
                return img
        return None

    def _apply_audio_volumes(self):
        """Menghitung volume akhir dari Master * Music dan menerapkannya ke pygame.mixer."""
        master = self.sliders[0].value / 100.0
        music = self.sliders[1].value / 100.0
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(master * music)

    def get_volumes(self):
        """Mengembalikan nilai volume (0.0 - 1.0) untuk dipakai oleh gameplay.py atau musicConfig.py."""
        master = self.sliders[0].value / 100.0
        music = self.sliders[1].value / 100.0
        sfx = self.sliders[2].value / 100.0
        return {
            "master": master,
            "music": master * music,
            "sfx": master * sfx,
        }

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MAIN_MENU"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MAIN_MENU"

        # Cek interaksi pada ketiga slider
        for slider in self.sliders:
            if slider.handle_event(event):
                self._apply_audio_volumes()

        return None

    def draw(self, surface):
        surface.blit(self.bg_image, (0, 0))
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        surface.blit(overlay, (0, 0))

        mouse_pos = pygame.mouse.get_pos()

        title = self.font_title.render("SETTINGS", True, (255, 255, 255))
        info = self.font_text.render("Placeholder — Pengaturan Audio & Kamera akan ditambahkan di sini.", True, (185, 195, 210))
        surface.blit(title, (self.width // 2 - title.get_width() // 2, 160))
        surface.blit(info, (self.width // 2 - info.get_width() // 2, 240))

        col = (95, 105, 125) if self.back_rect.collidepoint(mouse_pos) else (70, 78, 95)
        pygame.draw.rect(surface, col, self.back_rect, border_radius=10)
        txt = self.font_btn.render("< BACK", True, (255, 255, 255))
        surface.blit(txt, (self.back_rect.centerx - txt.get_width() // 2, self.back_rect.centery - txt.get_height() // 2))