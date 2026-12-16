from pathlib import Path
import random
import pygame
from screens.layar_dasar import LayarDasar

<<<<<<< Updated upstream
try:
    import core.musicConfig as musicConfig
except ModuleNotFoundError:
    import musicConfig


def format_waktu(detik):
    """Mengubah jumlah detik menjadi format MM:SS (contoh: 70 -> '01:10')."""
    detik = max(0, int(detik))
    menit = detik // 60
    sisa_detik = detik % 60
    return f"{menit:02d}:{sisa_detik:02d}"


class SongPlayerCard:
    """Kelas komponen kartu pemutar lagu sesuai desain UI (OOP Composition)."""

    def __init__(self, index, track_info, rect, icon_surf, fonts):
        self.index = index
        self.track = track_info
        self.rect = rect
        self.icon_surf = icon_surf
        self.fonts = fonts

        # Hitung durasi asli file audio menggunakan pygame.mixer.Sound
        self.duration_sec = self._get_audio_duration(track_info.get("path", ""))

        # Tata letak thumbnail di sisi kiri kartu
        pad = 16
        thumb_size = rect.height - (pad * 2)
        self.thumb_rect = pygame.Rect(rect.x + pad, rect.y + pad, thumb_size, thumb_size)

        # Area konten kanan (judul, progress bar, durasi, dan 5 tombol kontrol)
        self.content_x = self.thumb_rect.right + 22
        self.bar_width = int(rect.width * 0.54)
        self.bar_y = rect.y + 58
        self.bar_rect = pygame.Rect(self.content_x, self.bar_y - 8, self.bar_width, 18)

        # Posisi 5 tombol kontrol di bawah progress bar: Repeat, Prev, Play/Pause, Next, Shuffle
        ctrl_y = rect.y + 92
        btn_size = 28
        positions = [
            ("repeat", self.content_x + 12),
            ("prev", self.content_x + int(self.bar_width * 0.27)),
            ("play_pause", self.content_x + int(self.bar_width * 0.50)),
            ("next", self.content_x + int(self.bar_width * 0.73)),
            ("shuffle", self.content_x + self.bar_width - 10),
        ]
        self.buttons = {
            name: pygame.Rect(cx - btn_size // 2, ctrl_y - btn_size // 2, btn_size, btn_size)
            for name, cx in positions
        }

    def _get_audio_duration(self, audio_path):
        """Membaca durasi asli file audio (.mp3/.wav/.ogg) dalam satuan detik."""
=======
# Pemetaan ID atau judul lagu ke nama file ikon/cover alternatif di folder assets
COVER_NAME_MAP = {
    "happy_birthday": ["happy birthday", "happy_birthday", "icon1"],
    "happy birthday": ["happy birthday", "happy_birthday", "icon1"],
    "river_flows": ["river flows", "river_flows", "river flows in you", "icon2"],
    "river flows in you": ["river flows", "river_flows", "river flows in you", "icon2"],
    "twinkle_star": ["twinkle", "twinkle_star", "twinkle twinkle little star", "icon3"],
    "twinkle": ["twinkle", "twinkle_star", "twinkle twinkle little star", "icon3"],
    "twinkle twinkle little star": ["twinkle", "twinkle_star", "twinkle twinkle little star", "icon3"],
}

# Palet Warna Tema Biru-Cyan Neon untuk layar Playlist
BG_BASE = (6, 19, 44)
TEXT_PRIMARY = (240, 250, 255)
TEXT_SECONDARY = (158, 191, 219)
BADGE_TEXT = (204, 235, 255)
BADGE_BG = (61, 125, 199, 140)
BACK_BTN_FILL = (33, 99, 186, 158)
BACK_BTN_STROKE = (204, 235, 255, 179)
CARD_BG = (6, 31, 59, 184)
CARD_HOVER_BG = (10, 42, 76, 210)
CARD_BORDER = (97, 184, 219, 87)
SEL_CARD_BG = (14, 46, 82, 230)
CYAN_NEON = (99, 240, 255)
BTN_BG = (6, 56, 89, 220)
BTN_BORDER = (82, 184, 214, 179)
SEL_BTN_BG = (6, 56, 89, 255)
RAIL_BG = (77, 120, 148)
COVER_BORDER = (178, 214, 242, 158)

# fallback apabila konfigurasi lagu tidak memiliki data lengkap
DEFAULT_METADATA = {
    "happy birthday": {"duration": 116, "initial_time": 38, "bpm": 90, "genre": "Traditional", "accent": (72, 168, 235)},
    "river flows in you": {"duration": 134, "initial_time": 42, "bpm": 136, "genre": "Classical", "accent": (99, 240, 255)},
    "twinkle twinkle little star": {"duration": 100, "initial_time": 29, "bpm": 100, "genre": "Lullaby", "accent": (125, 196, 255)},
    "canon in d": {"duration": 195, "initial_time": 68, "bpm": 80, "genre": "Classical", "accent": (88, 150, 230)},
}


def format_time(seconds: float) -> str:
    """Mengubah durasi dalam detik menjadi format teks MM:SS."""
    seconds = max(0, int(seconds))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def parse_duration(value, default: float = 120.0) -> float:
    """Mengonversi nilai durasi (angka atau string 'MM:SS' / 'HH:MM:SS') menjadi detik (float)."""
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
>>>>>>> Stashed changes
        try:
            if audio_path and Path(audio_path).exists():
                snd = pygame.mixer.Sound(str(audio_path))
                return snd.get_length()
        except Exception:
            pass
        return 0.0

    def _fit_cover_image(self, img_surf, target_w, target_h):
        """Menyesuaikan gambar thumbnail ke kotak persegi tanpa gepeng."""
        iw, ih = img_surf.get_size()
        scale = max(target_w / max(1, iw), target_h / max(1, ih))
        new_w = max(1, int(round(iw * scale)))
        new_h = max(1, int(round(ih * scale)))
        scaled = pygame.transform.smoothscale(img_surf, (new_w, new_h))
        crop_x = (new_w - target_w) // 2
        crop_y = (new_h - target_h) // 2
        return scaled.subsurface((crop_x, crop_y, target_w, target_h)).copy()

    def check_click(self, pos):
        """Mengecek apakah pengguna mengklik tombol kontrol, progress bar, atau kartu."""
        for name, btn_rect in self.buttons.items():
            if btn_rect.collidepoint(pos):
                return ("BUTTON", name)

        if self.bar_rect.collidepoint(pos):
            ratio = (pos[0] - self.content_x) / max(1, self.bar_width)
            ratio = max(0.0, min(1.0, ratio))
            return ("SEEK", ratio)

        if self.rect.collidepoint(pos):
            return ("CARD", None)

        return (None, None)

    def _draw_icons(self, surface, is_playing, is_paused, repeat_on, shuffle_on, mouse_pos):
        """Menggambar 5 ikon pemutar musik vektor (Repeat, Prev, Play/Pause, Next, Shuffle)."""
        white = (245, 248, 255)
        cyan = (40, 215, 250)
        muted = (195, 205, 220)

        # 1. Ikon Repeat (kiri)
        r_rect = self.buttons["repeat"]
        r_col = cyan if repeat_on else (white if r_rect.collidepoint(mouse_pos) else muted)
        cx, cy = r_rect.center
        pygame.draw.arc(surface, r_col, (cx - 8, cy - 5, 16, 10), 0.3, 2.8, 2)
        pygame.draw.arc(surface, r_col, (cx - 8, cy - 5, 16, 10), 3.4, 5.9, 2)
        pygame.draw.polygon(surface, r_col, [(cx + 8, cy - 2), (cx + 5, cy - 6), (cx + 10, cy - 6)])
        pygame.draw.polygon(surface, r_col, [(cx - 8, cy + 2), (cx - 5, cy + 6), (cx - 10, cy + 6)])
        if repeat_on:
            pygame.draw.circle(surface, cyan, (cx, cy + 10), 2)

        # 2. Ikon Previous (|<)
        p_rect = self.buttons["prev"]
        p_col = cyan if p_rect.collidepoint(mouse_pos) else white
        cx, cy = p_rect.center
        pygame.draw.rect(surface, p_col, (cx - 8, cy - 8, 3, 16))
        pygame.draw.polygon(surface, p_col, [(cx - 4, cy), (cx + 8, cy - 8), (cx + 8, cy + 8)])

        # 3. Ikon Play (▶) atau Pause (||)
        pp_rect = self.buttons["play_pause"]
        pp_col = cyan if pp_rect.collidepoint(mouse_pos) else white
        cx, cy = pp_rect.center
        if is_playing and not is_paused:
            # Gambar dua batang vertikal Pause (||) saat lagu sedang berjalan
            pygame.draw.rect(surface, pp_col, (cx - 7, cy - 9, 5, 18), border_radius=1)
            pygame.draw.rect(surface, pp_col, (cx + 2, cy - 9, 5, 18), border_radius=1)
        else:
            # Gambar segitiga Play (▶) saat lagu berhenti atau dijeda
            pygame.draw.polygon(surface, pp_col, [(cx - 6, cy - 9), (cx - 6, cy + 9), (cx + 9, cy)])

        # 4. Ikon Next (>|)
        n_rect = self.buttons["next"]
        n_col = cyan if n_rect.collidepoint(mouse_pos) else white
        cx, cy = n_rect.center
        pygame.draw.polygon(surface, n_col, [(cx - 8, cy - 8), (cx - 8, cy + 8), (cx + 4, cy)])
        pygame.draw.rect(surface, n_col, (cx + 5, cy - 8, 3, 16))

        # 5. Ikon Shuffle (kanan)
        s_rect = self.buttons["shuffle"]
        s_col = cyan if shuffle_on else (white if s_rect.collidepoint(mouse_pos) else muted)
        cx, cy = s_rect.center
        pygame.draw.lines(surface, s_col, False, [(cx - 8, cy - 4), (cx - 2, cy - 4), (cx + 3, cy + 4), (cx + 8, cy + 4)], 2)
        pygame.draw.lines(surface, s_col, False, [(cx - 8, cy + 4), (cx - 2, cy + 4), (cx + 3, cy - 4), (cx + 8, cy - 4)], 2)
        pygame.draw.polygon(surface, s_col, [(cx + 9, cy - 4), (cx + 5, cy - 7), (cx + 5, cy - 1)])
        pygame.draw.polygon(surface, s_col, [(cx + 9, cy + 4), (cx + 5, cy + 1), (cx + 5, cy + 7)])
        if shuffle_on:
            pygame.draw.circle(surface, cyan, (cx, cy + 10), 2)

    def draw(self, surface, is_playing, is_paused, current_sec, repeat_on, shuffle_on, mouse_pos):
        """Merender satu kartu pemutar lagu lengkap."""
        # Latar belakang kartu biru navy gelap
        card_bg = (24, 38, 68) if is_playing else (20, 32, 58)
        pygame.draw.rect(surface, card_bg, self.rect)
        if is_playing:
            pygame.draw.rect(surface, (40, 210, 250), self.rect, width=1)

        # Thumbnail gambar lagu di kiri
        pygame.draw.rect(surface, (30, 48, 78), self.thumb_rect)
        if self.icon_surf is not None:
            fitted = self._fit_cover_image(self.icon_surf, self.thumb_rect.width, self.thumb_rect.height)
            surface.blit(fitted, self.thumb_rect.topleft)

        # Judul lagu
        title_surf = self.fonts["title"].render(self.track["title"], True, (245, 248, 255))
        surface.blit(title_surf, (self.content_x, self.rect.y + 18))

        # Hitung rasio progress lagu saat ini (0.0 sampai 1.0)
        elapsed = current_sec if is_playing else 0.0
        progress = min(1.0, elapsed / self.duration_sec) if self.duration_sec > 0 else 0.0

        # Garis progress bar putih & titik indikator hijau
        bar_end_x = self.content_x + self.bar_width
        knob_x = int(self.content_x + self.bar_width * progress)

        pygame.draw.line(surface, (235, 240, 245), (self.content_x, self.bar_y), (bar_end_x, self.bar_y), 2)
        if knob_x > self.content_x:
            pygame.draw.line(surface, (46, 175, 105), (self.content_x, self.bar_y), (knob_x, self.bar_y), 3)
        pygame.draw.circle(surface, (46, 175, 105), (knob_x, self.bar_y), 4)

        # Teks durasi di sebelah kanan progress bar (contoh: 01:10 / 02:35)
        total_str = format_waktu(self.duration_sec)
        if is_playing:
            dur_text = f"{format_waktu(elapsed)} / {total_str}"
        else:
            dur_text = total_str

        dur_surf = self.fonts["time"].render(dur_text, True, (235, 240, 248))
        surface.blit(dur_surf, (bar_end_x + 18, self.bar_y - dur_surf.get_height() // 2))

        # Gambar 5 tombol kontrol di bagian bawah kartu
        self._draw_icons(surface, is_playing, is_paused, repeat_on, shuffle_on, mouse_pos)


class PlaylistScreen(LayarDasar):
    """Child Class untuk halaman Playlist interaktif dengan kontrol pemutar musik di tiap kartu."""

<<<<<<< Updated upstream
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)

        # Warna & font sesuai tema PreGame / Playlist
        self.bar_black = (4, 6, 12)
        self.bar_border = (95, 110, 130)
        self.accent_cyan = (40, 210, 250)

        self.fonts = {
            "title": pygame.font.SysFont("consolas", 20, bold=True),
            "time": pygame.font.SysFont("consolas", 13, bold=True),
        }

        # Gunakan background bertema not balok biru yang sama seperti di gambar
        self.bg_image = self.muat_background(
            ["bgPregame_2.jpg", "bgPregame_2.jpeg", "bgPregame_2.png", "bgMainMenu.jpg"]
        )

        # Muat thumbnail icon1, icon2, icon3 dari folder aset
        self.card_icons = [
            self._load_thumbnail_asset("icon1"),
            self._load_thumbnail_asset("icon2"),
            self._load_thumbnail_asset("icon3"),
        ]

        # Tombol BACK bulat putih di pojok kiri atas
        self.back_center = (int(self.width * 0.045), int(self.height * 0.082))
        self.back_radius = int(self.height * 0.042)
        self.back_rect = pygame.Rect(
            self.back_center[0] - self.back_radius - 6,
            self.back_center[1] - self.back_radius - 6,
            (self.back_radius + 6) * 2,
            (self.back_radius + 6) * 2,
        )

        # Status pemutaran audio
        self.cards = []
        self.current_index = None
        self.is_paused = False
        self.repeat_mode = False
        self.shuffle_mode = False
        self.seek_offset_sec = 0.0
=======
    def __init__(self, screen_width: int, screen_height: int):
        # Memanggil konstruktor Parent Class (LayarDasar)
        super().__init__(screen_width, screen_height)

        # Inisialisasi kumpulan font untuk header, kartu lagu, metadata, dan timer
        font_family = "inter,segoe ui,arial"
        self.font_header = pygame.font.SysFont(font_family, 22, bold=True)
        self.font_badge = pygame.font.SysFont(font_family, 11, bold=True)
        self.font_back = pygame.font.SysFont(font_family, 30)
        self.font_title_sm = pygame.font.SysFont(font_family, 14, bold=True)
        self.font_meta_sm = pygame.font.SysFont(font_family, 10)
        self.font_title_lg = pygame.font.SysFont(font_family, 21, bold=True)
        self.font_meta_lg = pygame.font.SysFont(font_family, 12)
        self.font_time = pygame.font.SysFont(font_family, 10)
        self.white = (255, 255, 255)
        self.cyan = (0, 210, 255)
        self.font_title = pygame.font.SysFont("arial", 34, bold=True)
        self.font_subtitle = pygame.font.SysFont("arial", 16)

        # Area hitbox tombol kembali di pojok kiri atas
        self.back_rect = pygame.Rect(36, 30, 44, 44)

        # Encapsulation: state internal pemutar lagu (daftar lagu, indeks aktif, status play, posisi waktu)
        self._tracks = []
        self._active_index = 0
        self._is_playing = False
        self._times = []
        self._play_start_ticks = 0
        self._play_offset_sec = 0.0
        self._is_dragging_slider = False
        self._scroll_offset = 0.0

        # Menyimpan posisi & ukuran animasi tiap kartu lagu agar transisi bergerak mulus
        self._card_anim = []
        self._last_frame_ticks = pygame.time.get_ticks()

        # Variabel geometri interaksi UI (diperbarui setiap frame saat draw)
        self.back_center = (49, 50)
        self.back_radius = 23
        self.card_rects = []
        self.play_btn_rects = []
        self.slider_rect = pygame.Rect(0, 0, 0, 0)

        # Memuat background lewat method warisan LayarDasar dengan mode cover_scale
        self.bg_surface = self.muat_background(
            ["bgPlaylist.jpg", "bgPlaylist.png", "bgPregame_2.jpg", "bgPregame.jpg"],
            cover_scale=True,
            return_none_if_missing=True,
        )
        # Cache permukaan gambar cover lagu 
        self._cover_cache = {}
>>>>>>> Stashed changes

        # Muat daftar lagu awal
        self.refresh_tracks()

<<<<<<< Updated upstream
    def _load_thumbnail_asset(self, base_name):
        search_dirs = [
            self.root_dir / "asset",
            self.root_dir / "assets",
            self.root_dir / "assets" / "images",
            self.root_dir / "public" / "assets" / "python",
            self.root_dir,
            Path("asset"),
            Path("."),
        ]
        for folder in search_dirs:
            for ext in (".png", ".jpg", ".jpeg", ".webp"):
                img_path = folder / f"{base_name}{ext}"
                if img_path.exists():
                    return pygame.image.load(str(img_path)).convert_alpha()
        return None

    def refresh_tracks(self):
        """Memuat daftar lagu dan menyusun 3 kartu pemutar musik secara vertikal."""
        raw_tracks = musicConfig.get_all_sounds()
        self.cards = []

        card_x = int(self.width * 0.078)
        card_w = int(self.width * 0.53)
        card_h = int(self.height * 0.215)
        card_gap = int(self.height * 0.048)
        start_y = int(self.height * 0.19)

        for idx, track in enumerate(raw_tracks):
            rect = pygame.Rect(card_x, start_y + idx * (card_h + card_gap), card_w, card_h)
            icon_surf = self.card_icons[idx] if idx < len(self.card_icons) else None
            self.cards.append(SongPlayerCard(idx, track, rect, icon_surf, self.fonts))

    def _get_current_sec(self):
        """Menghitung posisi detik lagu yang sedang diputar."""
        if self.current_index is None:
            return 0.0
        pos_ms = pygame.mixer.music.get_pos()
        if pos_ms < 0:
            return self.seek_offset_sec
        return self.seek_offset_sec + (pos_ms / 1000.0)

    def _play_track(self, idx, start_sec=0.0):
        """Memulai pemutaran lagu pada indeks tertentu."""
        if not self.cards:
            return
        idx = idx % len(self.cards)
        track = self.cards[idx].track
        pygame.mixer.music.load(track["path"])
        pygame.mixer.music.set_volume(0.85)
        try:
            pygame.mixer.music.play(start=start_sec)
        except Exception:
            pygame.mixer.music.play()
            start_sec = 0.0

        self.current_index = idx
        self.is_paused = False
        self.seek_offset_sec = start_sec

    def _toggle_play_pause(self, idx):
        """Memutar lagu baru, menjeda lagu aktif, atau melanjutkan lagu yang dijeda."""
        if self.current_index != idx:
            self._play_track(idx, 0.0)
        else:
            if self.is_paused:
                pygame.mixer.music.unpause()
                self.is_paused = False
            elif pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
                self.is_paused = True
            else:
                self._play_track(idx, 0.0)

    def _next_track(self):
        """Pindah ke lagu berikutnya (atau acak jika mode Shuffle aktif)."""
        if not self.cards:
            return
        if self.current_index is None:
            self._play_track(0)
            return

        if self.shuffle_mode and len(self.cards) > 1:
            choices = [i for i in range(len(self.cards)) if i != self.current_index]
            self._play_track(random.choice(choices))
        else:
            self._play_track((self.current_index + 1) % len(self.cards))

    def _prev_track(self):
        """Pindah ke lagu sebelumnya (atau ulang dari awal jika sudah berjalan > 3 detik)."""
        if not self.cards:
            return
        if self.current_index is None:
            self._play_track(0)
            return
=======
    @property
    def active_index(self) -> int:
        """Mengembalikan indeks lagu yang sedang dipilih/aktif."""
        return self._active_index

    @property
    def is_playing(self) -> bool:
        """Mengembalikan status apakah lagu sedang diputar (True) atau dijeda (False)."""
        return self._is_playing

    def _find_asset_cover(self, track) -> str | None:
        """Mencari file ikon lagu di folder assets/ berdasarkan id atau judul lagu."""
        base_root = getattr(self, "root_dir", Path(__file__).resolve().parent.parent)
        cover_dirs = [
            base_root / "assets",
            base_root / "assets" / "icons",
            base_root / "assets" / "covers",
            base_root / "assets" / "images",
        ]

        sid = str(track.get("id", "")).strip().lower()
        title_key = str(track.get("title", "")).strip().lower()

        # daftar kandidat nama file gambar berdasarkan mapping atau nama asli lagu
        candidate_stems = []
        for lookup in (sid, title_key):
            if lookup in COVER_NAME_MAP:
                candidate_stems.extend(COVER_NAME_MAP[lookup])
            if lookup:
                candidate_stems.append(lookup)
                candidate_stems.append(lookup.replace(" ", "_"))
                candidate_stems.append(f"icon_{lookup}")
                candidate_stems.append(f"cover_{lookup}")

        # Hilangkan duplikat dengan tetap mempertahankan urutan prioritas
        unique_stems = list(dict.fromkeys(candidate_stems))

        # Cek keberadaan file dengan berbagai ekstensi gambar yang didukung
        for folder in cover_dirs:
            for stem in unique_stems:
                for ext in (".png", ".jpg", ".jpeg", ".webp"):
                    candidate = folder / f"{stem}{ext}"
                    if candidate.is_file():
                        return str(candidate)
        return None

    def _get_cover_surface(self, track, size: int) -> pygame.Surface:
        """Membuat atau mengambil dari cache gambar cover lagu berbentuk persegi dengan sudut membulat."""
        key = (track.get("id") or track["title"], size)
        if key in self._cover_cache:
            return self._cover_cache[key]

        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cover_path = track.get("cover_path")
        if not (cover_path and os.path.isfile(cover_path)):
            cover_path = self._find_asset_cover(track)

        # Muat gambar cover dari file jika tersedia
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

        # Fallback: gambar ikon not balok dan gradasi warna jika file cover tidak ditemukan
        if not loaded:
            accent = track.get("accent", (80, 190, 240))
            for y in range(size):
                t = y / max(1, size - 1)
                pygame.draw.line(
                    surf,
                    (int(10 + accent[0] * 0.45 * t), int(28 + accent[1] * 0.45 * t), int(58 + accent[2] * 0.55 * t), 255),
                    (0, y), (size, y),
                )
            pygame.draw.circle(surf, (*accent, 75), (int(size * 0.72), int(size * 0.3)), int(size * 0.28))
            pygame.draw.circle(surf, (240, 250, 255, 200), (int(size * 0.42), int(size * 0.65)), max(3, size // 10))
            stem_x = int(size * 0.42) + max(2, size // 11)
            pygame.draw.line(surf, (240, 250, 255, 210), (stem_x, int(size * 0.65)), (stem_x, int(size * 0.28)), max(2, size // 24))

        # Terapkan masking sudut membulat (rounded corners) pada cover
        radius = 8 if size >= 60 else 5
        mask = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, size, size), border_radius=radius)
        rounded = pygame.Surface((size, size), pygame.SRCALPHA)
        rounded.blit(surf, (0, 0))
        rounded.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        self._cover_cache[key] = rounded
        return rounded

    def refresh_tracks(self):
        """Mengambil daftar lagu dari musicConfig dan menginisialisasi status serta posisi animasi kartu."""
        raw_tracks = []
        if hasattr(musicConfig, "get_all_sounds"):
            raw_tracks = musicConfig.get_all_sounds() or []
        elif hasattr(musicConfig, "get_playlist"):
            raw_tracks = musicConfig.get_playlist() or []

        # Kumpulkan metadata tambahan dari get_playlist jika ada
        playlist_meta = {}
        if hasattr(musicConfig, "get_playlist"):
            for item in (musicConfig.get_playlist() or []):
                title_key = str(item.get("title", "")).strip().lower()
                if title_key:
                    playlist_meta[title_key] = item

        # Gabungkan data lagu dengan metadata default
        self._tracks = []
        if raw_tracks:
            for item in raw_tracks:
                title = item.get("title", "Untitled")
                key = title.strip().lower()
                meta = {**DEFAULT_METADATA.get(key, {}), **playlist_meta.get(key, {}), **item}
                raw_bpm = str(meta.get("bpm", 120)).split()[0]
                bpm_val = int(float(raw_bpm)) if raw_bpm.replace(".", "", 1).isdigit() else 120
                self._tracks.append({
                    "id": meta.get("id", ""),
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
            # Gunakan daftar lagu default jika musicConfig kosong
            for title_key, meta in DEFAULT_METADATA.items():
                self._tracks.append({
                    "id": title_key.replace(" ", "_"),
                    "title": title_key.title(), "path": None,
                    "duration": float(meta["duration"]), "initial_time": float(meta["initial_time"]),
                    "bpm": meta["bpm"], "genre": meta["genre"], "cover_path": None, "accent": meta["accent"],
                })

        # Set lagu aktif awal dan reset posisi waktu pemutaran
        self._active_index = min(1, len(self._tracks) - 1) if self._tracks else 0
        self._times = [t["initial_time"] for t in self._tracks]
        self._is_playing = False
        self._scroll_offset = 0.0

        # Inisialisasi geometri awal setiap daftar lagu
        stage_x, stage_w, stage_y = self._get_stage_metrics()
        self._card_anim = []
        for idx in range(len(self._tracks)):
            tx, ty, tw, th = self._target_card_geometry(idx, stage_x, stage_w, stage_y)
            self._card_anim.append({"x": tx, "y": ty, "w": tw, "h": th})

    def _start_audio_at(self, idx: int, start_sec: float):
        """Memulai pemutaran audio lagu pada indeks tertentu dari detik ke-start_sec."""
        track = self._tracks[idx]
        start_sec = max(0.0, min(start_sec, track["duration"]))
        self._times[idx] = start_sec
        self._play_offset_sec = start_sec
        self._play_start_ticks = pygame.time.get_ticks()
>>>>>>> Stashed changes

        if self._get_current_sec() > 3.0:
            self._play_track(self.current_index, 0.0)
        else:
            self._play_track((self.current_index - 1) % len(self.cards))

    def update(self, *args, **kwargs):
        """Otomatis mengulang lagu (Repeat) atau lanjut lagu berikutnya saat lagu habis."""
        if self.current_index is not None and not self.is_paused:
            if not pygame.mixer.music.get_busy():
                if self.repeat_mode:
                    self._play_track(self.current_index, 0.0)
                else:
<<<<<<< Updated upstream
                    self._next_track()

    def handle_event(self, event):
        """Menangani tombol kembali dan seluruh interaksi klik pada tiap kartu pemutar."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            musicConfig.stop_music()
            self.current_index = None
            self.is_paused = False
            return "MAIN_MENU"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Cek klik tombol BACK bulat di kiri atas
            if self.back_rect.collidepoint(event.pos):
=======
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.set_volume(0.85)
                    pygame.mixer.music.play()
                # Lompat ke posisi detik yang diinginkan jika tidak mulai dari awal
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
        self._is_playing = True

    def select_track(self, idx: int, toggle_play: bool = False):
        """Memilih kartu lagu berdasarkan indeks dan opsional melakukan play/pause."""
        if not (0 <= idx < len(self._tracks)):
            return
        # Jika mengklik lagu yang sudah aktif, toggle antara play dan pause
        if idx == self._active_index:
            if toggle_play:
                if self._is_playing:
                    self._sync_current_time()
                    try:
                        pygame.mixer.music.pause()
                    except Exception:
                        pass
                    self._is_playing = False
                else:
                    self._start_audio_at(idx, self._times[idx])
            return

        # Jika berpindah ke lagu lain, hentikan lagu sebelumnya
        musicConfig.stop_music()
        self._active_index = idx
        self._is_playing = False
        if toggle_play:
            self._start_audio_at(idx, self._times[idx])

    def _seek_to_mouse_x(self, mouse_x: int):
        """Mengubah posisi waktu lagu sesuai titik klik/geser pada progress slider."""
        if not self._tracks or self.slider_rect.width <= 0:
            return
        ratio = max(0.0, min(1.0, (mouse_x - self.slider_rect.x) / self.slider_rect.width))
        new_sec = ratio * self._tracks[self._active_index]["duration"]
        self._times[self._active_index] = new_sec
        if self._is_playing:
            self._start_audio_at(self._active_index, new_sec)

    def _sync_current_time(self):
        """Memperbarui timer lagu yang sedang berjalan dan menghentikannya saat durasi habis."""
        if not self._is_playing or self._is_dragging_slider or not self._tracks:
            return
        elapsed = (pygame.time.get_ticks() - self._play_start_ticks) / 1000.0
        cur = self._play_offset_sec + elapsed
        duration = self._tracks[self._active_index]["duration"]
        if cur >= duration:
            self._times[self._active_index] = 0.0
            self._is_playing = False
            musicConfig.stop_music()
        else:
            self._times[self._active_index] = cur

    def _get_stage_metrics(self):
        """Menghitung koordinat X, lebar maksimal stage kartu lagu, dan batas atas Y."""
        stage_w = min(self.width - 64, 704)
        return (self.width - stage_w) // 2, stage_w, 84

    def _target_card_geometry(self, idx: int, stage_x: float, stage_w: float, stage_y: float):
        """Menghitung posisi dan ukuran target tiap kartu (kartu aktif membesar, lainnya mengecil)."""
        anchor_y = stage_y + max(96, int((self.height - 320) * 0.45)) + self._scroll_offset
        if idx < self._active_index:
            top = anchor_y - (self._active_index - idx) * 50
        elif idx == self._active_index:
            top = anchor_y
        else:
            top = anchor_y + 152 + (idx - self._active_index - 1) * 52

        if idx == self._active_index:
            return float(stage_x), top, float(stage_w), 140.0
        return stage_x + stage_w * 0.1307, top, stage_w * 0.7386, 42.0

    def update(self, dt: float | None = None, **kwargs):
        """Memperbarui waktu lagu dan interpolasi animasi perpindahan kartu tiap frame."""
        now = pygame.time.get_ticks()
        if dt is None:
            dt = min(0.05, (now - self._last_frame_ticks) / 1000.0)
        self._last_frame_ticks = now
        self._sync_current_time()

        # Interpolasi eksponensial (smooth lerp) menuju posisi target kartu
        stage_x, stage_w, stage_y = self._get_stage_metrics()
        lerp_t = 1.0 - math.exp(-12.0 * dt)
        for idx in range(len(self._tracks)):
            tx, ty, tw, th = self._target_card_geometry(idx, stage_x, stage_w, stage_y)
            state = self._card_anim[idx]
            state["x"] += (tx - state["x"]) * lerp_t
            state["y"] += (ty - state["y"]) * lerp_t
            state["w"] += (tw - state["w"]) * lerp_t
            state["h"] += (th - state["h"]) * lerp_t

    def handle_event(self, event):
        """Menangani kontrol keyboard, scroll mouse, klik kartu, tombol play, dan slider waktu."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                musicConfig.stop_music()
                self._is_playing = False
                return "MAIN_MENU"
            elif event.key == pygame.K_UP and self._tracks:
                self.select_track(max(0, self._active_index - 1), toggle_play=False)
            elif event.key == pygame.K_DOWN and self._tracks:
                self.select_track(min(len(self._tracks) - 1, self._active_index + 1), toggle_play=False)
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN) and self._tracks:
                self.select_track(self._active_index, toggle_play=True)
            elif event.key == pygame.K_LEFT and self._tracks:
                # Mundurkan posisi lagu 5 detik
                new_t = max(0.0, self._times[self._active_index] - 5.0)
                self._times[self._active_index] = new_t
                if self._is_playing:
                    self._start_audio_at(self._active_index, new_t)
            elif event.key == pygame.K_RIGHT and self._tracks:
                # Majukan posisi lagu 5 detik
                dur = self._tracks[self._active_index]["duration"]
                new_t = min(dur, self._times[self._active_index] + 5.0)
                self._times[self._active_index] = new_t
                if self._is_playing:
                    self._start_audio_at(self._active_index, new_t)

        # Navigasi antar lagu menggunakan scroll wheel mouse
        elif event.type == pygame.MOUSEWHEEL and self._tracks:
            if event.y > 0:
                self.select_track(max(0, self._active_index - 1), toggle_play=False)
            elif event.y < 0:
                self.select_track(min(len(self._tracks) - 1, self._active_index + 1), toggle_play=False)

        # Penanganan klik kiri mouse
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.back_rect.collidepoint(mx, my):
>>>>>>> Stashed changes
                musicConfig.stop_music()
                self.current_index = None
                self.is_paused = False
                return "MAIN_MENU"
<<<<<<< Updated upstream

            # Cek klik pada setiap kartu lagu
            for card in self.cards:
                action_type, detail = card.check_click(event.pos)
                if action_type == "BUTTON":
                    if detail == "play_pause":
                        self._toggle_play_pause(card.index)
                    elif detail == "next":
                        if self.current_index != card.index:
                            self.current_index = card.index
                        self._next_track()
                    elif detail == "prev":
                        if self.current_index != card.index:
                            self.current_index = card.index
                        self._prev_track()
                    elif detail == "repeat":
                        self.repeat_mode = not self.repeat_mode
                    elif detail == "shuffle":
                        self.shuffle_mode = not self.shuffle_mode
                    return None

                elif action_type == "SEEK":
                    target_sec = card.duration_sec * detail
                    self._play_track(card.index, target_sec)
                    return None

                elif action_type == "CARD":
                    if self.current_index != card.index:
                        self._play_track(card.index, 0.0)
                    return None

        return None

    def _draw_top_bar(self, surface, mouse_pos):
        """Menggambar bilah hitam menyudut di bagian atas dan tombol BACK bulat putih."""
        top_strip_h = int(self.height * 0.095)
        pygame.draw.rect(surface, (8, 12, 22), (0, 0, self.width, top_strip_h))
        pygame.draw.line(surface, self.bar_border, (0, top_strip_h), (self.width, top_strip_h), 1)

        poly_points = [
            (0, 0),
            (int(self.width * 0.605), 0),
            (int(self.width * 0.475), int(self.height * 0.15)),
            (0, int(self.height * 0.15)),
=======
            # Klik pada area slider waktu untuk melakukan seeking
            if self._tracks and self.slider_rect.inflate(14, 18).collidepoint(mx, my):
                self._is_dragging_slider = True
                self._seek_to_mouse_x(mx)
                return None
            # Klik pada tombol Play/Pause di dalam kartu
            for idx, btn_rect in self.play_btn_rects:
                if btn_rect.collidepoint(mx, my):
                    self.select_track(idx, toggle_play=True)
                    return None
            # Klik pada badan kartu untuk memilih lagu tersebut
            for idx, card_rect in self.card_rects:
                if card_rect.collidepoint(mx, my):
                    self.select_track(idx, toggle_play=False)
                    return None

        # Geser slider waktu saat tombol mouse ditahan
        elif event.type == pygame.MOUSEMOTION and self._is_dragging_slider:
            self._seek_to_mouse_x(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._is_dragging_slider = False

        return None

    def _draw_glow_rect(self, surface, rect: pygame.Rect, radius: int):
        """Menggambar efek pendar cahaya (neon glow) di sekeliling kartu lagu yang aktif."""
        pad = 20
        glow_surf = pygame.Surface((rect.w + pad * 2, rect.h + pad * 2), pygame.SRCALPHA)
        for expand, color in [(14, (36, 217, 255, 22)), (10, (36, 217, 255, 38)), (6, (74, 242, 255, 60)), (3, (99, 240, 255, 95))]:
            r = pygame.Rect(pad - expand // 2, pad - expand // 2, rect.w + expand, rect.h + expand)
            pygame.draw.rect(glow_surf, color, r, border_radius=radius + expand // 2)
        surface.blit(glow_surf, (rect.x - pad, rect.y - pad))

    def _draw_header(self, surface, mouse_pos):
        """Helper method untuk menggambar header alternatif dengan tombol kembali bulat."""
        cx, cy = self.back_center
        r = self.back_radius
        hovered = math.hypot(mouse_pos[0] - cx, mouse_pos[1] - cy) <= r

        btn_surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(btn_surf, (46, 122, 215, 200) if hovered else BACK_BTN_FILL, (r + 2, r + 2), r)
        pygame.draw.circle(btn_surf, BACK_BTN_STROKE, (r + 2, r + 2), r, width=1)
        surface.blit(btn_surf, (cx - r - 2, cy - r - 2))

        chevron = self.font_back.render("‹", True, (245, 250, 255))
        surface.blit(chevron, (cx - chevron.get_width() // 2 - 1, cy - chevron.get_height() // 2 - 2))

        text_x = cx + r + 14
        surface.blit(self.font_header.render("PLAYLIST", True, TEXT_PRIMARY), (text_x, cy - 21))

        badge_txt = self.font_badge.render("YonDTiles", True, BADGE_TEXT)
        badge_rect = pygame.Rect(text_x, cy + 5, badge_txt.get_width() + 14, 18)
        badge_bg = pygame.Surface((badge_rect.w, badge_rect.h), pygame.SRCALPHA)
        pygame.draw.rect(badge_bg, BADGE_BG, badge_bg.get_rect(), border_radius=5)
        surface.blit(badge_bg, badge_rect.topleft)
        surface.blit(badge_txt, (badge_rect.x + 7, badge_rect.y + (badge_rect.h - badge_txt.get_height()) // 2))

    def _draw_play_pause_icon(self, surface, rect: pygame.Rect, playing: bool, is_selected: bool):
        """Menggambar ikon segitiga Play atau dua garis vertikal Pause di tengah tombol."""
        cx, cy = rect.center
        if playing:
            bar_w, bar_h, gap = 3, (14 if is_selected else 11), 4
            pygame.draw.rect(surface, TEXT_PRIMARY, (cx - gap // 2 - bar_w, cy - bar_h // 2, bar_w, bar_h), border_radius=1)
            pygame.draw.rect(surface, TEXT_PRIMARY, (cx + gap // 2, cy - bar_h // 2, bar_w, bar_h), border_radius=1)
        else:
            size = 8 if is_selected else 6
            pygame.draw.polygon(surface, TEXT_PRIMARY, [(cx - size + 2, cy - size), (cx - size + 2, cy + size), (cx + size + 1, cy)])

    def _draw_time_control(self, surface, card_rect: pygame.Rect, track: dict, current_time: float):
        """Menggambar progress bar interaktif (slider) beserta waktu berjalan dan total durasi."""
        rail_x, rail_y, rail_w, rail_h = card_rect.x + 132, card_rect.y + 104, max(140, card_rect.w - 156), 4
        self.slider_rect = pygame.Rect(rail_x, rail_y, rail_w, rail_h)

        duration = max(1.0, track["duration"])
        progress = max(0.0, min(1.0, current_time / duration))
        pygame.draw.rect(surface, RAIL_BG, self.slider_rect, border_radius=2)

        # Bagian bar yang sudah terisi warna cyan neon
        fill_w = int(rail_w * progress)
        if fill_w > 0:
            pygame.draw.rect(surface, CYAN_NEON, (rail_x, rail_y, fill_w, rail_h), border_radius=2)

        # Lingkaran penunjuk (thumb) pada slider
        pygame.draw.circle(surface, CYAN_NEON, (rail_x + fill_w, rail_y + rail_h // 2), 7)
        pygame.draw.circle(surface, TEXT_PRIMARY, (rail_x + fill_w, rail_y + rail_h // 2), 7, width=1)

        # Teks waktu saat ini (kiri) dan total durasi (kanan)
        cur_lbl = self.font_time.render(format_time(current_time), True, TEXT_SECONDARY)
        dur_lbl = self.font_time.render(format_time(duration), True, TEXT_SECONDARY)
        surface.blit(cur_lbl, (rail_x + 4, rail_y + 10))
        surface.blit(dur_lbl, (rail_x + rail_w - dur_lbl.get_width() - 4, rail_y + 10))

    def _draw_track_card(self, surface, idx: int, mouse_pos):
        """Merender satu kartu lagu (cover, nomor urut, judul, BPM/genre, tombol play, dan slider)."""
        track = self._tracks[idx]
        state = self._card_anim[idx]
        rect = pygame.Rect(int(state["x"]), int(state["y"]), int(state["w"]), int(state["h"]))
        selected = idx == self._active_index
        hovered = rect.collidepoint(mouse_pos)
        self.card_rects.append((idx, rect))

        radius = 12 if selected else 8
        if selected:
            self._draw_glow_rect(surface, rect, radius)

        # Latar dan garis tepi kartu
        card_surf = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, SEL_CARD_BG if selected else (CARD_HOVER_BG if hovered else CARD_BG), card_surf.get_rect(), border_radius=radius)
        pygame.draw.rect(card_surf, CYAN_NEON if selected else CARD_BORDER, card_surf.get_rect(), width=2 if selected else 1, border_radius=radius)
        surface.blit(card_surf, rect.topleft)

        # Gambar cover lagu di sisi kiri kartu
        cover_size = 94 if selected else 32
        cover_x = rect.x + (18 if selected else 11)
        cover_y = rect.y + (23 if selected else (rect.h - cover_size) // 2)
        surface.blit(self._get_cover_surface(track, cover_size), (cover_x, cover_y))
        pygame.draw.rect(surface, CYAN_NEON if selected else COVER_BORDER[:3], (cover_x, cover_y, cover_size, cover_size), width=2 if selected else 1, border_radius=8 if selected else 5)

        # Teks nomor urut, judul lagu, serta metadata (durasi, BPM, genre)
        num_str = f"{idx + 1:02d} | {track['title']}"
        meta_str = f"{format_time(track['duration'])}  |  {track['bpm']} BPM  |  {track['genre']}"
        copy_x, copy_y = rect.x + (132 if selected else 56), rect.y + (18 if selected else 5)
        max_text_w = rect.w - (250 if selected else 160)
        title_font = self.font_title_lg if selected else self.font_title_sm
        meta_font = self.font_meta_lg if selected else self.font_meta_sm

        # Potong judul dengan '...' jika melebihi lebar area teks
        display_title = num_str
        while title_font.size(display_title)[0] > max_text_w and len(display_title) > 6:
            display_title = display_title[:-4] + "..."

        title_surf = title_font.render(display_title, True, TEXT_PRIMARY)
        surface.blit(title_surf, (copy_x, copy_y))
        surface.blit(meta_font.render(meta_str, True, TEXT_SECONDARY), (copy_x, copy_y + title_surf.get_height() + (4 if selected else 1)))

        # Tombol Play/Pause di sisi kanan kartu
        btn_rect = pygame.Rect(rect.right - 102, rect.y + 23, 88, 30) if selected else pygame.Rect(rect.right - 90, rect.y + (rect.h - 24) // 2, 74, 24)
        btn_radius = 8 if selected else 6
        self.play_btn_rects.append((idx, btn_rect))

        btn_surf = pygame.Surface((btn_rect.w, btn_rect.h), pygame.SRCALPHA)
        btn_fill = (12, 82, 122, 245) if btn_rect.collidepoint(mouse_pos) else (SEL_BTN_BG if selected else BTN_BG)
        pygame.draw.rect(btn_surf, btn_fill, btn_surf.get_rect(), border_radius=btn_radius)
        pygame.draw.rect(btn_surf, CYAN_NEON if selected else BTN_BORDER, btn_surf.get_rect(), width=2 if selected else 1, border_radius=btn_radius)
        surface.blit(btn_surf, btn_rect.topleft)
        self._draw_play_pause_icon(surface, btn_rect, selected and self._is_playing, selected)

        # Tampilkan slider waktu hanya pada kartu yang sedang aktif dan telah membesar
        if selected and rect.h > 110:
            self._draw_time_control(surface, rect, track, self._times[idx])

    def draw(self, surface: pygame.Surface, **kwargs):
        """Merender keseluruhan halaman Playlist ke layar."""
        # Gambar latar belakang
        if self.bg_surface is not None:
            surface.blit(self.bg_surface, (0, 0))
        else:
            surface.fill(BG_BASE)

        mouse_pos = pygame.mouse.get_pos()
        self.card_rects = []
        self.play_btn_rects = []

        # Render kartu tidak aktif terlebih dahulu, lalu kartu aktif di lapisan paling atas
        for idx in range(len(self._tracks)):
            if idx != self._active_index:
                self._draw_track_card(surface, idx, mouse_pos)
        if self._tracks:
            self._draw_track_card(surface, self._active_index, mouse_pos)

        # --- HEADER & TOMBOL BACK (Box selalu tampil + Badge YonDTiles) ---
        is_back_hover = self.back_rect.collidepoint(mouse_pos)
        arrow_color = (0, 210, 255) if is_back_hover else (255, 255, 255)

        # Box tombol kembali (selalu tampil tanpa harus di-hover, lebih terang saat hover)
        box_fill = (0, 210, 255, 75) if is_back_hover else (0, 210, 255, 40)
        box_border = (0, 210, 255, 220) if is_back_hover else (0, 210, 255, 160)

        box_surf = pygame.Surface((self.back_rect.width, self.back_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box_surf, box_fill, box_surf.get_rect(), border_radius=10)
        pygame.draw.rect(box_surf, box_border, box_surf.get_rect(), width=1, border_radius=10)
        surface.blit(box_surf, self.back_rect.topleft)

        # Ikon panah '<'
        cx, cy = self.back_rect.center
        arrow_points = [
            (cx + 5, cy - 10),
            (cx - 6, cy),
            (cx + 5, cy + 10),
>>>>>>> Stashed changes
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

    def draw(self, surface):
        """Merender background, bilah atas, dan seluruh kartu pemutar lagu."""
        surface.blit(self.bg_image, (0, 0))
        mouse_pos = pygame.mouse.get_pos()

        current_sec = self._get_current_sec()
        for card in self.cards:
            is_playing = card.index == self.current_index
            card.draw(
                surface,
                is_playing=is_playing,
                is_paused=self.is_paused if is_playing else False,
                current_sec=current_sec if is_playing else 0.0,
                repeat_on=self.repeat_mode,
                shuffle_on=self.shuffle_mode,
                mouse_pos=mouse_pos,
            )

        self._draw_top_bar(surface, mouse_pos)