from pathlib import Path
import pygame
from screens.layar_dasar import LayarDasar

<<<<<<< Updated upstream
try:
    import core.musicConfig as musicConfig
except ModuleNotFoundError:
    import musicConfig
=======
# Palet warna sesuai desain referensi YonDTileS
BG_BASE = (7, 22, 46)
TEXT_WHITE = (245, 250, 255)
TEXT_MUTED = (168, 196, 219)
TEXT_LOCKED = (105, 130, 152)
TEXT_CYAN_LIGHT = (204, 235, 255)
CYAN_NEON = (87, 232, 250)
CYAN_BRIGHT = (140, 240, 255)

PILL_BG = (61, 125, 199, 145)
CARD_BG = (6, 31, 59, 198)
CARD_HOVER_BG = (6, 38, 69, 224)
CARD_SELECTED_BG = (6, 33, 64, 235)
CARD_DIM_BG = (6, 31, 59, 148)

CARD_BORDER = (97, 184, 219, 65)
CARD_HOVER_BORDER = (140, 240, 255, 165)
CARD_SELECTED_BORDER = (87, 232, 250, 240)

BADGE_BG = (26, 99, 140, 205)
BADGE_BORDER = (140, 240, 255, 145)

NOW_PLAYING_BG = (6, 31, 56, 138)
NOW_PLAYING_BORDER = (130, 214, 242, 68)

DIFF_LOCKED_BG = (6, 26, 48, 110)
DIFF_LOCKED_BORDER = (95, 130, 155, 70)
DIFF_ACTIVE_BG = (13, 69, 99, 235)
DIFF_ACTIVE_BORDER = (87, 232, 250, 205)
DIFF_HOVER_BG = (20, 96, 134, 250)
DIFF_HOVER_BORDER = (140, 240, 255, 245)

START_BG = (6, 46, 64, 225)
START_HOVER_BG = (10, 75, 97, 240)
START_BORDER = (87, 232, 250, 245)

SHORT_WAVE = [10, 17, 24, 31, 20, 12, 23, 30, 17, 11, 14, 23, 26, 17, 30, 15, 10, 19]
LONG_WAVE = [
    9, 14, 7, 18, 12, 24, 17, 9, 20, 13, 8, 15, 23, 10, 18, 12, 6, 21, 15, 8, 17, 13, 22, 9, 16,
    11, 20, 7, 14, 18, 10, 22, 12, 8, 17, 11, 21, 14, 9, 18, 13, 7, 20, 11, 15, 8, 19, 12, 22, 10,
]

# Key disamakan dengan ID di core/musicConfig.py, cover_key disamakan dengan nama file aset tim
TRACK_METADATA = {
    "happy_birthday": {
        "title": "Happy Birthday", "duration": "01:56", "bpm": 90,
        "genre": "Traditional", "artist": "Traditional", "time_sig": "4/4 beats",
        "cover_key": "icon1",
    },
    "river_flows": {
        "title": "River Flows in You", "duration": "02:14", "bpm": 136,
        "genre": "Classical", "artist": "Yiruma", "time_sig": "4/4 beats",
        "cover_key": "icon2",
    },
    "twinkle_star": {
        "title": "Twinkle Twinkle Little Star", "duration": "01:40", "bpm": 100,
        "genre": "Lullaby", "artist": "Traditional", "time_sig": "4/4 beats",
        "cover_key": "icon3",
    },
}
>>>>>>> Stashed changes


