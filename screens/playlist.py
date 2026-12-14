import math
import os
import sys
from pathlib import Path
import pygame

# Tambahkan root proyek ke sys.path agar 'import core.musicConfig' selalu ditemukan
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    import core.musicConfig as musicConfig  # pyright: ignore[reportMissingImports]
except ImportError:
    import musicConfig  # pyright: ignore[reportMissingImports]


# --- PALET WARNA (Disesuaikan dari CSS & SVG) ---
BG_BASE = (6, 19, 44)                  # #06132c
TEXT_PRIMARY = (240, 250, 255)         # #f0faff
TEXT_SECONDARY = (158, 191, 219)       # #9ebfdb
BADGE_TEXT = (204, 235, 255)           # #ccebff
BADGE_BG = (61, 125, 199, 140)         # rgba(61, 125, 199, 0.55)

BACK_BTN_FILL = (33, 99, 186, 158)     # #2163BA @ 62%
BACK_BTN_STROKE = (204, 235, 255, 179) # #CCEBFF @ 70%

CARD_BG = (6, 31, 59, 184)             # rgba(6, 31, 59, 0.72)
CARD_HOVER_BG = (10, 42, 76, 210)
CARD_BORDER = (97, 184, 219, 87)       # rgba(97, 184, 219, 0.34)

SEL_CARD_BG = (14, 46, 82, 230)        # rgba(14, 46, 82, 0.90)
CYAN_NEON = (99, 240, 255)             # #63f0ff
CYAN_GLOW = (36, 217, 255)

BTN_BG = (6, 56, 89, 220)              # rgba(6, 56, 89, 0.86)
BTN_BORDER = (82, 184, 214, 179)       # rgba(82, 184, 214, 0.7)
SEL_BTN_BG = (6, 56, 89, 255)          # #063859

RAIL_BG = (77, 120, 148)               # #4d7894
COVER_BORDER = (178, 214, 242, 158)    # rgba(178, 214, 242, 0.62)


# Metadata bawaan (digunakan untuk melengkapi file audio dari musicConfig)
DEFAULT_METADATA = {
    "happy birthday": {"duration": 116, "initial_time": 38, "bpm": 90, "genre": "Traditional", "accent": (72, 168, 235)},
    "river flows in you": {"duration": 134, "initial_time": 42, "bpm": 136, "genre": "Classical", "accent": (99, 240, 255)},
    "twinkle twinkle little star": {"duration": 100, "initial_time": 29, "bpm": 100, "genre": "Lullaby", "accent": (125, 196, 255)},
    "canon in d": {"duration": 195, "initial_time": 68, "bpm": 80, "genre": "Classical", "accent": (88, 150, 230)},
}


def format_time(seconds: float) -> str:
    seconds = max(0, int(seconds))
    minutes = seconds // 60
    remainder = seconds % 60
    return f"{minutes:02d}:{remainder:02d}"


def parse_duration(value, default: float = 120.0) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip()
        if ":" in text:
            parts = text.split(":")
            try:
                if len(parts) == 2:
                    return int(parts[0]) * 60 + float(parts[1])
                if len(parts) == 3:
                    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
            except ValueError:
                return default
        try:
            return float(text)
        except ValueError:
            return default
    return default


class PlaylistScreen:
    def __init__(self, screen_width: int, screen_height: int):
        ...


