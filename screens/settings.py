import os
import pygame


class AudioSlider:
    """Komponen slider audio bergaya desain Figma untuk Pygame."""

    def __init__(self, track_start, track_end, top, title, description, initial_value, fonts, colors, handle_img=None):
        self.track_start = track_start
        self.track_end = track_end
        self.track_width = track_end - track_start
        self.top = top
        self.title = title
        self.description = description
        self.value = initial_value
        self.fonts = fonts
        self.colors = colors
        self.handle_img = handle_img
        self.dragging = False

        # Area interaksi klik & seret (diperlebar secara vertikal agar mudah diklik)
        self.hit_rect = pygame.Rect(
            track_start - 16,
            top + 75,
            self.track_width + 32,
            40,
        )

    def _value_to_x(self):
        return int(self.track_start + (self.track_width * self.value / 100))

    def _update_from_mouse_x(self, mouse_x):
        ratio = (mouse_x - self.track_start) / self.track_width
        raw_val = round(ratio * 100)
        self.value = max(0, min(100, raw_val))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hit_rect.collidepoint(event.pos):
                self.dragging = True
                self._update_from_mouse_x(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_from_mouse_x(event.pos[0])
            return True
        return False

    def draw(self, surface):
        # Judul item (kiri) & Persentase (kanan)
        title_surf = self.fonts["item_title"].render(self.title, True, self.colors["primary"])
        surface.blit(title_surf, (self.track_start, self.top))

        val_surf = self.fonts["value"].render(f"{self.value}%", True, self.colors["primary"])
        surface.blit(val_surf, (self.track_end - val_surf.get_width(), self.top + 3))

        # Deskripsi
        desc_surf = self.fonts["description"].render(self.description, True, self.colors["secondary"])
        surface.blit(desc_surf, (self.track_start, self.top + 36))

        # Garis track latar belakang (divider) & garis aktif (accent)
        track_y = self.top + 93
        track_h = 4
        curr_x = self._value_to_x()

        pygame.draw.rect(
            surface,
            self.colors["divider"],
            (self.track_start, track_y, self.track_width, track_h),
            border_radius=2,
        )
        if curr_x > self.track_start:
            pygame.draw.rect(
                surface,
                self.colors["accent"],
                (self.track_start, track_y, curr_x - self.track_start, track_h),
                border_radius=2,
            )

        # Handle slider (menggunakan aset gambar jika ada, atau fallback lingkaran bergaya Figma)
        center_y = track_y + track_h // 2
        if self.handle_img:
            rect = self.handle_img.get_rect(center=(curr_x, center_y))
            surface.blit(self.handle_img, rect)
        else:
            pygame.draw.circle(surface, self.colors["accent"], (curr_x, center_y), 11)
            pygame.draw.circle(surface, self.colors["bg"], (curr_x, center_y), 5)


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
        # 1. Latar Belakang
        if self.bg_image:
            surface.blit(self.bg_image, (0, 0))
        else:
            surface.fill(self.colors["bg"])

        mouse_pos = pygame.mouse.get_pos()

        # 2. Garis pemisah vertikal Sidebar
        pygame.draw.line(
            surface,
            self.colors["divider"],
            (self.sidebar_w, 0),
            (self.sidebar_w, self.height),
            1,
        )

        # 3. Tombol Back + Judul "Settings" di Sidebar
        is_back_hover = self.back_rect.collidepoint(mouse_pos)
        if is_back_hover:
            pygame.draw.rect(surface, self.colors["sidebar_selected"], self.back_rect, border_radius=8)

        if self.back_image:
            surface.blit(self.back_image, (32, 36))
        else:
            # Ikon panah kembali jika gambar back.png belum ada
            arrow_col = self.colors["accent"] if is_back_hover else self.colors["primary"]
            pygame.draw.lines(surface, arrow_col, False, [(52, 42), (40, 52), (52, 62)], 3)
            pygame.draw.line(surface, arrow_col, (40, 52), (62, 52), 3)

        settings_txt = self.fonts["settings"].render("Settings", True, self.colors["primary"])
        surface.blit(settings_txt, (82, 37))

        # 4. Label "PREFERENCES" & Kategori aktif "Audio"
        eyebrow_txt = self.fonts["eyebrow"].render("PREFERENCES", True, self.colors["secondary"])
        surface.blit(eyebrow_txt, (32, 118))

        cat_rect = pygame.Rect(18, 152, self.sidebar_w - 36, 54)
        pygame.draw.rect(surface, self.colors["sidebar_selected"], cat_rect, border_radius=4)
        pygame.draw.rect(surface, self.colors["accent"], (18, 152, 4, 54))

        cat_txt = self.fonts["category"].render("Audio", True, self.colors["primary"])
        surface.blit(cat_txt, (38, 165))

        # Watermark "YoNDtileS" di kiri bawah sidebar
        brand_txt = self.fonts["brand"].render("YoNDtileS", True, self.colors["muted"])
        surface.blit(brand_txt, (32, self.height - 46))

        # 5. Header Konten Kanan ("Audio" + Subjudul + Garis Divider)
        heading_txt = self.fonts["heading"].render("Audio", True, self.colors["primary"])
        surface.blit(heading_txt, (self.content_x, 34))

        sub_txt = self.fonts["subtitle"].render("Balance the sound of your session.", True, self.colors["secondary"])
        surface.blit(sub_txt, (self.content_x, 82))

        pygame.draw.line(
            surface,
            self.colors["divider"],
            (self.content_x, 125),
            (self.content_right, 125),
            1,
        )

        # 6. Gambar Ketiga Slider Audio
        for slider in self.sliders:
            slider.draw(surface)

        # 7. Garis Divider Bawah
        pygame.draw.line(
            surface,
            self.colors["divider"],
            (self.content_x, self.height - 46),
            (self.content_right, self.height - 46),
            1,
        )