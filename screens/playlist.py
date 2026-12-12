from pathlib import Path
import random
import pygame
from screens.layar_dasar import LayarDasar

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

        self.refresh_tracks()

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
                musicConfig.stop_music()
                self.current_index = None
                self.is_paused = False
                return "MAIN_MENU"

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