class PlaylistScreen:
    def __init__(self, screen_width: int, screen_height: int):
        self.width = screen_width
        self.height = screen_height

        # Font (Inter dengan fallback ke Segoe UI / Arial)
        font_family = "inter,segoe ui,arial"
        self.font_header = pygame.font.SysFont(font_family, 22, bold=True)
        self.font_badge = pygame.font.SysFont(font_family, 11, bold=True)
        self.font_back = pygame.font.SysFont(font_family, 30)

        self.font_title_sm = pygame.font.SysFont(font_family, 14, bold=True)
        self.font_meta_sm = pygame.font.SysFont(font_family, 10)

        self.font_title_lg = pygame.font.SysFont(font_family, 21, bold=True)
        self.font_meta_lg = pygame.font.SysFont(font_family, 12)
        self.font_time = pygame.font.SysFont(font_family, 10)

        # State Playlist & Audio
        self.tracks = []
        self.active_index = 0
        self.is_playing = False
        self.times = []                 # Posisi waktu per lagu (detik)
        self.play_start_ticks = 0       # Waktu pygame saat lagu mulai diputar
        self.play_offset_sec = 0.0      # Offset waktu saat mulai / seek
        self.is_dragging_slider = False
        self.scroll_offset = 0.0

        # State Animasi Kartu (untuk transisi halus seperti CSS 350ms)
        self.card_anim = []
        self._last_frame_ticks = pygame.time.get_ticks()

        # Hitbox dinamis yang diperbarui tiap frame
        self.back_center = (49, 50)
        self.back_radius = 23
        self.card_rects = []
        self.play_btn_rects = []
        self.slider_rect = pygame.Rect(0, 0, 0, 0)

        # Aset visual (Background, Vignette, Cover)
        self.bg_surface = self._load_background()
        self.vignette_surface = self._build_vignette()
        self.cover_cache = {}

        self.refresh_tracks()

    # ------------------------------------------------------------------
    # PENGELOLAAN ASET & DATA LAGU
    # ------------------------------------------------------------------
    def _find_asset(self, candidates):
        search_dirs = [
            ROOT_DIR / "assets" / "images",
            ROOT_DIR / "assets",
            Path.cwd() / "assets" / "images",
            Path.cwd() / "assets",
            ROOT_DIR,
        ]
        for directory in search_dirs:
            if not directory.exists():
                continue
            for name in candidates:
                path = directory / name
                if path.is_file():
                    return path
        return None

    def _load_background(self):
        bg_path = self._find_asset([
            "bgPlaylist.jpg", "bgPlaylist.png",
            "bgPregame_2.jpg", "bgPregame.jpg",
            "a7c883962c39f158.png", "image_788407.jpg",
        ])
        if not bg_path:
            return None

        try:
            img = pygame.image.load(str(bg_path)).convert()
            # Cover scaling (memenuhi layar tanpa distorsi)
            iw, ih = img.get_size()
            scale = max(self.width / iw, self.height / ih)
            nw, nh = int(iw * scale), int(ih * scale)
            scaled = pygame.transform.smoothscale(img, (nw, nh))
            surf = pygame.Surface((self.width, self.height))
            surf.blit(scaled, ((self.width - nw) // 2, (self.height - nh) // 2))
            return surf
        except Exception:
            return None

    def _build_vignette(self):
        """Membangun horizon-vignette sesuai gradien CSS."""
        surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # Gradien horizontal: kiri terang tipis -> kanan gelap pekat
        for x in range(self.width):
            t = x / max(1, self.width - 1)
            if t < 0.48:
                ratio = t / 0.48
                r = int(4 + (3 - 4) * ratio)
                g = int(14 + (6 - 14) * ratio)
                b = int(41 + (20 - 41) * ratio)
                a = int(20 + (31 - 20) * ratio)
            else:
                ratio = (t - 0.48) / 0.52
                r = int(3 + (1 - 3) * ratio)
                g = int(6 + (2 - 6) * ratio)
                b = int(20 + (6 - 20) * ratio)
                a = int(31 + (209 - 31) * ratio)
            pygame.draw.line(surf, (r, g, b, a), (x, 0), (x, self.height))

        # Gradien vertikal bawah
        vert = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        start_y = int(self.height * 0.4)
        for y in range(start_y, self.height):
            ratio = (y - start_y) / max(1, self.height - start_y)
            a = int(20 + (87 - 20) * ratio)
            pygame.draw.line(vert, (1, 4, 15, a), (0, y), (self.width, y))
        surf.blit(vert, (0, 0))
        return surf

    def _get_cover_surface(self, track, size: int) -> pygame.Surface:
        key = (track["title"], size)
        if key in self.cover_cache:
            return self.cover_cache[key]

        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cover_path = track.get("cover_path")
        loaded = False

        if cover_path and os.path.isfile(cover_path):
            try:
                img = pygame.image.load(cover_path).convert_alpha()
                iw, ih = img.get_size()
                scale = max(size / iw, size / ih)
                nw, nh = int(iw * scale), int(ih * scale)
                scaled = pygame.transform.smoothscale(img, (nw, nh))
                surf.blit(scaled, ((size - nw) // 2, (size - nh) // 2))
                loaded = True
            except Exception:
                loaded = False

        if not loaded:
            # Cover prosedural bergaya futuristik jika gambar cover belum ada
            accent = track.get("accent", (80, 190, 240))
            for y in range(size):
                t = y / max(1, size - 1)
                r = int(10 + (accent[0] * 0.45) * t)
                g = int(28 + (accent[1] * 0.45) * t)
                b = int(58 + (accent[2] * 0.55) * t)
                pygame.draw.line(surf, (r, g, b, 255), (0, y), (size, y))

            # Garis aksen & simbol nada sederhana
            pygame.draw.circle(surf, (*accent, 75), (int(size * 0.72), int(size * 0.3)), int(size * 0.28))
            pygame.draw.circle(surf, (240, 250, 255, 200), (int(size * 0.42), int(size * 0.65)), max(3, size // 10))
            stem_x = int(size * 0.42) + max(2, size // 11)
            pygame.draw.line(
                surf,
                (240, 250, 255, 210),
                (stem_x, int(size * 0.65)),
                (stem_x, int(size * 0.28)),
                max(2, size // 24),
            )

        # Masking sudut membulat (border-radius)
        radius = 8 if size >= 60 else 5
        mask = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, size, size), border_radius=radius)
        rounded = pygame.Surface((size, size), pygame.SRCALPHA)
        rounded.blit(surf, (0, 0))
        rounded.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        self.cover_cache[key] = rounded
        return rounded


    def refresh_tracks(self):
        raw_tracks = []
        if hasattr(musicConfig, "get_all_sounds"):
            raw_tracks = musicConfig.get_all_sounds() or []
        elif hasattr(musicConfig, "get_playlist"):
            raw_tracks = musicConfig.get_playlist() or []

        # Ambil metadata tambahan dari get_playlist jika tersedia
        playlist_meta = {}
        if hasattr(musicConfig, "get_playlist"):
            for item in (musicConfig.get_playlist() or []):
                title_key = str(item.get("title", "")).strip().lower()
                if title_key:
                    playlist_meta[title_key] = item

        self.tracks = []
        if raw_tracks:
            for item in raw_tracks:
                title = item.get("title", "Untitled")
                key = title.strip().lower()
                meta = {**DEFAULT_METADATA.get(key, {}), **playlist_meta.get(key, {}), **item}
                raw_bpm = str(meta.get("bpm", 120)).split()[0]
                bpm_val = int(float(raw_bpm)) if raw_bpm.replace(".", "", 1).isdigit() else 120
                self.tracks.append({
                    "title": title,
                    "path": item.get("path") or meta.get("audio_path"),
                    "duration": parse_duration(meta.get("duration"), 120.0),
                    "initial_time": parse_duration(meta.get("initial_time"), 0.0),
                    "bpm": bpm_val,
                    "genre": str(meta.get("genre", "Piano")),
                    "cover_path": meta.get("cover") or meta.get("cover_path"),
                    "accent": meta.get("accent", (85, 195, 245)),
                })
        else:
            # Fallback agar tampilan tetap berjalan meski folder audio kosong
            for title_key, meta in DEFAULT_METADATA.items():
                self.tracks.append({
                    "title": title_key.title(),
                    "path": None,
                    "duration": float(meta["duration"]),
                    "initial_time": float(meta["initial_time"]),
                    "bpm": meta["bpm"],
                    "genre": meta["genre"],
                    "cover_path": None,
                    "accent": meta["accent"],
                })

        self.active_index = min(1, len(self.tracks) - 1) if self.tracks else 0
        self.times = [t["initial_time"] for t in self.tracks]
        self.is_playing = False
        self.scroll_offset = 0.0

        # Inisialisasi posisi awal animasi kartu
        stage_x, stage_w, stage_y = self._get_stage_metrics()
        self.card_anim = []
        for idx in range(len(self.tracks)):
            tx, ty, tw, th = self._target_card_geometry(idx, stage_x, stage_w, stage_y)
            self.card_anim.append({"x": tx, "y": ty, "w": tw, "h": th})

    # ------------------------------------------------------------------
    # LOGIKA PEMUTARAN AUDIO & SEEKING
    # ------------------------------------------------------------------
    def _start_audio_at(self, idx: int, start_sec: float):
        track = self.tracks[idx]
        start_sec = max(0.0, min(start_sec, track["duration"]))
        self.times[idx] = start_sec
        self.play_offset_sec = start_sec
        self.play_start_ticks = pygame.time.get_ticks()

        path = track.get("path")
        if path and os.path.isfile(path):
            try:
                if hasattr(musicConfig, "play_audio_file"):
                    musicConfig.play_audio_file(path, volume=0.85)
                else:
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.set_volume(0.85)
                    pygame.mixer.music.play()

                if start_sec > 0.5:
                    try:
                        pygame.mixer.music.play(start=start_sec)
                    except Exception:
                        try:
                            pygame.mixer.music.set_pos(start_sec)
                        except Exception:
                            pass
            except Exception:
                pass

        self.is_playing = True

    def select_track(self, idx: int, toggle_play: bool = False):
        if not (0 <= idx < len(self.tracks)):
            return

        if idx == self.active_index:
            if toggle_play:
                if self.is_playing:
                    # Pause
                    self._sync_current_time()
                    try:
                        pygame.mixer.music.pause()
                    except Exception:
                        pass
                    self.is_playing = False
                else:
                    # Play / Resume
                    self._start_audio_at(idx, self.times[idx])
            return

        # Pindah ke lagu lain
        musicConfig.stop_music()
        self.active_index = idx
        self.is_playing = False
        if toggle_play:
            self._start_audio_at(idx, self.times[idx])

    def _seek_to_mouse_x(self, mouse_x: int):
        if not self.tracks or self.slider_rect.width <= 0:
            return
        ratio = (mouse_x - self.slider_rect.x) / self.slider_rect.width
        ratio = max(0.0, min(1.0, ratio))
        new_sec = ratio * self.tracks[self.active_index]["duration"]
        self.times[self.active_index] = new_sec
        if self.is_playing:
            self._start_audio_at(self.active_index, new_sec)

    def _sync_current_time(self):
        if not self.is_playing or self.is_dragging_slider or not self.tracks:
            return
        elapsed = (pygame.time.get_ticks() - self.play_start_ticks) / 1000.0
        cur = self.play_offset_sec + elapsed
        duration = self.tracks[self.active_index]["duration"]
        if cur >= duration:
            self.times[self.active_index] = 0.0
            self.is_playing = False
            musicConfig.stop_music()
        else:
            self.times[self.active_index] = cur

    # ------------------------------------------------------------------
    # LAYOUT & ANIMASI
    # ------------------------------------------------------------------
    def _get_stage_metrics(self):
        stage_w = min(self.width - 64, 704)
        stage_x = (self.width - stage_w) // 2
        stage_y = 84
        return stage_x, stage_w, stage_y

    def _target_card_geometry(self, idx: int, stage_x: float, stage_w: float, stage_y: float):
        # Posisi vertikal dinamis sesuai logika React (138px anchor, 46px atas, 152px + 52px bawah)
        anchor_y = stage_y + max(96, int((self.height - 320) * 0.45)) + self.scroll_offset
        if idx < self.active_index:
            top = anchor_y - (self.active_index - idx) * 50
        elif idx == self.active_index:
            top = anchor_y
        else:
            top = anchor_y + 152 + (idx - self.active_index - 1) * 52

        if idx == self.active_index:
            w = float(stage_w)
            x = float(stage_x)
            h = 140.0
        else:
            w = stage_w * 0.7386
            x = stage_x + stage_w * 0.1307
            h = 42.0
        return x, top, w, h

    def update(self, dt: float | None = None):
        now = pygame.time.get_ticks()
        if dt is None:
            dt = min(0.05, (now - self._last_frame_ticks) / 1000.0)
        self._last_frame_ticks = now

        self._sync_current_time()

        # Interpolasi halus (setara transisi ~350ms)
        stage_x, stage_w, stage_y = self._get_stage_metrics()
        lerp_t = 1.0 - math.exp(-12.0 * dt)
        for idx in range(len(self.tracks)):
            tx, ty, tw, th = self._target_card_geometry(idx, stage_x, stage_w, stage_y)
            state = self.card_anim[idx]
            state["x"] += (tx - state["x"]) * lerp_t
            state["y"] += (ty - state["y"]) * lerp_t
            state["w"] += (tw - state["w"]) * lerp_t
            state["h"] += (th - state["h"]) * lerp_t

    # ------------------------------------------------------------------
    # PENANGANAN INPUT
    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                musicConfig.stop_music()
                self.is_playing = False
                return "MAIN_MENU"
            elif event.key == pygame.K_UP and self.tracks:
                self.select_track(max(0, self.active_index - 1), toggle_play=False)
            elif event.key == pygame.K_DOWN and self.tracks:
                self.select_track(min(len(self.tracks) - 1, self.active_index + 1), toggle_play=False)
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN) and self.tracks:
                self.select_track(self.active_index, toggle_play=True)
            elif event.key == pygame.K_LEFT and self.tracks:
                new_t = max(0.0, self.times[self.active_index] - 5.0)
                self.times[self.active_index] = new_t
                if self.is_playing:
                    self._start_audio_at(self.active_index, new_t)
            elif event.key == pygame.K_RIGHT and self.tracks:
                dur = self.tracks[self.active_index]["duration"]
                new_t = min(dur, self.times[self.active_index] + 5.0)
                self.times[self.active_index] = new_t
                if self.is_playing:
                    self._start_audio_at(self.active_index, new_t)

        elif event.type == pygame.MOUSEWHEEL and self.tracks:
            if event.y > 0:
                self.select_track(max(0, self.active_index - 1), toggle_play=False)
            elif event.y < 0:
                self.select_track(min(len(self.tracks) - 1, self.active_index + 1), toggle_play=False)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # 1. Cek Tombol Back (lingkaran)
            if math.hypot(mx - self.back_center[0], my - self.back_center[1]) <= self.back_radius:
                musicConfig.stop_music()
                self.is_playing = False
                return "MAIN_MENU"

            # 2. Cek Slider Waktu (hanya pada kartu aktif)
            slider_hit = self.slider_rect.inflate(14, 18)
            if self.tracks and slider_hit.collidepoint(mx, my):
                self.is_dragging_slider = True
                self._seek_to_mouse_x(mx)
                return None

            # 3. Cek Tombol Play/Pause di tiap kartu
            for idx, btn_rect in self.play_btn_rects:
                if btn_rect.collidepoint(mx, my):
                    self.select_track(idx, toggle_play=True)
                    return None

            # 4. Cek Klik Kartu untuk memilih lagu
            for idx, card_rect in self.card_rects:
                if card_rect.collidepoint(mx, my):
                    self.select_track(idx, toggle_play=False)
                    return None

        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging_slider:
                self._seek_to_mouse_x(event.pos[0])

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_dragging_slider = False

        return None

    # ------------------------------------------------------------------
    # RENDERING UI
    # ------------------------------------------------------------------
    def _draw_glow_rect(self, surface, rect: pygame.Rect, radius: int):
        """Efek neon cyan glow seperti box-shadow CSS."""
        pad = 20
        glow_surf = pygame.Surface((rect.w + pad * 2, rect.h + pad * 2), pygame.SRCALPHA)
        layers = [
            (14, (36, 217, 255, 22)),
            (10, (36, 217, 255, 38)),
            (6, (74, 242, 255, 60)),
            (3, (99, 240, 255, 95)),
        ]
        for expand, color in layers:
            r = pygame.Rect(
                pad - expand // 2,
                pad - expand // 2,
                rect.w + expand,
                rect.h + expand,
            )
            pygame.draw.rect(glow_surf, color, r, border_radius=radius + expand // 2)
        surface.blit(glow_surf, (rect.x - pad, rect.y - pad))

    def _draw_header(self, surface, mouse_pos):
        cx, cy = self.back_center
        r = self.back_radius
        hovered = math.hypot(mouse_pos[0] - cx, mouse_pos[1] - cy) <= r

        # Tombol Back melingkar (sesuai SVG)
        btn_surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        fill_col = (46, 122, 215, 200) if hovered else BACK_BTN_FILL
        pygame.draw.circle(btn_surf, fill_col, (r + 2, r + 2), r)
        pygame.draw.circle(btn_surf, BACK_BTN_STROKE, (r + 2, r + 2), r, width=1)
        surface.blit(btn_surf, (cx - r - 2, cy - r - 2))

        chevron = self.font_back.render("‹", True, (245, 250, 255))
        surface.blit(chevron, (cx - chevron.get_width() // 2 - 1, cy - chevron.get_height() // 2 - 2))

        # Judul PLAYLIST + Badge YonDTiles
        text_x = cx + r + 14
        title_surf = self.font_header.render("PLAYLIST", True, TEXT_PRIMARY)
        surface.blit(title_surf, (text_x, cy - 21))

        badge_txt = self.font_badge.render("YonDTiles", True, BADGE_TEXT)
        badge_rect = pygame.Rect(text_x, cy + 5, badge_txt.get_width() + 14, 18)
        badge_bg = pygame.Surface((badge_rect.w, badge_rect.h), pygame.SRCALPHA)
        pygame.draw.rect(badge_bg, BADGE_BG, badge_bg.get_rect(), border_radius=5)
        surface.blit(badge_bg, badge_rect.topleft)
        surface.blit(badge_txt, (badge_rect.x + 7, badge_rect.y + (badge_rect.h - badge_txt.get_height()) // 2))

    def _draw_play_pause_icon(self, surface, rect: pygame.Rect, playing: bool, is_selected: bool):
        cx, cy = rect.center
        if playing:
            # Pause mark (2 garis vertikal putih)
            bar_w = 3
            bar_h = 14 if is_selected else 11
            gap = 4
            pygame.draw.rect(surface, TEXT_PRIMARY, (cx - gap // 2 - bar_w, cy - bar_h // 2, bar_w, bar_h), border_radius=1)
            pygame.draw.rect(surface, TEXT_PRIMARY, (cx + gap // 2, cy - bar_h // 2, bar_w, bar_h), border_radius=1)
        else:
            # Play triangle
            size = 8 if is_selected else 6
            pts = [
                (cx - size + 2, cy - size),
                (cx - size + 2, cy + size),
                (cx + size + 1, cy),
            ]
            pygame.draw.polygon(surface, TEXT_PRIMARY, pts)

    def _draw_time_control(self, surface, card_rect: pygame.Rect, track: dict, current_time: float):
        rail_x = card_rect.x + 132
        rail_y = card_rect.y + 104
        rail_w = max(140, card_rect.w - 156)
        rail_h = 4
        self.slider_rect = pygame.Rect(rail_x, rail_y, rail_w, rail_h)

        duration = max(1.0, track["duration"])
        progress = max(0.0, min(1.0, current_time / duration))

        # Track rail background
        pygame.draw.rect(surface, RAIL_BG, self.slider_rect, border_radius=2)

        # Progress fill
        fill_w = int(rail_w * progress)
        if fill_w > 0:
            pygame.draw.rect(surface, CYAN_NEON, (rail_x, rail_y, fill_w, rail_h), border_radius=2)

        # Thumb bulat sesuai SVG (diameter 14px, fill #63F0FF, stroke #F0FAFF)
        thumb_x = rail_x + fill_w
        thumb_y = rail_y + rail_h // 2
        pygame.draw.circle(surface, CYAN_NEON, (thumb_x, thumb_y), 7)
        pygame.draw.circle(surface, TEXT_PRIMARY, (thumb_x, thumb_y), 7, width=1)

        # Label waktu kiri & kanan
        cur_lbl = self.font_time.render(format_time(current_time), True, TEXT_SECONDARY)
        dur_lbl = self.font_time.render(format_time(duration), True, TEXT_SECONDARY)
        surface.blit(cur_lbl, (rail_x + 4, rail_y + 10))
        surface.blit(dur_lbl, (rail_x + rail_w - dur_lbl.get_width() - 4, rail_y + 10))

    def _draw_track_card(self, surface, idx: int, mouse_pos):
        track = self.tracks[idx]
        state = self.card_anim[idx]
        rect = pygame.Rect(int(state["x"]), int(state["y"]), int(state["w"]), int(state["h"]))
        selected = idx == self.active_index
        hovered = rect.collidepoint(mouse_pos)

        self.card_rects.append((idx, rect))

        # 1. Glow & Background Kartu
        radius = 12 if selected else 8
        if selected:
            self._draw_glow_rect(surface, rect, radius)

        card_surf = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        bg = SEL_CARD_BG if selected else (CARD_HOVER_BG if hovered else CARD_BG)
        pygame.draw.rect(card_surf, bg, card_surf.get_rect(), border_radius=radius)
        if selected:
            pygame.draw.rect(card_surf, CYAN_NEON, card_surf.get_rect(), width=2, border_radius=radius)
        else:
            pygame.draw.rect(card_surf, CARD_BORDER, card_surf.get_rect(), width=1, border_radius=radius)
        surface.blit(card_surf, rect.topleft)

        # 2. Cover Gambar
        cover_size = 94 if selected else 32
        cover_x = rect.x + (18 if selected else 11)
        cover_y = rect.y + (23 if selected else (rect.h - cover_size) // 2)
        cover_surf = self._get_cover_surface(track, cover_size)
        surface.blit(cover_surf, (cover_x, cover_y))

        cover_border_rect = pygame.Rect(cover_x, cover_y, cover_size, cover_size)
        if selected:
            pygame.draw.rect(surface, CYAN_NEON, cover_border_rect, width=2, border_radius=8)
        else:
            pygame.draw.rect(surface, COVER_BORDER[:3], cover_border_rect, width=1, border_radius=5)

        # 3. Teks Judul & Metadata (Durasi | BPM | Genre)
        num_str = f"{idx + 1:02d} | {track['title']}"
        meta_str = f"{format_time(track['duration'])}  |  {track['bpm']} BPM  |  {track['genre']}"

        if selected:
            copy_x = rect.x + 132
            copy_y = rect.y + 18
            max_text_w = rect.w - 250
            title_font = self.font_title_lg
            meta_font = self.font_meta_lg
        else:
            copy_x = rect.x + 56
            copy_y = rect.y + 5
            max_text_w = rect.w - 160
            title_font = self.font_title_sm
            meta_font = self.font_meta_sm

        # Potong judul dengan "..." jika terlalu panjang
        display_title = num_str
        while title_font.size(display_title)[0] > max_text_w and len(display_title) > 6:
            display_title = display_title[:-4] + "..."

        title_surf = title_font.render(display_title, True, TEXT_PRIMARY)
        meta_surf = meta_font.render(meta_str, True, TEXT_SECONDARY)
        surface.blit(title_surf, (copy_x, copy_y))
        surface.blit(meta_surf, (copy_x, copy_y + title_surf.get_height() + (4 if selected else 1)))

        # 4. Tombol Play / Pause
        if selected:
            btn_rect = pygame.Rect(rect.right - 14 - 88, rect.y + 23, 88, 30)
            btn_radius = 8
        else:
            btn_rect = pygame.Rect(rect.right - 16 - 74, rect.y + (rect.h - 24) // 2, 74, 24)
            btn_radius = 6

        self.play_btn_rects.append((idx, btn_rect))
        btn_hover = btn_rect.collidepoint(mouse_pos)
        btn_surf = pygame.Surface((btn_rect.w, btn_rect.h), pygame.SRCALPHA)

        btn_fill = (12, 82, 122, 245) if btn_hover else (SEL_BTN_BG if selected else BTN_BG)
        pygame.draw.rect(btn_surf, btn_fill, btn_surf.get_rect(), border_radius=btn_radius)
        pygame.draw.rect(
            btn_surf,
            CYAN_NEON if selected else BTN_BORDER,
            btn_surf.get_rect(),
            width=2 if selected else 1,
            border_radius=btn_radius,
        )
        surface.blit(btn_surf, btn_rect.topleft)
        self._draw_play_pause_icon(surface, btn_rect, selected and self.is_playing, selected)

        # 5. Progress Bar & Slider Waktu (Khusus kartu terpilih)
        if selected and rect.h > 110:
            self._draw_time_control(surface, rect, track, self.times[idx])

    def draw(self, surface: pygame.Surface):
        # Update animasi & timer otomatis di draw() agar tetap mulus walau main.py tidak memanggil update()
        self.update()

        # Background + Vignette
        if self.bg_surface:
            surface.blit(self.bg_surface, (0, 0))
        else:
            surface.fill(BG_BASE)
        surface.blit(self.vignette_surface, (0, 0))

        mouse_pos = pygame.mouse.get_pos()
        self.card_rects = []
        self.play_btn_rects = []

        # Gambar kartu non-aktif terlebih dahulu, lalu kartu aktif paling atas (z-index)
        for idx in range(len(self.tracks)):
            if idx != self.active_index:
                self._draw_track_card(surface, idx, mouse_pos)
        if self.tracks:
            self._draw_track_card(surface, self.active_index, mouse_pos)

        # Header di lapisan paling atas
        self._draw_header(surface, mouse_pos)

    