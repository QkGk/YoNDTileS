import math
from pathlib import Path
import sys
import pygame

# Pastikan root proyek terdaftar di sys.path agar core.musicConfig selalu ditemukan
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import core.musicConfig as musicConfig  # pyright: ignore[reportMissingImports]


# Palet warna sesuai desain referensi YonDTileS
BG_BASE = (7, 22, 46)
TEXT_WHITE = (245, 250, 255)
TEXT_MUTED = (168, 196, 219)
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

DIFF_BG = (6, 36, 64, 155)
DIFF_BORDER = (140, 186, 212, 115)
DIFF_ACTIVE_BG = (13, 69, 99, 235)
DIFF_ACTIVE_BORDER = (87, 232, 250, 205)

START_BG = (6, 46, 64, 225)
START_HOVER_BG = (10, 75, 97, 240)
START_BORDER = (87, 232, 250, 245)

# Data tinggi bar waveform dari desain UI
SHORT_WAVE = [10, 17, 24, 31, 20, 12, 23, 30, 17, 11, 14, 23, 26, 17, 30, 15, 10, 19]
LONG_WAVE = [
    9, 14, 7, 18, 12, 24, 17, 9, 20, 13, 8, 15, 23, 10, 18, 12, 6, 21, 15, 8, 17, 13, 22, 9, 16,
    11, 20, 7, 14, 18, 10, 22, 12, 8, 17, 11, 21, 14, 9, 18, 13, 7, 20, 11, 15, 8, 19, 12, 22, 10,
]

# Metadata tambahan untuk memperkaya data dari musicConfig.get_playlist()
TRACK_METADATA = {
    "happy_birthday": {
        "title": "Happy Birthday",
        "duration": "01:56",
        "bpm": 90,
        "genre": "Traditional",
        "artist": "Traditional",
        "time_sig": "4/4 TIME",
        "cover_key": "birthday",
    },
    "river_flows": {
        "title": "River Flows in You",
        "duration": "02:14",
        "bpm": 136,
        "genre": "Classical",
        "artist": "Yiruma",
        "time_sig": "4/4 TIME",
        "cover_key": "river",
    },
    "twinkle": {
        "title": "Twinkle Twinkle Little Star",
        "duration": "01:40",
        "bpm": 100,
        "genre": "Lullaby",
        "artist": "Traditional",
        "time_sig": "4/4 TIME",
        "cover_key": "twinkle",
    },
    "canon": {
        "title": "Canon in D",
        "duration": "03:15",
        "bpm": 80,
        "genre": "Classical",
        "artist": "Johann Pachelbel",
        "time_sig": "4/4 TIME",
        "cover_key": "canon",
    },
}


class PreGameScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height

        # Skala proporsional terhadap desain referensi 1024x576
        self.sx = self.width / 1024.0
        self.sy = self.height / 576.0
        self.s = min(self.sx, self.sy)

        self._init_fonts()

        self.bg_surface = self._load_background()
        self.right_gradient = self._build_right_gradient()
        self._cover_cache = {}

        self.songs = []
        self.selected_index = 0
        self.selected_song_id = None
        self.selected_difficulty = "NORMAL"
        self.difficulties = ["EASY", "NORMAL", "HARD"]

        self.song_card_rects = []
        self.difficulty_rects = {}
        self.back_rect = pygame.Rect(int(26 * self.sx), int(27 * self.sy), int(46 * self.s), int(46 * self.s))
        self.start_rect = pygame.Rect(
            self.width - int(200 * self.sx),
            self.height - int(72 * self.sy),
            int(174 * self.sx),
            int(46 * self.sy),
        )
        self.up_arrow_rect = pygame.Rect(0, 0, 40, 28)
        self.down_arrow_rect = pygame.Rect(0, 0, 40, 28)

        self.anim_time = 0.0
        self.refresh_songs()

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

        # Font khusus untuk teks cover art prosedural
        self.font_cover_serif = pygame.font.SysFont("georgia", 22, bold=False)
        self.font_cover_small = pygame.font.SysFont("arial", 11, bold=True)

    def _load_background(self):
        """Mencari dan memuat gambar background dari folder proyek lalu melakukan cover scaling."""
        candidate_names = [
            "bgPregame_2.jpg",
            "bgPregame_2.png",
            "bg_pregame.jpg",
            "bg_pregame.png",
            "pregame_bg.jpg",
            "880d8c4b8798fffa.png",
        ]
        search_dirs = [
            ROOT_DIR / "assets",
            ROOT_DIR / "assets" / "images",
            ROOT_DIR / "assets" / "backgrounds",
            ROOT_DIR,
        ]

        raw_bg = None
        for folder in search_dirs:
            if not folder.exists():
                continue
            for name in candidate_names:
                img_path = folder / name
                if img_path.exists():
                    try:
                        raw_bg = pygame.image.load(str(img_path)).convert()
                        break
                    except pygame.error:
                        pass
            if raw_bg is not None:
                break

        if raw_bg is not None:
            iw, ih = raw_bg.get_size()
            scale = max(self.width / iw, self.height / ih)
            new_w, new_h = int(iw * scale), int(ih * scale)
            scaled = pygame.transform.smoothscale(raw_bg, (new_w, new_h))
            canvas = pygame.Surface((self.width, self.height)).convert()
            canvas.blit(scaled, ((self.width - new_w) // 2, (self.height - new_h) // 2))
            return canvas

        # Fallback gradient malam biru-ungu jika file gambar belum ditaruh di folder assets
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

    def _build_right_gradient(self):
        """Membuat overlay gradient gelap halus dari kanan ke kiri agar teks kanan terbaca jelas."""
        grad = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for x in range(self.width):
            ratio = x / max(1, self.width - 1)
            # Lebih gelap di sisi kanan untuk kontras panel NOW PLAYING & START
            alpha = int(18 + 115 * (ratio ** 2.2))
            pygame.draw.line(grad, (4, 14, 34, alpha), (x, 0), (x, self.height))
        return grad

    def refresh_songs(self):
        """Memuat daftar lagu dari musicConfig dan menggabungkannya dengan metadata tampilan."""
        raw_playlist = []
        try:
            raw_playlist = musicConfig.get_playlist()
        except Exception:
            raw_playlist = []

        # Jika folder assets/sounds belum lengkap, tetap tampilkan daftar bawaan agar UI tidak kosong
        if not raw_playlist:
            raw_playlist = [
                {"id": "happy_birthday", "title": "Happy Birthday"},
                {"id": "river_flows", "title": "River Flows in You"},
                {"id": "twinkle", "title": "Twinkle Twinkle Little Star"},
                {"id": "canon", "title": "Canon in D"},
            ]

        self.songs = []
        for idx, item in enumerate(raw_playlist):
            sid = item["id"]
            meta = TRACK_METADATA.get(sid, {})
            self.songs.append(
                {
                    "id": sid,
                    "num": f"{idx + 1:02d}",
                    "title": item.get("title") or meta.get("title", sid.replace("_", " ").title()),
                    "duration": meta.get("duration", "02:00"),
                    "bpm": meta.get("bpm", 100),
                    "genre": meta.get("genre", "Classical"),
                    "artist": meta.get("artist", "Piano Arrangement"),
                    "time_sig": meta.get("time_sig", "4/4 TIME"),
                    "cover_key": meta.get("cover_key", sid),
                }
            )

        # Default pilih "River Flows in You" (indeks 1) jika tersedia, seperti pada referensi UI
        default_idx = 0
        for idx, song in enumerate(self.songs):
            if song["id"] == "river_flows":
                default_idx = idx
                break

        self.selected_index = min(default_idx, max(0, len(self.songs) - 1))
        self.selected_song_id = self.songs[self.selected_index]["id"] if self.songs else None

    def get_selection(self):
        """Mengembalikan tuple (selected_song_id, selected_difficulty) untuk GameplayScreen."""
        return (self.selected_song_id, self.selected_difficulty)

    def _select_index(self, new_index):
        if not self.songs:
            return
        self.selected_index = new_index % len(self.songs)
        self.selected_song_id = self.songs[self.selected_index]["id"]

    def update(self, dt=0.016):
        """Memperbarui timer animasi halus pada waveform."""
        self.anim_time += dt

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return ("MAIN_MENU", None)
            elif event.key in (pygame.K_UP, pygame.K_w):
                self._select_index(self.selected_index - 1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self._select_index(self.selected_index + 1)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                idx = (self.difficulties.index(self.selected_difficulty) - 1) % len(self.difficulties)
                self.selected_difficulty = self.difficulties[idx]
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                idx = (self.difficulties.index(self.selected_difficulty) + 1) % len(self.difficulties)
                self.selected_difficulty = self.difficulties[idx]
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.selected_song_id:
                return ("START_GAME", self.selected_song_id)

        elif event.type == pygame.MOUSEWHEEL:
            if event.y > 0:
                self._select_index(self.selected_index - 1)
            elif event.y < 0:
                self._select_index(self.selected_index + 1)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            # Tombol Back (pojok kiri atas)
            if self.back_rect.collidepoint(pos):
                return ("MAIN_MENU", None)

            # Panah navigasi atas / bawah daftar lagu
            if self.up_arrow_rect.collidepoint(pos):
                self._select_index(self.selected_index - 1)
                return (None, None)
            if self.down_arrow_rect.collidepoint(pos):
                self._select_index(self.selected_index + 1)
                return (None, None)

            # Klik kartu lagu
            for song_idx, rect in self.song_card_rects:
                if rect.collidepoint(pos):
                    self._select_index(song_idx)
                    return (None, None)

            # Klik tombol difficulty (EASY / NORMAL / HARD)
            for diff_name, rect in self.difficulty_rects.items():
                if rect.collidepoint(pos):
                    self.selected_difficulty = diff_name
                    return (None, None)

            # Tombol START (pojok kanan bawah)
            if self.start_rect.collidepoint(pos) and self.selected_song_id is not None:
                return ("START_GAME", self.selected_song_id)

        return (None, None)

    def _get_cover_surface(self, song, size):
        """Memuat cover lagu dari file gambar atau membuat cover artistik prosedural."""
        cache_key = (song["id"], size)
        if cache_key in self._cover_cache:
            return self._cover_cache[cache_key]

        # Cek apakah ada file cover khusus di folder assets/covers
        cover_dirs = [ROOT_DIR / "assets" / "covers", ROOT_DIR / "assets" / "images", ROOT_DIR / "assets"]
        for folder in cover_dirs:
            for ext in (".png", ".jpg", ".jpeg"):
                candidate = folder / f"cover_{song['id']}{ext}"
                if candidate.exists():
                    try:
                        img = pygame.image.load(str(candidate)).convert_alpha()
                        scaled = pygame.transform.smoothscale(img, (size, size))
                        self._cover_cache[cache_key] = scaled
                        return scaled
                    except pygame.error:
                        pass

        # Gambar cover prosedural bernuansa unik sesuai referensi gambar
        base_size = 136
        surf = pygame.Surface((base_size, base_size), pygame.SRCALPHA)
        key = song.get("cover_key", "")

        if key == "birthday":
            surf.fill((236, 240, 246))
            # Kue ulang tahun minimalis + lilin
            cake_col = (55, 65, 82)
            accent_col = (214, 92, 118)
            pygame.draw.rect(surf, cake_col, (34, 78, 68, 28), width=2, border_radius=4)
            pygame.draw.rect(surf, cake_col, (44, 58, 48, 22), width=2, border_radius=4)
            # Hiasan gelombang krim
            for cx in range(40, 96, 12):
                pygame.draw.arc(surf, accent_col, (cx, 78, 12, 10), math.pi, 2 * math.pi, 2)
            # 3 Lilin & api
            for lx in (54, 68, 82):
                pygame.draw.line(surf, cake_col, (lx, 44), (lx, 58), 2)
                pygame.draw.ellipse(surf, (245, 165, 55), (lx - 3, 35, 6, 9))
            lbl = self.font_cover_small.render("HAPPY BIRTHDAY", True, cake_col)
            surf.blit(lbl, (base_size // 2 - lbl.get_width() // 2, 16))

        elif key == "river":
            surf.fill((22, 26, 30))
            # Tuts piano di sisi kanan
            piano_x = 94
            pygame.draw.rect(surf, (238, 236, 226), (piano_x, 0, base_size - piano_x, base_size))
            key_h = base_size // 7
            for i in range(7):
                ky = i * key_h
                pygame.draw.line(surf, (70, 70, 75), (piano_x, ky), (base_size, ky), 1)
                if i in (0, 1, 3, 4, 5):
                    pygame.draw.rect(surf, (24, 26, 30), (piano_x, ky + key_h - 6, 24, 10))
            # Teks klasik bertingkat di sisi kiri
            words = ["River", "flows", "in", "you"]
            for idx, word in enumerate(words):
                txt = self.font_cover_serif.render(word, True, (226, 224, 212))
                surf.blit(txt, (47 - txt.get_width() // 2, 14 + idx * 27))

        elif key == "twinkle":
            surf.fill((16, 28, 56))
            # Bintang kecil & jejak cahaya emas
            for sx, sy, sr in [(22, 24, 2), (112, 28, 2), (28, 104, 2), (108, 108, 2), (68, 18, 2)]:
                pygame.draw.circle(surf, (220, 235, 255), (sx, sy), sr)
            pygame.draw.arc(surf, (245, 198, 75), (14, 34, 108, 76), 0.3, 2.7, 3)
            # Bintang karakter kuning di tengah
            self._draw_star_polygon(surf, (255, 206, 68), (70, 68), 32, 15)
            pygame.draw.circle(surf, (40, 32, 24), (63, 65), 3)
            pygame.draw.circle(surf, (40, 32, 24), (77, 65), 3)
            pygame.draw.arc(surf, (40, 32, 24), (64, 68, 12, 8), math.pi, 2 * math.pi, 2)

        else:
            # Cover default elegan dengan ikon not balok
            surf.fill((34, 54, 84))
            pygame.draw.rect(surf, (58, 92, 134), (10, 10, base_size - 20, base_size - 20), width=1, border_radius=8)
            note_col = (182, 208, 234)
            pygame.draw.ellipse(surf, note_col, (44, 84, 20, 15))
            pygame.draw.ellipse(surf, note_col, (74, 78, 20, 15))
            pygame.draw.line(surf, note_col, (62, 42), (62, 90), 4)
            pygame.draw.line(surf, note_col, (92, 36), (92, 84), 4)
            pygame.draw.polygon(surf, note_col, [(60, 40), (94, 34), (94, 44), (60, 50)])

        final_surf = pygame.transform.smoothscale(surf, (size, size))
        self._cover_cache[cache_key] = final_surf
        return final_surf

    def _draw_star_polygon(self, surface, color, center, outer_r, inner_r):
        cx, cy = center
        points = []
        for i in range(10):
            angle = -math.pi / 2 + i * (math.pi / 5)
            r = outer_r if i % 2 == 0 else inner_r
            points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
        pygame.draw.polygon(surface, color, points)

    def _draw_glow_rect(self, surface, rect, fill_rgba, border_rgba, radius=10, border_w=2, glow=False):
        """Merender kotak transparan berbingkai dengan efek cahaya neon (glow) opsional."""
        if glow:
            pad = max(10, int(14 * self.s))
            glow_surf = pygame.Surface((rect.width + pad * 2, rect.height + pad * 2), pygame.SRCALPHA)
            for layer in range(3, 0, -1):
                inflate = layer * int(4 * self.s)
                alpha = int(28 / layer)
                g_rect = pygame.Rect(
                    pad - inflate // 2,
                    pad - inflate // 2,
                    rect.width + inflate,
                    rect.height + inflate,
                )
                pygame.draw.rect(
                    glow_surf,
                    (CYAN_NEON[0], CYAN_NEON[1], CYAN_NEON[2], alpha),
                    g_rect,
                    width=max(2, int(3 * self.s)),
                    border_radius=radius + layer * 2,
                )
            surface.blit(glow_surf, (rect.x - pad, rect.y - pad))

        box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box, fill_rgba, (0, 0, rect.width, rect.height), border_radius=radius)
        if border_w > 0:
            pygame.draw.rect(
                box,
                border_rgba,
                (0, 0, rect.width, rect.height),
                width=border_w,
                border_radius=radius,
            )
        surface.blit(box, rect.topleft)

    def _draw_waveform(self, surface, x, y, width, max_height, bars, color_rgba, animated=True):
        """Menggambar visualisasi waveform vertikal."""
        count = len(bars)
        if count == 0:
            return
        gap = max(1.5, width / (count * 2.1))
        bar_w = max(2, int((width - gap * (count - 1)) / count))
        for i, h in enumerate(bars):
            pulse = 1.0
            if animated:
                pulse = 0.86 + 0.16 * math.sin(self.anim_time * 4.2 + i * 0.45)
            bh = max(3, int((h / 31.0) * max_height * pulse))
            bx = int(x + i * (bar_w + gap))
            by = int(y + max_height - bh)
            bar_surf = pygame.Surface((bar_w, bh), pygame.SRCALPHA)
            pygame.draw.rect(bar_surf, color_rgba, (0, 0, bar_w, bh), border_radius=1)
            surface.blit(bar_surf, (bx, by))

    def _draw_header(self, surface, mouse_pos):
        """Merender tombol kembali melingkar, judul SELECT MUSIC, dan pill YonDTileS."""
        is_hover = self.back_rect.collidepoint(mouse_pos)
        center = self.back_rect.center
        radius = self.back_rect.width // 2

        btn_surf = pygame.Surface((self.back_rect.width + 12, self.back_rect.height + 12), pygame.SRCALPHA)
        c_local = (btn_surf.get_width() // 2, btn_surf.get_height() // 2)
        bg_alpha = 115 if is_hover else 65
        ring_col = (165, 242, 255, 235) if is_hover else (140, 210, 245, 165)

        pygame.draw.circle(btn_surf, (18, 56, 102, bg_alpha), c_local, radius)
        pygame.draw.circle(btn_surf, ring_col, c_local, radius, width=max(1, int(1.6 * self.s)))
        surface.blit(btn_surf, (self.back_rect.x - 6, self.back_rect.y - 6))

        # Ikon panah '<' vektor halus
        chev_w = int(6 * self.s)
        chev_h = int(9 * self.s)
        cx, cy = center
        pygame.draw.lines(
            surface,
            TEXT_WHITE,
            False,
            [(cx + chev_w // 2, cy - chev_h), (cx - chev_w // 2, cy), (cx + chev_w // 2, cy + chev_h)],
            max(2, int(2.2 * self.s)),
        )

        # Judul SELECT MUSIC + Pill YonDTileS
        text_x = self.back_rect.right + int(14 * self.sx)
        title_surf = self.font_title.render("SELECT MUSIC", True, TEXT_WHITE)
        surface.blit(title_surf, (text_x, self.back_rect.y + int(1 * self.sy)))

        pill_w = int(72 * self.sx)
        pill_h = int(18 * self.sy)
        pill_rect = pygame.Rect(text_x, self.back_rect.y + title_surf.get_height() + int(3 * self.sy), pill_w, pill_h)
        self._draw_glow_rect(surface, pill_rect, PILL_BG, (0, 0, 0, 0), radius=max(3, int(4 * self.s)), border_w=0)

        brand_surf = self.font_pill.render("YonDTileS", True, TEXT_CYAN_LIGHT)
        surface.blit(
            brand_surf,
            (pill_rect.centerx - brand_surf.get_width() // 2, pill_rect.centery - brand_surf.get_height() // 2),
        )

    def _draw_song_list(self, surface, mouse_pos):
        """Merender daftar lagu di sisi kiri lengkap dengan panah navigasi dan kartu terpilih."""
        self.song_card_rects = []
        if not self.songs:
            return

        list_x = int(44 * self.sx)
        list_w = int(442 * self.sx)
        top_y = int(96 * self.sy)

        # Panah atas ▲
        up_cx = list_x + list_w // 2
        up_cy = top_y + int(10 * self.sy)
        self.up_arrow_rect = pygame.Rect(up_cx - 22, up_cy - 12, 44, 24)
        tri_w = int(10 * self.s)
        tri_h = int(10 * self.s)
        up_col = CYAN_BRIGHT if self.up_arrow_rect.collidepoint(mouse_pos) else (204, 235, 255, 195)
        pygame.draw.polygon(
            surface,
            up_col[:3],
            [(up_cx, up_cy - tri_h // 2), (up_cx - tri_w, up_cy + tri_h // 2), (up_cx + tri_w, up_cy + tri_h // 2)],
        )

        # Tentukan hingga 4 lagu yang tampil di jendela daftar
        total = len(self.songs)
        if total <= 4:
            visible_indices = list(range(total))
        else:
            start = max(0, min(self.selected_index - 1, total - 4))
            visible_indices = list(range(start, start + 4))

        cur_y = up_cy + int(22 * self.sy)
        gap_y = int(13 * self.sy)

        for pos_idx, song_idx in enumerate(visible_indices):
            song = self.songs[song_idx]
            is_selected = song_idx == self.selected_index
            is_last_dim = (pos_idx == len(visible_indices) - 1) and (len(visible_indices) >= 4) and not is_selected

            if is_selected:
                cw = list_w
                ch = int(134 * self.sy)
                cx = list_x
                pad = int(10 * self.s)
                cover_size = ch - pad * 2
                radius = max(8, int(13 * self.s))
            elif is_last_dim:
                cw = int(360 * self.sx)
                ch = int(56 * self.sy)
                cx = list_x + int(45 * self.sx)
                pad = int(3 * self.s)
                cover_size = ch - pad * 2
                radius = max(6, int(8 * self.s))
            else:
                cw = int(388 * self.sx)
                ch = int(74 * self.sy)
                cx = list_x + int(26 * self.sx)
                pad = int(7 * self.s)
                cover_size = ch - pad * 2
                radius = max(6, int(8 * self.s))

            card_rect = pygame.Rect(cx, cur_y, cw, ch)
            self.song_card_rects.append((song_idx, card_rect))
            is_hover = card_rect.collidepoint(mouse_pos)

            if is_selected:
                self._draw_glow_rect(
                    surface,
                    card_rect,
                    CARD_SELECTED_BG,
                    CARD_SELECTED_BORDER,
                    radius=radius,
                    border_w=max(2, int(2 * self.s)),
                    glow=True,
                )
            elif is_last_dim:
                b_col = CARD_HOVER_BORDER if is_hover else CARD_BORDER
                self._draw_glow_rect(surface, card_rect, CARD_DIM_BG, b_col, radius=radius, border_w=1)
            else:
                fill = CARD_HOVER_BG if is_hover else CARD_BG
                b_col = CARD_HOVER_BORDER if is_hover else CARD_BORDER
                self._draw_glow_rect(surface, card_rect, fill, b_col, radius=radius, border_w=1)

            # Cover Art
            cover_surf = self._get_cover_surface(song, cover_size)
            cover_rect = pygame.Rect(card_rect.x + pad, card_rect.y + pad, cover_size, cover_size)
            surface.blit(cover_surf, cover_rect.topleft)
            border_c = CYAN_BRIGHT if is_selected else (178, 214, 242)
            pygame.draw.rect(surface, border_c, cover_rect, width=1, border_radius=max(3, int(5 * self.s)))

            # Teks Judul & Metadata
            copy_x = cover_rect.right + int((18 if is_selected else 12) * self.sx)
            title_str = f"{song['num']} | {song['title']}"
            meta_str = f"{song['duration']}   |   {song['bpm']} BPM   |   {song['genre']}"

            if is_selected:
                t_surf = self.font_track_sel_title.render(title_str, True, TEXT_WHITE)
                m_surf = self.font_track_sel_meta.render(meta_str, True, TEXT_MUTED)
                surface.blit(t_surf, (copy_x, card_rect.y + int(18 * self.sy)))
                surface.blit(m_surf, (copy_x, card_rect.y + int(48 * self.sy)))

                # Waveform kompak di dalam kartu terpilih
                wave_w = int(95 * self.sx)
                wave_h = int(28 * self.sy)
                self._draw_waveform(
                    surface,
                    copy_x,
                    card_rect.bottom - wave_h - int(16 * self.sy),
                    wave_w,
                    wave_h,
                    SHORT_WAVE,
                    (87, 232, 250, 215),
                    animated=True,
                )

                # Badge SELECTED di kanan bawah kartu
                badge_w = int(66 * self.sx)
                badge_h = int(20 * self.sy)
                badge_rect = pygame.Rect(
                    card_rect.right - badge_w - int(16 * self.sx),
                    card_rect.bottom - badge_h - int(18 * self.sy),
                    badge_w,
                    badge_h,
                )
                self._draw_glow_rect(surface, badge_rect, BADGE_BG, BADGE_BORDER, radius=4, border_w=1)
                b_txt = self.font_badge.render("SELECTED", True, TEXT_CYAN_LIGHT)
                surface.blit(
                    b_txt,
                    (badge_rect.centerx - b_txt.get_width() // 2, badge_rect.centery - b_txt.get_height() // 2),
                )
            else:
                t_col = (210, 224, 238) if is_last_dim else TEXT_WHITE
                m_col = (145, 170, 195) if is_last_dim else TEXT_MUTED
                t_surf = self.font_track_title.render(title_str, True, t_col)
                m_surf = self.font_track_meta.render(meta_str, True, m_col)
                total_h = t_surf.get_height() + int(5 * self.sy) + m_surf.get_height()
                start_ty = card_rect.centery - total_h // 2
                surface.blit(t_surf, (copy_x, start_ty))
                surface.blit(m_surf, (copy_x, start_ty + t_surf.get_height() + int(5 * self.sy)))

            cur_y += ch + gap_y

        # Panah bawah ▼
        down_cx = list_x + list_w // 2
        down_cy = cur_y + int(4 * self.sy)
        self.down_arrow_rect = pygame.Rect(down_cx - 22, down_cy - 12, 44, 24)
        down_col = CYAN_BRIGHT if self.down_arrow_rect.collidepoint(mouse_pos) else (204, 235, 255, 195)
        pygame.draw.polygon(
            surface,
            down_col[:3],
            [
                (down_cx, down_cy + tri_h // 2),
                (down_cx - tri_w, down_cy - tri_h // 2),
                (down_cx + tri_w, down_cy - tri_h // 2),
            ],
        )

    def _draw_track_info(self, surface, mouse_pos):
        """Merender panel kanan NOW PLAYING / SELECTED TRACK beserta tombol difficulty."""
        if not self.songs:
            return
        selected = self.songs[self.selected_index]

        panel_x = int(558 * self.sx)
        panel_y = int(214 * self.sy)
        panel_w = int(436 * self.sx)
        panel_h = int(170 * self.sy)
        panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

        self._draw_glow_rect(
            surface,
            panel_rect,
            NOW_PLAYING_BG,
            NOW_PLAYING_BORDER,
            radius=max(8, int(11 * self.s)),
            border_w=1,
        )

        # Cover besar di sebelah kiri panel
        pad = int(16 * self.s)
        cover_size = panel_h - pad * 2
        cover_rect = pygame.Rect(panel_rect.x + pad, panel_rect.y + pad, cover_size, cover_size)
        cover_surf = self._get_cover_surface(selected, cover_size)
        surface.blit(cover_surf, cover_rect.topleft)
        pygame.draw.rect(
            surface,
            (184, 237, 255),
            cover_rect,
            width=1,
            border_radius=max(6, int(10 * self.s)),
        )

        # Konten info di sebelah kanan cover
        info_x = cover_rect.right + int(24 * self.sx)
        eyebrow = self.font_eyebrow.render("NOW PLAYING", True, TEXT_CYAN_LIGHT)
        sel_lbl = self.font_sel_label.render("SELECTED TRACK", True, TEXT_WHITE)
        title_surf = self.font_now_title.render(selected["title"], True, TEXT_WHITE)
        artist_surf = self.font_artist.render(f"{selected['artist']} / {selected['genre']}", True, TEXT_MUTED)
        stats_str = f"LENGTH  {selected['duration']}   |   BPM  {selected['bpm']}   |   {selected['time_sig']}"
        stats_surf = self.font_stats.render(stats_str, True, TEXT_MUTED)

        y_cursor = panel_rect.y + int(10 * self.sy)
        surface.blit(eyebrow, (info_x, y_cursor))
        y_cursor += eyebrow.get_height() + int(2 * self.sy)
        surface.blit(sel_lbl, (info_x, y_cursor))
        y_cursor += sel_lbl.get_height() + int(6 * self.sy)
        surface.blit(title_surf, (info_x, y_cursor))
        y_cursor += title_surf.get_height() + int(3 * self.sy)
        surface.blit(artist_surf, (info_x, y_cursor))
        y_cursor += artist_surf.get_height() + int(7 * self.sy)
        surface.blit(stats_surf, (info_x, y_cursor))
        y_cursor += stats_surf.get_height() + int(10 * self.sy)

        # Baris tombol Difficulty: EASY | NORMAL ★★★★★ | HARD
        self.difficulty_rects = {}
        btn_h = int(19 * self.sy)
        cur_bx = info_x

        for diff in self.difficulties:
            is_active = self.selected_difficulty == diff
            lbl_surf = self.font_diff.render(diff, True, TEXT_WHITE if is_active else TEXT_MUTED)
            star_area_w = int(46 * self.sx) if diff == "NORMAL" else 0
            btn_w = lbl_surf.get_width() + int(14 * self.sx) + star_area_w
            b_rect = pygame.Rect(cur_bx, y_cursor, btn_w, btn_h)
            self.difficulty_rects[diff] = b_rect

            fill = DIFF_ACTIVE_BG if is_active else DIFF_BG
            border = DIFF_ACTIVE_BORDER if is_active else DIFF_BORDER
            self._draw_glow_rect(surface, b_rect, fill, border, radius=4, border_w=1)

            text_y = b_rect.centery - lbl_surf.get_height() // 2
            surface.blit(lbl_surf, (b_rect.x + int(7 * self.sx), text_y))

            # Gambar 5 bintang vektor di samping label NORMAL
            if diff == "NORMAL":
                star_start_x = b_rect.x + int(7 * self.sx) + lbl_surf.get_width() + int(7 * self.sx)
                star_col = TEXT_WHITE if is_active else TEXT_MUTED
                for st in range(5):
                    self._draw_star_polygon(
                        surface,
                        star_col,
                        (star_start_x + st * int(8.5 * self.sx), b_rect.centery),
                        max(3, int(3.8 * self.s)),
                        max(1, int(1.6 * self.s)),
                    )

            cur_bx += btn_w + int(6 * self.sx)

        # Waveform panjang 50-bar di bagian bawah panel kanan
        wave_y = y_cursor + btn_h + int(8 * self.sy)
        wave_w = panel_rect.right - info_x - int(16 * self.sx)
        wave_h = max(12, panel_rect.bottom - wave_y - int(8 * self.sy))
        self._draw_waveform(
            surface,
            info_x,
            wave_y,
            wave_w,
            wave_h,
            LONG_WAVE,
            (180, 215, 240, 155),
            animated=True,
        )

    def _draw_start_button(self, surface, mouse_pos):
        """Merender tombol START » neon di pojok kanan bawah."""
        is_hover = self.start_rect.collidepoint(mouse_pos)
        fill = START_HOVER_BG if is_hover else START_BG
        self._draw_glow_rect(
            surface,
            self.start_rect,
            fill,
            START_BORDER,
            radius=max(7, int(9 * self.s)),
            border_w=max(2, int(2 * self.s)),
            glow=True,
        )

        txt_surf = self.font_start.render("START", True, TEXT_WHITE)
        chev_gap = int(12 * self.sx)
        chev_w = int(6 * self.s)
        chev_h = int(7 * self.s)
        total_w = txt_surf.get_width() + chev_gap + chev_w * 2

        start_x = self.start_rect.centerx - total_w // 2
        text_y = self.start_rect.centery - txt_surf.get_height() // 2
        surface.blit(txt_surf, (start_x, text_y))

        # Ikon panah ganda '»' warna cyan
        cx = start_x + txt_surf.get_width() + chev_gap
        cy = self.start_rect.centery
        stroke = max(2, int(2.2 * self.s))
        for offset in (0, int(7 * self.sx)):
            pygame.draw.lines(
                surface,
                CYAN_NEON,
                False,
                [(cx + offset, cy - chev_h), (cx + offset + chev_w, cy), (cx + offset, cy + chev_h)],
                stroke,
            )

    def draw(self, surface):
        """Merender seluruh layar Pre-Game."""
        surface.fill(BG_BASE)
        surface.blit(self.bg_surface, (0, 0))
        surface.blit(self.right_gradient, (0, 0))

        mouse_pos = pygame.mouse.get_pos()
        self._draw_header(surface, mouse_pos)
        self._draw_song_list(surface, mouse_pos)
        self._draw_track_info(surface, mouse_pos)
        self._draw_start_button(surface, mouse_pos)