class PreGameScreen(LayarDasar):
    """Child Class untuk layar pemilihan lagu sebelum permainan dimulai."""

    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)

        # Palet warna elemen UI daftar lagu dan tombol navigasi
        self.bg_color = (12, 20, 34)
        self.white = (245, 248, 255)
        self.muted_text = (115, 138, 165)
        self.accent_cyan = (40, 210, 250)
        self.card_bg = (10, 20, 34, 215)
        self.card_hover = (18, 34, 56, 230)
        self.card_selected = (14, 28, 48, 240)
        self.thumb_bg = (22, 46, 68)
        self.thumb_border = (55, 105, 135)
        self.bar_black = (4, 6, 12)
        self.bar_border = (95, 110, 130)

        # Inisialisasi font judul lagu, metadata (BPM/durasi), dan tombol START
        self.font_title = pygame.font.SysFont("consolas", 22, bold=True)
        self.font_title_compact = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_meta = pygame.font.SysFont("consolas", 12, bold=True)
        self.font_num = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_start = pygame.font.SysFont("consolas", 46, bold=True)

        # Memuat background melalui method warisan dari LayarDasar
        self.bg_surface = self.muat_background(
            ["bgPregame_2.jpg", "bgPregame_2.jpeg", "bgPregame_2.png"],
            fallback_color=self.bg_color,
        )

        # Memuat gambar thumbnail untuk masing-masing kartu lagu
        self.card_icons = [
            self._load_thumbnail_asset("icon1"),
            self._load_thumbnail_asset("icon2"),
            self._load_thumbnail_asset("icon3"),
        ]

        self.songs = []
        self.selected_song_id = None
        self.song_cards = []
        self.scroll_offset = 0

        # Koordinat & area klik tombol BACK di pojok kiri atas
        self.back_center = (int(self.width * 0.045), int(self.height * 0.082))
        self.back_radius = int(self.height * 0.042)
        self.back_rect = pygame.Rect(
            self.back_center[0] - self.back_radius - 6,
            self.back_center[1] - self.back_radius - 6,
            (self.back_radius + 6) * 2,
            (self.back_radius + 6) * 2,
        )

        # Area klik tombol START di pojok kanan bawah
        start_w = int(self.width * 0.45)
        start_h = int(self.height * 0.13)
        self.start_rect = pygame.Rect(
            self.width - start_w,
            self.height - start_h,
            start_w,
            start_h,
        )

        self.refresh_songs()

    def _load_thumbnail_asset(self, base_name):
        """Mencari gambar icon thumbnail lagu di berbagai folder aset."""
        search_dirs = [
            self.root_dir / "asset",
            self.root_dir / "assets",
            self.root_dir / "assets" / "images",
            self.root_dir / "public" / "assets" / "python",
            self.root_dir,
            Path("asset"),
            Path("."),
        ]
        extensions = [".png", ".jpg", ".jpeg", ".webp"]

        for folder in search_dirs:
            for ext in extensions:
                img_path = folder / f"{base_name}{ext}"
                if img_path.exists():
                    return pygame.image.load(str(img_path)).convert_alpha()
        return None

    def _fit_cover_image(self, img_surf, target_w, target_h):
        """Memotong dan menskalakan gambar thumbnail secara proporsional (center crop)."""
        iw, ih = img_surf.get_size()
        scale = max(target_w / max(1, iw), target_h / max(1, ih))
        new_w = max(1, int(round(iw * scale)))
        new_h = max(1, int(round(ih * scale)))
        scaled = pygame.transform.smoothscale(img_surf, (new_w, new_h))

        crop_x = (new_w - target_w) // 2
        crop_y = (new_h - target_h) // 2
        return scaled.subsurface((crop_x, crop_y, target_w, target_h)).copy()

    def refresh_songs(self):
        """Memuat ulang daftar lagu dari musicConfig dan menyusun posisi kartu lagu."""
        self.songs = musicConfig.get_playlist()
        if self.songs and self.selected_song_id is None:
            self.selected_song_id = self.songs[0]["id"]

        self.song_cards = []
        card_x = int(self.width * 0.016)
        card_w = int(self.width * 0.45)
        card_h = int(self.height * 0.20)
        card_gap = int(self.height * 0.032)
        start_y = int(self.height * 0.175)

        for idx, song in enumerate(self.songs):
            rect = pygame.Rect(card_x, start_y + idx * (card_h + card_gap), card_w, card_h)
            self.song_cards.append((song, rect))

    def handle_event(self, event):
        """Menangani navigasi keyboard (atas/bawah/Enter/ESC) dan klik mouse pada kartu lagu."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return ("MAIN_MENU", None)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.selected_song_id is not None:
                return ("START_GAME", self.selected_song_id)
            elif event.key == pygame.K_DOWN and self.songs:
                ids = [s["id"] for s in self.songs]
                if self.selected_song_id in ids:
                    idx = (ids.index(self.selected_song_id) + 1) % len(ids)
                    self.selected_song_id = ids[idx]
            elif event.key == pygame.K_UP and self.songs:
                ids = [s["id"] for s in self.songs]
                if self.selected_song_id in ids:
                    idx = (ids.index(self.selected_song_id) - 1) % len(ids)
                    self.selected_song_id = ids[idx]

        # Mendukung scroll mouse jika daftar lagu lebih dari 4
        if event.type == pygame.MOUSEWHEEL and len(self.song_cards) > 4:
            max_scroll = max(0, (len(self.song_cards) - 4) * int(self.height * 0.232))
            self.scroll_offset = max(-max_scroll, min(0, self.scroll_offset + event.y * 35))

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return ("MAIN_MENU", None)

            if self.start_rect.collidepoint(event.pos) and self.selected_song_id is not None:
                return ("START_GAME", self.selected_song_id)

            for song, base_rect in self.song_cards:
                rect = base_rect.move(0, self.scroll_offset)
                if rect.collidepoint(event.pos):
                    self.selected_song_id = song["id"]
                    return (None, None)

        return (None, None)

    def _draw_top_bar(self, surface, mouse_pos):
        """Menggambar bilah atas hitam menyudut beserta ikon tombol kembali."""
        top_strip_h = int(self.height * 0.095)
        pygame.draw.rect(surface, (8, 12, 22), (0, 0, self.width, top_strip_h))
        pygame.draw.line(surface, self.bar_border, (0, top_strip_h), (self.width, top_strip_h), 1)

        poly_points = [
            (0, 0),
            (int(self.width * 0.605), 0),
            (int(self.width * 0.475), int(self.height * 0.15)),
            (0, int(self.height * 0.15)),
        ]
        pygame.draw.polygon(surface, self.bar_black, poly_points)
        pygame.draw.lines(surface, self.bar_border, False, poly_points[1:], 2)

        is_hover = self.back_rect.collidepoint(mouse_pos)
        circle_r = self.back_radius + (2 if is_hover else 0)
        circle_col = self.accent_cyan if is_hover else (245, 245, 245)
        pygame.draw.circle(surface, circle_col, self.back_center, circle_r)

        cx, cy = self.back_center
        arm = int(circle_r * 0.36)
        chevron_pts = [
            (cx + arm // 2, cy - arm),
            (cx - arm // 2 - 2, cy),
            (cx + arm // 2, cy + arm),
        ]
        pygame.draw.lines(surface, self.bar_black, False, chevron_pts, max(4, circle_r // 6))

    def _draw_start_button(self, surface, mouse_pos):
        """Menggambar panel tombol START >> bersudut miring di kanan bawah."""
        is_enabled = self.selected_song_id is not None
        is_hover = is_enabled and self.start_rect.collidepoint(mouse_pos)

        outer_pts = [
            (int(self.width * 0.595), int(self.height * 0.858)),
            (self.width, int(self.height * 0.858)),
            (self.width, self.height),
            (int(self.width * 0.475), self.height),
        ]
        pygame.draw.lines(surface, (55, 68, 88), False, [outer_pts[3], outer_pts[0], outer_pts[1]], 1)

        inner_pts = [
            (int(self.width * 0.635), int(self.height * 0.868)),
            (self.width, int(self.height * 0.868)),
            (self.width, self.height),
            (int(self.width * 0.515), self.height),
        ]
        fill_col = (14, 24, 42) if is_hover else self.bar_black
        border_col = self.accent_cyan if is_hover else self.bar_border

        pygame.draw.polygon(surface, fill_col, inner_pts)
        pygame.draw.lines(surface, border_col, False, [inner_pts[3], inner_pts[0], inner_pts[1]], 2)

        txt_col = self.accent_cyan if is_hover else (self.white if is_enabled else (120, 125, 135))
        start_surf = self.font_start.render("START", True, txt_col)
        tx = int(self.width * 0.642)
        ty = int(self.height * 0.935) - start_surf.get_height() // 2
        surface.blit(start_surf, (tx, ty))

        # Menggambar panah ganda ">>" di sebelah tulisan START
        ax = tx + start_surf.get_width() + 26
        ay = int(self.height * 0.935)
        ah = 14
        aw = 12
        for offset in (0, 15):
            pts = [
                (ax + offset, ay - ah),
                (ax + offset + aw, ay),
                (ax + offset, ay + ah),
            ]
            pygame.draw.lines(surface, txt_col, False, pts, 4)

    def draw(self, surface):
        """Merender latar belakang, daftar kartu lagu, bilah atas, dan tombol START."""
        surface.blit(self.bg_surface, (0, 0))
        mouse_pos = pygame.mouse.get_pos()

        if not self.song_cards:
            empty_txt = self.font_title.render("Tidak ada lagu di assets/sounds", True, (255, 110, 110))
            surface.blit(empty_txt, (40, 220))
        else:
            for idx, (song, base_rect) in enumerate(self.song_cards):
                rect = base_rect.move(0, self.scroll_offset)
                if rect.bottom < int(self.height * 0.14) or rect.top > self.height:
                    continue

                is_selected = song["id"] == self.selected_song_id
                is_hover = rect.collidepoint(mouse_pos)

                # Latar belakang kartu semi-transparan
                card_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                if is_selected:
                    card_surf.fill(self.card_selected)
                elif is_hover:
                    card_surf.fill(self.card_hover)
                else:
                    card_surf.fill(self.card_bg)
                surface.blit(card_surf, rect.topleft)

                # Garis tepi biru cyan jika lagu sedang dipilih
                if is_selected:
                    pygame.draw.rect(surface, self.accent_cyan, rect, width=1)
                    pygame.draw.rect(surface, self.accent_cyan, (rect.x, rect.y, 4, rect.height))
                else:
                    pygame.draw.rect(surface, (42, 62, 88), rect, width=1)

                # Gambar kotak thumbnail lagu
                thumb_margin = int(rect.height * 0.17)
                thumb_size = rect.height - (thumb_margin * 2)
                thumb_rect = pygame.Rect(rect.x + thumb_margin, rect.y + thumb_margin, thumb_size, thumb_size)
                pygame.draw.rect(surface, self.thumb_bg, thumb_rect)

                icon_raw = self.card_icons[idx] if idx < len(self.card_icons) else None
                if icon_raw is not None:
                    fitted_icon = self._fit_cover_image(icon_raw, thumb_rect.width, thumb_rect.height)
                    surface.blit(fitted_icon, thumb_rect.topleft)

                border_col = self.accent_cyan if is_selected else self.thumb_border
                pygame.draw.rect(surface, border_col, thumb_rect, width=1)

                # Nomor urut lagu (01, 02, 03)
                num_col = self.accent_cyan if is_selected else self.muted_text
                num_surf = self.font_num.render(f"{idx + 1:02d}", True, num_col)
                num_x = rect.right - num_surf.get_width() - 24
                surface.blit(num_surf, (num_x, rect.y + 14))

                # Judul lagu & informasi durasi/BPM/genre
                text_x = thumb_rect.right + 20
                max_title_w = (num_x - 12) - text_x
                title_text = song.get("title", "Title")

                title_surf = self.font_title.render(title_text, True, self.white)
                if title_surf.get_width() > max_title_w:
                    title_surf = self.font_title_compact.render(title_text, True, self.white)

                duration_str = song.get("duration", "02:30")
                bpm_val = song.get("bpm", 120)
                genre_str = song.get("genre", "Genre")
                meta_text = f"{duration_str} / {bpm_val} BPM / {genre_str}"

                meta_col = self.accent_cyan if is_selected else self.muted_text
                meta_surf = self.font_meta.render(meta_text, True, meta_col)

                surface.blit(title_surf, (text_x, thumb_rect.y + 10))
                surface.blit(meta_surf, (text_x, thumb_rect.bottom - meta_surf.get_height() - 10))

        self._draw_top_bar(surface, mouse_pos)
        self._draw_start_button(surface, mouse_pos)