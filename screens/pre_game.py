import math
from pathlib import Path
import pygame
import core.musicConfig as musicConfig
from screens.layar_dasar import LayarDasar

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

# Metadata tambahan per lagu (disamakan dengan ID di core/musicConfig.py)
TRACK_METADATA = {
    "happy_birthday": {
        "title": "Happy Birthday", "duration": "01:56", "bpm": 90,
        "genre": "Traditional", "artist": "Traditional", "time_sig": "4/4 TIME",
        "cover_key": "icon1",
    },
    "river_flows": {
        "title": "River Flows in You", "duration": "02:14", "bpm": 136,
        "genre": "Classical", "artist": "Yiruma", "time_sig": "4/4 TIME",
        "cover_key": "icon2",
    },
    "twinkle_star": {
        "title": "Twinkle Twinkle Little Star", "duration": "01:40", "bpm": 100,
        "genre": "Lullaby", "artist": "Traditional", "time_sig": "4/4 TIME",
        "cover_key": "icon3",
    },
    "canon_in_d": {
        "title": "Canon in D", "duration": "TBD", "bpm": None,
        "genre": "TBD", "artist": "TBD", "time_sig": "4/4 TIME",
        "cover_key": "canon",
    },
}


# Class halaman Pre-Game untuk memilih lagu, melihat detail track, dan memilih tingkat kesulitan
class PreGameScreen(LayarDasar):
    """Child Class dari LayarDasar untuk halaman pemilihan lagu dan tingkat kesulitan."""

    # Inisialisasi skala responsif, font, background, state pilihan lagu, dan hitbox tombol UI
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)

        self.sx = self.width / 1024.0
        self.sy = self.height / 576.0
        self.s = min(self.sx, self.sy)

        self._init_fonts()
        self.bg_surface = self._load_background()
        self.right_gradient = self._build_right_gradient()
        self._cover_cache = {}
        self._missing_cover_logged = set()

        # Encapsulation: state internal pemilihan lagu
        self._songs = []
        self._selected_index = 0
        self._selected_song_id = None
        self._difficulties = ("EASY", "NORMAL", "HARD")
        self._unlocked_difficulties = ("NORMAL",)
        self._selected_difficulty = "NORMAL"

        self.song_card_rects = []
        self.difficulty_rects = {}
        self.back_rect = pygame.Rect(36, 30, 44, 44)
        self.start_rect = pygame.Rect(
            self.width - int(200 * self.sx),
            self.height - int(72 * self.sy),
            int(174 * self.sx),
            int(46 * self.sy),
        )
        self.up_arrow_rect = pygame.Rect(0, 0, 40, 28)
        self.down_arrow_rect = pygame.Rect(0, 0, 40, 28)

        self._anim_time = 0.0
        self.refresh_songs()

    @property
    def selected_song_id(self):
        return self._selected_song_id

    @property
    def selected_difficulty(self) -> str:
        return self._selected_difficulty

    @selected_difficulty.setter
    def selected_difficulty(self, value: str):
        if value in self._unlocked_difficulties:
            self._selected_difficulty = value

    # Menyiapkan seluruh font UI yang ukurannya disesuaikan secara proporsional dengan resolusi layar
    def _init_fonts(self):
        self.font_title = pygame.font.SysFont("arial", max(18, int(23 * self.s)), bold=True)
        self.font_pill = pygame.font.SysFont("arial", max(9, int(10 * self.s)), bold=True)
        self.font_track_title = pygame.font.SysFont("arial", max(13, int(16 * self.s)), bold=True)
        self.font_track_meta = pygame.font.SysFont("arial", max(9, int(10 * self.s)))
        self.font_track_sel_title = pygame.font.SysFont("arial", max(17, int(22 * self.s)), bold=True)
        self.font_track_sel_meta = pygame.font.SysFont("arial", max(11, int(13 * self.s)))
        self.font_badge = pygame.font.SysFont("arial", max(8, int(9 * self.s)), bold=True)
        self.font_eyebrow = pygame.font.SysFont("arial", max(9, int(10 * self.s)))
        self.font_sel_label = pygame.font.SysFont("arial", max(9, int(11 * self.s)), bold=True)
        self.font_now_title = pygame.font.SysFont("arial", max(16, int(21 * self.s)), bold=True)
        self.font_artist = pygame.font.SysFont("arial", max(11, int(13 * self.s)))
        self.font_stats = pygame.font.SysFont("arial", max(8, int(9 * self.s)))
        self.font_diff = pygame.font.SysFont("arial", max(8, int(9 * self.s)), bold=True)
        self.font_start = pygame.font.SysFont("arial", max(18, int(23 * self.s)), bold=True)

    # Memuat gambar background Pre-Game dengan fallback gradien langit malam jika file tidak ditemukan
    def _load_background(self):
        """Memanfaatkan method warisan LayarDasar dengan fallback gradien malam."""
        loaded = self.muat_background(
            [
                "bgPregame_2.jpg", "bgPregame_2.png",
                "bg_pregame.jpg", "bg_pregame.png",
                "pregame_bg.jpg", "880d8c4b8798fffa.png",
            ],
            cover_scale=True,
            return_none_if_missing=True,
        )
        if loaded is not None:
            return loaded

        fallback = pygame.Surface((self.width, self.height)).convert()
        for y in range(self.height):
            t = y / max(1, self.height - 1)
            if t < 0.65:
                k = t / 0.65
                r = int(12 + (145 - 12) * (k ** 1.8))
                g = int(52 + (155 - 52) * (k ** 1.4))
                b = int(148 + (225 - 148) * k)
            else:
                k = (t - 0.65) / 0.35
                r = int(145 * (1 - k) + 10 * k)
                g = int(155 * (1 - k) + 32 * k)
                b = int(225 * (1 - k) + 64 * k)
            pygame.draw.line(fallback, (r, g, b), (0, y), (self.width, y))
        return fallback

    # Membuat overlay gradien gelap di sisi kanan agar panel informasi lagu lebih kontras
    def _build_right_gradient(self):
        grad = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for x in range(self.width):
            ratio = x / max(1, self.width - 1)
            alpha = int(18 + 115 * (ratio ** 2.2))
            pygame.draw.line(grad, (4, 14, 34, alpha), (x, 0), (x, self.height))
        return grad

    # Mengambil daftar lagu dari musicConfig lalu menggabungkannya dengan metadata lokal
    def refresh_songs(self):
        try:
            raw_playlist = musicConfig.get_playlist()
        except Exception:
            raw_playlist = []

        if not raw_playlist:
            raw_playlist = [
                {"id": "happy_birthday", "title": "Happy Birthday"},
                {"id": "river_flows", "title": "River Flows in You"},
                {"id": "twinkle_star", "title": "Twinkle Twinkle Little Star"},
                {"id": "canon_in_d", "title": "Canon in D"},
            ]

        self._songs = []
        for idx, item in enumerate(raw_playlist):
            sid = item["id"]
            meta = TRACK_METADATA.get(sid, {})
            raw_ts = item.get("time_signature")
            time_sig = f"{raw_ts} TIME" if raw_ts and "TIME" not in str(raw_ts).upper() else meta.get("time_sig", "4/4 TIME")

            self._songs.append({
                "id": sid,
                "num": f"{idx + 1:02d}",
                "title": item.get("title") or meta.get("title", sid.replace("_", " ").title()),
                "duration": item.get("duration") or meta.get("duration", "02:00"),
                "bpm": item.get("bpm") if "bpm" in item else meta.get("bpm", 100),
                "genre": item.get("genre") or meta.get("genre", "Classical"),
                "artist": item.get("artist") or meta.get("artist", "Piano Arrangement"),
                "time_sig": time_sig,
                "cover": item.get("cover"),
                "cover_key": meta.get("cover_key", sid.replace("_", " ")),
            })

        default_idx = next((i for i, s in enumerate(self._songs) if s["id"] == "river_flows"), 0)
        self._selected_index = min(default_idx, max(0, len(self._songs) - 1))
        self._selected_song_id = self._songs[self._selected_index]["id"] if self._songs else None

    # Mengembalikan tuple (id_lagu, kesulitan) yang sedang dipilih untuk diteruskan ke GameplayScreen
    def get_selection(self):
        return (self._selected_song_id, self._selected_difficulty)

    # Memindahkan indeks lagu terpilih secara melingkar (wrap-around)
    def _select_index(self, new_index):
        if not self._songs:
            return
        self._selected_index = new_index % len(self._songs)
        self._selected_song_id = self._songs[self._selected_index]["id"]

    # Memperbarui timer internal untuk animasi denyut waveform
    def update(self, dt=0.016, **kwargs):
        self._anim_time += dt

    # Menangani input keyboard, scroll wheel, dan klik mouse untuk memilih lagu serta memulai game
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return ("MAIN_MENU", None)
            elif event.key in (pygame.K_UP, pygame.K_w):
                self._select_index(self._selected_index - 1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self._select_index(self._selected_index + 1)
            elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                # EASY dan HARD terkunci, tetap di NORMAL
                self.selected_difficulty = "NORMAL"
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self._selected_song_id:
                return ("START_GAME", self._selected_song_id)

        elif event.type == pygame.MOUSEWHEEL:
            if event.y > 0:
                self._select_index(self._selected_index - 1)
            elif event.y < 0:
                self._select_index(self._selected_index + 1)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.back_rect.collidepoint(event.pos):
                return ("MAIN_MENU", None)
            if self.up_arrow_rect.collidepoint(pos):
                self._select_index(self._selected_index - 1)
                return (None, None)
            if self.down_arrow_rect.collidepoint(pos):
                self._select_index(self._selected_index + 1)
                return (None, None)
            for song_idx, rect in self.song_card_rects:
                if rect.collidepoint(pos):
                    self._select_index(song_idx)
                    return (None, None)
            for diff_name, rect in self.difficulty_rects.items():
                if rect.collidepoint(pos) and diff_name in self._unlocked_difficulties:
                    self.selected_difficulty = diff_name
                    return (None, None)
            if self.start_rect.collidepoint(pos) and self._selected_song_id is not None:
                return ("START_GAME", self._selected_song_id)

        return (None, None)

    # Memuat dan menyimpan cache gambar cover lagu dari folder assets (dengan fallback polos)
    def _get_cover_surface(self, song, size):
        """Memuat ikon/cover lagu dari folder assets sesuai penamaan tim."""
        cache_key = (song["id"], size)
        if cache_key in self._cover_cache:
            return self._cover_cache[cache_key]

        base_root = getattr(self, "root_dir", Path(__file__).resolve().parent.parent)

        explicit_cover = song.get("cover")
        if explicit_cover:
            explicit_path = Path(explicit_cover)
            if not explicit_path.is_absolute():
                explicit_path = base_root / explicit_path
            if explicit_path.exists():
                try:
                    img = pygame.image.load(str(explicit_path)).convert_alpha()
                    scaled = pygame.transform.smoothscale(img, (size, size))
                    self._cover_cache[cache_key] = scaled
                    return scaled
                except pygame.error:
                    pass

        cover_dirs = [
            base_root / "assets",
            base_root / "assets" / "icons",
            base_root / "assets" / "covers",
            base_root / "assets" / "images",
        ]

        sid = song["id"]
        ckey = song.get("cover_key", sid)
        candidate_stems = [
            ckey,
            ckey.replace(" ", "_"),
            sid,
            sid.replace("_", " "),
            f"icon_{ckey}",
            f"cover_{ckey}",
            f"cover_{sid}",
        ]

        for folder in cover_dirs:
            for stem in candidate_stems:
                for ext in (".png", ".jpg", ".jpeg", ".webp"):
                    candidate = folder / f"{stem}{ext}"
                    if candidate.exists():
                        try:
                            img = pygame.image.load(str(candidate)).convert_alpha()
                            scaled = pygame.transform.smoothscale(img, (size, size))
                            self._cover_cache[cache_key] = scaled
                            return scaled
                        except pygame.error:
                            pass

        if sid not in self._missing_cover_logged:
            self._missing_cover_logged.add(sid)
            print(f"[PreGameScreen] Cover aset '{ckey}' untuk '{sid}' belum ditemukan di folder assets/.")

        empty_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        empty_surf.fill((12, 36, 66, 220))
        self._cover_cache[cache_key] = empty_surf
        return empty_surf

    # Menggambar kotak UI transparan dengan sudut melengkung dan opsional efek cahaya neon (glow)
    def _draw_glow_rect(self, surface, rect, fill_rgba, border_rgba, radius=10, border_w=2, glow=False):
        if glow:
            pad = max(10, int(14 * self.s))
            glow_surf = pygame.Surface((rect.width + pad * 2, rect.height + pad * 2), pygame.SRCALPHA)
            for layer in range(3, 0, -1):
                inflate = layer * int(4 * self.s)
                alpha = int(28 / layer)
                g_rect = pygame.Rect(
                    pad - inflate // 2, pad - inflate // 2,
                    rect.width + inflate, rect.height + inflate,
                )
                pygame.draw.rect(
                    glow_surf, (CYAN_NEON[0], CYAN_NEON[1], CYAN_NEON[2], alpha),
                    g_rect, width=max(2, int(3 * self.s)), border_radius=radius + layer * 2,
                )
            surface.blit(glow_surf, (rect.x - pad, rect.y - pad))

        box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box, fill_rgba, (0, 0, rect.width, rect.height), border_radius=radius)
        if border_w > 0:
            pygame.draw.rect(box, border_rgba, (0, 0, rect.width, rect.height), width=border_w, border_radius=radius)
        surface.blit(box, rect.topleft)

    # Menggambar batang visualisasi audio (waveform) dengan animasi gelombang sinus
    def _draw_waveform(self, surface, x, y, width, max_height, bars, color_rgba, animated=True):
        count = len(bars)
        if count == 0:
            return
        gap = max(1.5, width / (count * 2.1))
        bar_w = max(2, int((width - gap * (count - 1)) / count))
        for i, h in enumerate(bars):
            pulse = (0.86 + 0.16 * math.sin(self._anim_time * 4.2 + i * 0.45)) if animated else 1.0
            bh = max(3, int((h / 31.0) * max_height * pulse))
            bx = int(x + i * (bar_w + gap))
            by = int(y + max_height - bh)
            bar_surf = pygame.Surface((bar_w, bh), pygame.SRCALPHA)
            pygame.draw.rect(bar_surf, color_rgba, (0, 0, bar_w, bh), border_radius=1)
            surface.blit(bar_surf, (bx, by))

    # Merender bagian header (tombol Back, judul "SELECT MUSIC", dan badge brand)
    def _draw_header(self, surface, mouse_pos):
        is_back_hover = self.back_rect.collidepoint(mouse_pos)
        arrow_color = (0, 210, 255) if is_back_hover else (255, 255, 255)

        box_fill = (0, 210, 255, 75) if is_back_hover else (0, 210, 255, 40)
        box_border = (0, 210, 255, 220) if is_back_hover else (0, 210, 255, 160)

        box_surf = pygame.Surface((self.back_rect.width, self.back_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box_surf, box_fill, box_surf.get_rect(), border_radius=10)
        pygame.draw.rect(box_surf, box_border, box_surf.get_rect(), width=1, border_radius=10)
        surface.blit(box_surf, self.back_rect.topleft)

        cx, cy = self.back_rect.center
        arrow_points = [
            (cx + 5, cy - 10),
            (cx - 6, cy),
            (cx + 5, cy + 10),
        ]
        pygame.draw.lines(surface, arrow_color, False, arrow_points, 3)
        text_x = self.back_rect.right + int(14 * self.sx)
        title_surf = self.font_title.render("SELECT MUSIC", True, TEXT_WHITE)
        surface.blit(title_surf, (text_x, self.back_rect.y + int(1 * self.sy)))

        pill_rect = pygame.Rect(
            text_x, self.back_rect.y + title_surf.get_height() + int(3 * self.sy),
            int(72 * self.sx), int(18 * self.sy),
        )
        self._draw_glow_rect(surface, pill_rect, PILL_BG, (0, 0, 0, 0), radius=max(3, int(4 * self.s)), border_w=0)
        brand_surf = self.font_pill.render("YonDTileS", True, TEXT_CYAN_LIGHT)
        surface.blit(
            brand_surf,
            (pill_rect.centerx - brand_surf.get_width() // 2, pill_rect.centery - brand_surf.get_height() // 2),
        )

    # Merender daftar kartu lagu di sisi kiri beserta panah navigasi atas/bawah dan highlight lagu terpilih
    def _draw_song_list(self, surface, mouse_pos):
        self.song_card_rects = []
        if not self._songs:
            return

        list_x, list_w, top_y = int(44 * self.sx), int(442 * self.sx), int(96 * self.sy)
        up_cx, up_cy = list_x + list_w // 2, top_y + int(10 * self.sy)
        self.up_arrow_rect = pygame.Rect(up_cx - 22, up_cy - 12, 44, 24)
        tri_w, tri_h = int(10 * self.s), int(10 * self.s)
        up_col = CYAN_BRIGHT if self.up_arrow_rect.collidepoint(mouse_pos) else (204, 235, 255)
        pygame.draw.polygon(
            surface, up_col,
            [(up_cx, up_cy - tri_h // 2), (up_cx - tri_w, up_cy + tri_h // 2), (up_cx + tri_w, up_cy + tri_h // 2)],
        )

        total = len(self._songs)
        if total <= 4:
            visible_indices = list(range(total))
        else:
            start = max(0, min(self._selected_index - 1, total - 4))
            visible_indices = list(range(start, start + 4))

        cur_y = up_cy + int(22 * self.sy)
        gap_y = int(13 * self.sy)

        for pos_idx, song_idx in enumerate(visible_indices):
            song = self._songs[song_idx]
            is_selected = song_idx == self._selected_index
            is_last_dim = (pos_idx == len(visible_indices) - 1) and (len(visible_indices) >= 4) and not is_selected

            if is_selected:
                cw, ch, cx, pad, radius = list_w, int(134 * self.sy), list_x, int(10 * self.s), max(8, int(13 * self.s))
            elif is_last_dim:
                cw, ch, cx, pad, radius = int(360 * self.sx), int(56 * self.sy), list_x + int(45 * self.sx), int(3 * self.s), max(6, int(8 * self.s))
            else:
                cw, ch, cx, pad, radius = int(388 * self.sx), int(74 * self.sy), list_x + int(26 * self.sx), int(7 * self.s), max(6, int(8 * self.s))

            cover_size = ch - pad * 2
            card_rect = pygame.Rect(cx, cur_y, cw, ch)
            self.song_card_rects.append((song_idx, card_rect))
            is_hover = card_rect.collidepoint(mouse_pos)

            if is_selected:
                self._draw_glow_rect(surface, card_rect, CARD_SELECTED_BG, CARD_SELECTED_BORDER, radius=radius, border_w=max(2, int(2 * self.s)), glow=True)
            elif is_last_dim:
                self._draw_glow_rect(surface, card_rect, CARD_DIM_BG, CARD_HOVER_BORDER if is_hover else CARD_BORDER, radius=radius, border_w=1)
            else:
                self._draw_glow_rect(surface, card_rect, CARD_HOVER_BG if is_hover else CARD_BG, CARD_HOVER_BORDER if is_hover else CARD_BORDER, radius=radius, border_w=1)

            cover_surf = self._get_cover_surface(song, cover_size)
            cover_rect = pygame.Rect(card_rect.x + pad, card_rect.y + pad, cover_size, cover_size)
            surface.blit(cover_surf, cover_rect.topleft)
            pygame.draw.rect(surface, CYAN_BRIGHT if is_selected else (178, 214, 242), cover_rect, width=1, border_radius=max(3, int(5 * self.s)))

            copy_x = cover_rect.right + int((18 if is_selected else 12) * self.sx)
            bpm_label = f"{song['bpm']} BPM" if song["bpm"] is not None else "TBD"
            title_str = f"{song['num']} | {song['title']}"
            meta_str = f"{song['duration']}   |   {bpm_label}   |   {song['genre']}"

            if is_selected:
                surface.blit(self.font_track_sel_title.render(title_str, True, TEXT_WHITE), (copy_x, card_rect.y + int(18 * self.sy)))
                surface.blit(self.font_track_sel_meta.render(meta_str, True, TEXT_MUTED), (copy_x, card_rect.y + int(48 * self.sy)))
                wave_h = int(28 * self.sy)
                self._draw_waveform(surface, copy_x, card_rect.bottom - wave_h - int(16 * self.sy), int(95 * self.sx), wave_h, SHORT_WAVE, (87, 232, 250, 215), animated=True)
                badge_w, badge_h = int(66 * self.sx), int(20 * self.sy)
                badge_rect = pygame.Rect(card_rect.right - badge_w - int(16 * self.sx), card_rect.bottom - badge_h - int(18 * self.sy), badge_w, badge_h)
                self._draw_glow_rect(surface, badge_rect, BADGE_BG, BADGE_BORDER, radius=4, border_w=1)
                b_txt = self.font_badge.render("SELECTED", True, TEXT_CYAN_LIGHT)
                surface.blit(b_txt, (badge_rect.centerx - b_txt.get_width() // 2, badge_rect.centery - b_txt.get_height() // 2))
            else:
                t_surf = self.font_track_title.render(title_str, True, (210, 224, 238) if is_last_dim else TEXT_WHITE)
                m_surf = self.font_track_meta.render(meta_str, True, (145, 170, 195) if is_last_dim else TEXT_MUTED)
                total_h = t_surf.get_height() + int(5 * self.sy) + m_surf.get_height()
                start_ty = card_rect.centery - total_h // 2
                surface.blit(t_surf, (copy_x, start_ty))
                surface.blit(m_surf, (copy_x, start_ty + t_surf.get_height() + int(5 * self.sy)))

            cur_y += ch + gap_y

        down_cx, down_cy = list_x + list_w // 2, cur_y + int(4 * self.sy)
        self.down_arrow_rect = pygame.Rect(down_cx - 22, down_cy - 12, 44, 24)
        down_col = CYAN_BRIGHT if self.down_arrow_rect.collidepoint(mouse_pos) else (204, 235, 255)
        pygame.draw.polygon(
            surface, down_col,
            [(down_cx, down_cy + tri_h // 2), (down_cx - tri_w, down_cy - tri_h // 2), (down_cx + tri_w, down_cy - tri_h // 2)],
        )

    # Merender panel detail lagu terpilih di sisi kanan (cover, info BPM/durasi, pilihan difficulty, dan waveform)
    def _draw_track_info(self, surface, mouse_pos):
        if not self._songs:
            return
        selected = self._songs[self._selected_index]

        panel_rect = pygame.Rect(int(558 * self.sx), int(214 * self.sy), int(436 * self.sx), int(170 * self.sy))
        self._draw_glow_rect(surface, panel_rect, NOW_PLAYING_BG, NOW_PLAYING_BORDER, radius=max(8, int(11 * self.s)), border_w=1)

        pad = int(16 * self.s)
        cover_size = panel_rect.height - pad * 2
        cover_rect = pygame.Rect(panel_rect.x + pad, panel_rect.y + pad, cover_size, cover_size)
        surface.blit(self._get_cover_surface(selected, cover_size), cover_rect.topleft)
        pygame.draw.rect(surface, (184, 237, 255), cover_rect, width=1, border_radius=max(6, int(10 * self.s)))

        info_x = cover_rect.right + int(24 * self.sx)
        bpm_val = selected["bpm"] if selected["bpm"] is not None else "TBD"
        eyebrow = self.font_eyebrow.render("NOW PLAYING", True, TEXT_CYAN_LIGHT)
        sel_lbl = self.font_sel_label.render("SELECTED TRACK", True, TEXT_WHITE)
        title_surf = self.font_now_title.render(selected["title"], True, TEXT_WHITE)
        artist_surf = self.font_artist.render(f"{selected['artist']} / {selected['genre']}", True, TEXT_MUTED)
        stats_surf = self.font_stats.render(f"LENGTH  {selected['duration']}   |   BPM  {bpm_val}   |   {selected['time_sig']}", True, TEXT_MUTED)

        y_cursor = panel_rect.y + int(10 * self.sy)
        for surf_item, spacing in [(eyebrow, 2), (sel_lbl, 6), (title_surf, 3), (artist_surf, 7), (stats_surf, 10)]:
            surface.blit(surf_item, (info_x, y_cursor))
            y_cursor += surf_item.get_height() + int(spacing * self.sy)

        self.difficulty_rects = {}
        btn_h = int(19 * self.sy)
        cur_bx = info_x
        for diff in self._difficulties:
            is_unlocked = diff in self._unlocked_difficulties
            is_active = self._selected_difficulty == diff
            lbl_surf = self.font_diff.render(diff, True, TEXT_WHITE if is_active else TEXT_LOCKED)
            btn_w = lbl_surf.get_width() + int(14 * self.sx)
            b_rect = pygame.Rect(cur_bx, y_cursor, btn_w, btn_h)
            self.difficulty_rects[diff] = b_rect

            if is_unlocked:
                is_hover = b_rect.collidepoint(mouse_pos)
                bg_col = DIFF_HOVER_BG if is_hover else DIFF_ACTIVE_BG
                border_col = DIFF_HOVER_BORDER if is_hover else DIFF_ACTIVE_BORDER
            else:
                bg_col = DIFF_LOCKED_BG
                border_col = DIFF_LOCKED_BORDER

            self._draw_glow_rect(surface, b_rect, bg_col, border_col, radius=4, border_w=1)
            surface.blit(lbl_surf, (b_rect.x + int(7 * self.sx), b_rect.centery - lbl_surf.get_height() // 2))
            cur_bx += btn_w + int(6 * self.sx)

        wave_y = y_cursor + btn_h + int(8 * self.sy)
        wave_w = panel_rect.right - info_x - int(16 * self.sx)
        wave_h = max(12, panel_rect.bottom - wave_y - int(8 * self.sy))
        self._draw_waveform(surface, info_x, wave_y, wave_w, wave_h, LONG_WAVE, (180, 215, 240, 155), animated=True)

    # Merender tombol START dengan efek glow neon di pojok kanan bawah
    def _draw_start_button(self, surface, mouse_pos):
        is_hover = self.start_rect.collidepoint(mouse_pos)
        self._draw_glow_rect(surface, self.start_rect, START_HOVER_BG if is_hover else START_BG, START_BORDER, radius=max(7, int(9 * self.s)), border_w=max(2, int(2 * self.s)), glow=True)

        txt_surf = self.font_start.render("START", True, TEXT_WHITE)
        chev_gap, chev_w, chev_h = int(12 * self.sx), int(6 * self.s), int(7 * self.s)
        total_w = txt_surf.get_width() + chev_gap + chev_w * 2
        start_x = self.start_rect.centerx - total_w // 2
        surface.blit(txt_surf, (start_x, self.start_rect.centery - txt_surf.get_height() // 2))

        cx, cy = start_x + txt_surf.get_width() + chev_gap, self.start_rect.centery
        stroke = max(2, int(2.2 * self.s))
        for offset in (0, int(7 * self.sx)):
            pygame.draw.lines(surface, CYAN_NEON, False, [(cx + offset, cy - chev_h), (cx + offset + chev_w, cy), (cx + offset, cy + chev_h)], stroke)

    # Merender seluruh komponen layar Pre-Game secara berurutan
    def draw(self, surface, **kwargs):
        surface.fill(BG_BASE)
        surface.blit(self.bg_surface, (0, 0))
        surface.blit(self.right_gradient, (0, 0))

        mouse_pos = pygame.mouse.get_pos()
        self._draw_header(surface, mouse_pos)
        self._draw_song_list(surface, mouse_pos)
        self._draw_track_info(surface, mouse_pos)
        self._draw_start_button(surface, mouse_pos)