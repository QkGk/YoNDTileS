from pathlib import Path
import pygame
from screens.layar_dasar import LayarDasar
import core.musicConfig as musicConfig

# Konstanta warna 
WHITE = (245, 248, 252)
BLACK = (10, 15, 24)
RED = (255, 65, 65)
GRAY = (200, 200, 200)
GREEN = (0, 210, 100)
CYAN_BORDER = (0, 145, 235)
CYAN_GLOW = (115, 225, 245)
SIDE_OVERLAY = (4, 10, 20, 145)
LANE_OVERLAY = (255, 255, 255, 22)
LANE_DIVIDER = (30, 50, 65, 110)
WEBCAM_BOX_BG = (212, 212, 212)
WEBCAM_TEXT_COL = (110, 110, 110)

<<<<<<< Updated upstream
PIXELS_PER_MS = 0.45   # Kecepatan jatuh tile (piksel per milidetik)
COUNTDOWN_MS = 3000    # Waktu hitung mundur 3 detik sebelum mulai / lanjut
=======
# Palet warna & skala referensi RESULTS (basis kanvas 1366x768)
REF_W, REF_H = 1366, 768
RES_BG = (5, 10, 26)         # #050a1a
RES_BTN_BG = (8, 19, 38)     # #081326
RES_PANEL_BG = (11, 22, 41)  # #0b1629
RES_WHITE = (255, 255, 255)  # #ffffff
RES_MUTED = (186, 201, 224)  # #bac9e0
RES_CYAN = (119, 228, 240)   # #77e4f0
RES_BORDER = (67, 85, 112)   # #435570

PIXELS_PER_MS = 0.45
COUNTDOWN_MS = 3000
>>>>>>> Stashed changes


class Tile:
    """Kelas entitas balok nada (tile) yang jatuh pada salah satu dari 4 jalur piano."""

    def __init__(self, column, target_ms, lane_x, column_width, tile_width, tile_height, hit_line_y):
        self.column = column
        self.target_ms = target_ms
        self.x = lane_x + column * column_width + (column_width - tile_width) // 2
        self.y = -tile_height
        self.width = tile_width
        self.height = tile_height
        self.hit_line_y = hit_line_y

    def sync_position(self, song_time_ms):
        """Menghitung koordinat Y tile agar sinkron dengan waktu musik yang sedang berjalan."""
        time_diff = self.target_ms - song_time_ms
        self.y = int(self.hit_line_y - (self.height / 2) - (time_diff * PIXELS_PER_MS))

    def draw(self, surface):
        """Menggambar balok hitam dengan garis tepi biru cyan menyala."""
        tile_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surface, BLACK, tile_rect, border_radius=4)
        pygame.draw.rect(surface, CYAN_GLOW, tile_rect, width=2, border_radius=4)


class GameplayScreen(LayarDasar):
    """Child Class utama untuk mekanik permainan Piano Tiles, skor, nyawa, dan HUD."""

    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)
        self.audio_offset_ms = 0
        self.music_volume = 0.8

<<<<<<< Updated upstream
        # Proporsi layout: Panel Kir, 4 Kolom Game, dan Panel Kanan 
=======
        # Encapsulation: atribut konfigurasi & status inti bersifat private
        self.__audio_offset_ms = 0
        self.__music_volume = 0.8
        self.__score = 0
        self.__max_lives = 5
        self.__lives = 5

        # Faktor skala proporsional terhadap kanvas referensi 1366x768
        self._sx = self.width / REF_W
        self._sy = self.height / REF_H

>>>>>>> Stashed changes
        self.side_panel_w = int(round(self.width * 0.22))
        self.game_area_x = self.side_panel_w
        self.game_area_w = self.width - (self.side_panel_w * 2)
        self.column_width = self.game_area_w // 4

        # Dimensi balok tile dan waktu kemunculan awal (lead time)
        self.tile_width = self.column_width - 8
        self.tile_height = int(round(self.height * 0.21))
        self.hit_line_y = 0
        self.lead_time_ms = int((self.hit_line_y + self.tile_height / 2) / PIXELS_PER_MS)

        # Memuat background gameplay lewat method warisan LayarDasar
        self.bg_surface = self.muat_background("bgGameplay.jpg", fallback_color=(8, 22, 42))
        self.result_bg_surface = self._build_result_landscape()

<<<<<<< Updated upstream
        # Inisialisasi font HUD (skor, nyawa, hitung mundur, dan hasil akhir)
        self.font_score_label = pygame.font.SysFont("consolas", max(26, int(self.height * 0.068)), bold=True)
        self.font_score_val = pygame.font.SysFont("consolas", max(32, int(self.height * 0.082)), bold=True)
        self.font_lives = pygame.font.SysFont("consolas", max(18, int(self.height * 0.036)), bold=True)
        self.font_webcam = pygame.font.SysFont("consolas", max(16, int(self.height * 0.032)), bold=True)
=======
        # Font Gameplay HUD (semua menggunakan Arial)
        self.font_score_label = pygame.font.SysFont("arial", max(26, int(self.height * 0.068)), bold=True)
        self.font_score_val = pygame.font.SysFont("arial", max(32, int(self.height * 0.082)), bold=True)
        self.font_lives = pygame.font.SysFont("arial", max(18, int(self.height * 0.036)), bold=True)
        self.font_webcam = pygame.font.SysFont("arial", max(16, int(self.height * 0.032)), bold=True)
>>>>>>> Stashed changes
        self.font_countdown = pygame.font.SysFont("arial", 110, bold=True)
        self.font_result_title = pygame.font.SysFont("arial", 44, bold=True)
        self.font_result_sub = pygame.font.SysFont("arial", 22)
        self.font_btn = pygame.font.SysFont("arial", 20, bold=True)

<<<<<<< Updated upstream
        # Variabel status permainan 
=======
        # Font RESULTS (semua menggunakan Arial)
        self.font_res_26 = pygame.font.SysFont("arial", self._ry(26), bold=True)
        self.font_res_24 = pygame.font.SysFont("arial", self._ry(24))
        self.font_res_18 = pygame.font.SysFont("arial", self._ry(18), bold=True)
        self.font_res_64 = pygame.font.SysFont("arial", self._ry(64), bold=True)
        self.font_res_112 = pygame.font.SysFont("arial", self._ry(112), bold=True)
        self.font_res_25 = pygame.font.SysFont("arial", self._ry(25), bold=True)
        self.font_res_44 = pygame.font.SysFont("arial", self._ry(44), bold=True)
        self.font_res_23 = pygame.font.SysFont("arial", self._ry(23), bold=True)
        self.font_res_34 = pygame.font.SysFont("arial", self._ry(34), bold=True)

>>>>>>> Stashed changes
        self.selected_song_id = None
        self.song_title = ""
        self.tiles = []
        self.beatmap = []
        self.total_notes = 0
        self.score = 0
        self.hits = 0
        self.combo = 0
        self.max_combo = 0
        self.accuracy = 0.0
        self.max_lives = 5
        self.lives = 5
        self.game_over = False
        self.song_finished = False
        self.music_started = False
        self.start_ticks = 0
        self.music_play_ticks = 0
        self.countdown_value = 0

        # Status jeda (Pause) dan hitung mundur saat melanjutkan permainan
        self.paused = False
        self.pause_start_ticks = 0
        self.resume_countdown_active = False
        self.resume_countdown_start_ticks = 0

        # Area tombol Pause di pojok kiri atas
        pause_size = max(44, int(self.height * 0.085))
        self.btn_pause_hud = pygame.Rect(
            int(self.width * 0.022),
            int(self.height * 0.032),
            pause_size,
            pause_size,
        )

        # Area kotak preview Webcam di panel kanan bawah
        cam_margin = int(self.side_panel_w * 0.07)
        cam_w = self.side_panel_w - (cam_margin * 2)
        cam_h = int(cam_w * 0.62)
        self.webcam_rect = pygame.Rect(
            self.width - self.side_panel_w + cam_margin,
            self.height - cam_h - int(self.height * 0.055),
            cam_w,
            cam_h,
        )

<<<<<<< Updated upstream
        # Posisi 3 tombol ikon pada layar After-Game (Replay, Pilih Lagu, Home)
        center_x = self.width // 2
        center_y = self.height // 2
        icon_size = 78
        icon_gap = 44
        icon_y = center_y + 52

        self.btn_retry = pygame.Rect(center_x - icon_size // 2 - icon_size - icon_gap, icon_y, icon_size, icon_size)
        self.btn_pregame = pygame.Rect(center_x - icon_size // 2, icon_y, icon_size, icon_size)
        self.btn_menu = pygame.Rect(center_x + icon_size // 2 + icon_gap, icon_y, icon_size, icon_size)

        self.icon_replay = self._load_icon_asset(["replay.jpg"], icon_size)
        self.icon_pilih_lagu = self._load_icon_asset(["pilih_lagu.jpg"], icon_size)
        self.icon_home = self._load_icon_asset(["home.jpg"], icon_size)

        # Tombol pada overlay Pause Menu
=======
        # Koordinat kontrol layar RESULTS (tombol MAIN MENU & CHOOSE TRACK dibuat sama persis ukurannya)
        self.btn_res_back = self._rrect(48, 30, 48, 48)
        self.btn_menu = self._rrect(80, 648, 290, 64)
        self.btn_pregame = self._rrect(394, 648, 290, 64)
        self.btn_retry = self._rrect(720, 664, 646, 104)

        # Area klik tombol Pause Menu
        center_x, center_y = self.width // 2, self.height // 2
>>>>>>> Stashed changes
        btn_w, btn_h = 250, 46
        self.btn_resume = pygame.Rect(center_x - btn_w // 2, center_y - 45, btn_w, btn_h)
        self.btn_pause_settings = pygame.Rect(center_x - btn_w // 2, center_y + 15, btn_w, btn_h)
        self.btn_pause_menu = pygame.Rect(center_x - btn_w // 2, center_y + 75, btn_w, btn_h)

<<<<<<< Updated upstream
    def _load_icon_asset(self, filenames, size):
        """Memuat aset ikon tombol dan menghapus warna latar belakang netralnya (flood-fill)."""
        search_dirs = [
            self.root_dir / "asset",
            self.root_dir / "assets",
            self.root_dir / "assets" / "images",
            self.root_dir / "public" / "assets" / "python",
            self.root_dir,
            Path("."),
        ]
        for folder in search_dirs:
            for fname in filenames:
                img_path = folder / fname
                if img_path.exists():
                    raw = pygame.image.load(str(img_path)).convert_alpha()
                    w, h = raw.get_size()

                    # Hapus latar belakang putih/abu-abu dari 4 sudut gambar menggunakan BFS
                    visited = [[False] * w for _ in range(h)]
                    queue = deque()
                    for sx, sy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
                        visited[sy][sx] = True
                        queue.append((sx, sy))

                    while queue:
                        x, y = queue.popleft()
                        r, g, b, _ = raw.get_at((x, y))
                        is_neutral_bg = (max(r, g, b) - min(r, g, b) < 22) and (min(r, g, b) > 95)
                        if is_neutral_bg:
                            raw.set_at((x, y), (r, g, b, 0))
                            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                                if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                                    visited[ny][nx] = True
                                    queue.append((nx, ny))

                    # Potong area transparan berlebih di pinggir ikon
                    min_x, min_y = w, h
                    max_x, max_y = 0, 0
                    found = False
                    for y in range(h):
                        for x in range(w):
                            if raw.get_at((x, y))[3] > 20:
                                min_x = min(min_x, x)
                                max_x = max(max_x, x)
                                min_y = min(min_y, y)
                                max_y = max(max_y, y)
                                found = True

                    if found and max_x > min_x and max_y > min_y:
                        crop_rect = pygame.Rect(min_x, min_y, max_x - min_x + 1, max_y - min_y + 1).clip(raw.get_rect())
                        cropped = raw.subsurface(crop_rect).copy()
                    else:
                        cropped = raw

                    cw, ch = cropped.get_size()
                    scale_ratio = min(size / max(1, cw), size / max(1, ch))
                    new_w = max(1, int(round(cw * scale_ratio)))
                    new_h = max(1, int(round(ch * scale_ratio)))
                    scaled = pygame.transform.smoothscale(cropped, (new_w, new_h))

                    final_surf = pygame.Surface((size, size), pygame.SRCALPHA)
                    final_surf.blit(scaled, ((size - new_w) // 2, (size - new_h) // 2))
                    return final_surf

        return None
=======
    def _rx(self, x: float) -> int:
        return int(round(x * self._sx))

    def _ry(self, y: float) -> int:
        return int(round(y * self._sy))

    def _rrect(self, x: float, y: float, w: float, h: float) -> pygame.Rect:
        return pygame.Rect(self._rx(x), self._ry(y), self._rx(w), self._ry(h))

    def _build_result_landscape(self):
        """Membangun latar belakang RESULTS sesuai warna #050a1a + overlay (4, 6, 18, 199)."""
        landscape = pygame.Surface((self.width, self.height))
        landscape.fill(RES_BG)

        bg_img = None
        for fname in ("bgPregame_2.jpg", "bgPregame_2.jpeg", "bgPregame_2.png", "8da2e.png"):
            for folder in (
                self.root_dir / "asset",
                self.root_dir / "assets",
                self.root_dir / "assets" / "images",
                self.root_dir / "public" / "assets",
                self.root_dir,
                Path("asset"),
                Path("."),
            ):
                p = folder / fname
                if p.exists():
                    bg_img = pygame.image.load(str(p)).convert()
                    break
            if bg_img is not None:
                break

        if bg_img is not None:
            factor = max(self.width / bg_img.get_width(), self.height / bg_img.get_height())
            new_size = (max(1, int(round(bg_img.get_width() * factor))), max(1, int(round(bg_img.get_height() * factor))))
            scaled = pygame.transform.smoothscale(bg_img, new_size)
            landscape.blit(scaled, scaled.get_rect(center=(self.width // 2, self.height // 2)))

        shade = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        shade.fill((4, 6, 18, 199))
        landscape.blit(shade, (0, 0))
        return landscape

    @property
    def score(self) -> int:
        return self.__score

    @property
    def lives(self) -> int:
        return self.__lives

    @property
    def music_volume(self) -> float:
        return self.__music_volume

    @music_volume.setter
    def music_volume(self, value: float):
        self.__music_volume = max(0.0, min(1.0, float(value)))

    @property
    def audio_offset_ms(self) -> int:
        return self.__audio_offset_ms

    @audio_offset_ms.setter
    def audio_offset_ms(self, value: int):
        self.__audio_offset_ms = max(-500, min(500, int(value)))
>>>>>>> Stashed changes

    def start_song(self, song_id):
        """Mereset seluruh skor/nyawa dan memulai sesi permainan baru dengan lagu terpilih."""
        musicConfig.stop_music()
        self.selected_song_id = song_id
        self.song_title = musicConfig.PLAYLIST.get(song_id, {}).get("title", song_id)
        self.beatmap = musicConfig.load_beatmap(song_id)
        self.total_notes = len(self.beatmap)
        self.tiles = []
        self.score = 0
        self.hits = 0
        self.combo = 0
        self.max_combo = 0
        self.accuracy = 0.0
        self.lives = self.max_lives
        self.game_over = False
        self.song_finished = False
        self.music_started = False
        self.paused = False
        self.pause_start_ticks = 0
        self.resume_countdown_active = False
        self.resume_countdown_start_ticks = 0
        self.start_ticks = pygame.time.get_ticks()
        self.music_play_ticks = 0
        self.countdown_value = 3

    def pause_game(self):
        """Menjeda jalannya permainan dan musik."""
        if not self.paused and not (self.game_over or self.song_finished):
            if self.resume_countdown_active:
                self.resume_countdown_active = False
                self.countdown_value = 0
                self.paused = True
                return

            self.paused = True
            self.pause_start_ticks = pygame.time.get_ticks()
            if self.music_started:
                pygame.mixer.music.pause()

    def resume_game(self):
        """Mengaktifkan hitung mundur 3 detik sebelum melanjutkan permainan."""
        if self.paused:
            self.paused = False
            self.resume_countdown_active = True
            self.resume_countdown_start_ticks = pygame.time.get_ticks()
            self.countdown_value = 3

    def handle_event(self, event):
        """Menangani input tombol Pause, Restart (R), kalibrasi offset ([ / ]), dan menu After-Game."""
        is_after_game = self.game_over or self.song_finished

        if is_after_game:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_retry.collidepoint(event.pos):
                    if self.selected_song_id:
                        self.start_song(self.selected_song_id)
                elif self.btn_pregame.collidepoint(event.pos):
                    musicConfig.stop_music()
                    return "PRE_GAME"
                elif self.btn_menu.collidepoint(event.pos) or self.btn_res_back.collidepoint(event.pos):
                    musicConfig.stop_music()
                    return "MAIN_MENU"
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE) and self.selected_song_id:
                    self.start_song(self.selected_song_id)
                elif event.key == pygame.K_ESCAPE:
                    musicConfig.stop_music()
                    return "PRE_GAME"
            return None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.paused:
                    self.resume_game()
                else:
                    self.pause_game()
                return None
            elif event.key == pygame.K_r and self.selected_song_id:
                self.start_song(self.selected_song_id)
            elif event.key == pygame.K_LEFTBRACKET:
                self.audio_offset_ms -= 10
            elif event.key == pygame.K_RIGHTBRACKET:
                self.audio_offset_ms += 10

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.paused:
                if self.btn_resume.collidepoint(event.pos):
                    self.resume_game()
                elif self.btn_pause_settings.collidepoint(event.pos):
                    return "SETTINGS"
                elif self.btn_pause_menu.collidepoint(event.pos):
                    musicConfig.stop_music()
                    self.paused = False
                    self.resume_countdown_active = False
                    return "MAIN_MENU"
                return None

            if self.btn_pause_hud.collidepoint(event.pos):
                self.pause_game()
                return None

        return None

    def update(self, hand_detected=False, finger_x=0, finger_y=0):
        """Memperbarui timer, memunculkan tile sesuai beatmap, serta mengecek sentuhan jari dan nyawa."""
        if self.paused or self.game_over or self.song_finished:
            return

        # Hitung mundur saat melanjutkan permainan dari kondisi Pause
        if self.resume_countdown_active:
            resume_elapsed = pygame.time.get_ticks() - self.resume_countdown_start_ticks
            if resume_elapsed < COUNTDOWN_MS:
                remaining_ms = COUNTDOWN_MS - resume_elapsed
                self.countdown_value = (remaining_ms // 1000) + 1
                return
            else:
                now = pygame.time.get_ticks()
                total_paused_duration = now - self.pause_start_ticks
                self.start_ticks += total_paused_duration
                if self.music_started:
                    self.music_play_ticks += total_paused_duration
                    pygame.mixer.music.unpause()
                self.resume_countdown_active = False
                self.countdown_value = 0

        elapsed_ms = pygame.time.get_ticks() - self.start_ticks

        # Hitung mundur 3 detik di awal permainan
        if elapsed_ms < COUNTDOWN_MS:
            remaining_ms = COUNTDOWN_MS - elapsed_ms
            self.countdown_value = (remaining_ms // 1000) + 1
            return
        else:
            self.countdown_value = 0

        # Sinkronisasi waktu lagu dengan kemunculan tile
        if not self.music_started:
            song_time_ms = (elapsed_ms - COUNTDOWN_MS) - self.lead_time_ms
            if song_time_ms >= 0:
                musicConfig.start_music(self.selected_song_id, volume=self.music_volume)
                self.music_started = True
                self.music_play_ticks = pygame.time.get_ticks()
        else:
            pos_ms = musicConfig.get_music_pos_ms()
            raw_ms = pos_ms if pos_ms >= 0 else (pygame.time.get_ticks() - self.music_play_ticks)
            song_time_ms = raw_ms - self.audio_offset_ms

        # Memunculkan objek Tile baru saat waktunya tiba di beatmap
        for note in self.beatmap:
            if not note["spawned"] and song_time_ms >= note["time_ms"] - self.lead_time_ms:
                self.tiles.append(
                    Tile(
                        note["column"],
                        note["time_ms"],
                        self.game_area_x,
                        self.column_width,
                        self.tile_width,
                        self.tile_height,
                        self.hit_line_y,
                    )
                )
                note["spawned"] = True

        # Cek apakah lagu sudah habis dan semua tile sudah selesai
        if self.music_started and not pygame.mixer.music.get_busy() and len(self.tiles) == 0:
            self.song_finished = True
            return

        # Perbarui posisi setiap tile dan deteksi tabrakan dengan koordinat jari telunjuk
        for tile in self.tiles[:]:
            tile.sync_position(song_time_ms)
            tile_rect = pygame.Rect(tile.x, tile.y, tile.width, tile.height)

            # Jika jari telunjuk menyentuh tile -> skor bertambah
            if hand_detected and tile_rect.collidepoint(finger_x, finger_y):
                self.tiles.remove(tile)
                self.score += 1
                self.hits += 1
                self.combo += 1
                self.max_combo = max(self.max_combo, self.combo)
                if self.total_notes > 0:
                    self.accuracy = (self.hits / self.total_notes) * 100
                continue

            # Jika tile terlewat melewati batas bawah layar, nyawa berkurang 1
            if tile.y > self.height:
                self.tiles.remove(tile)
                self.combo = 0
                self.lives -= 1
                if self.lives <= 0:
                    self.lives = 0
                    self.game_over = True
                    musicConfig.stop_music()
                    break

    def _draw_pause_icon(self, surface):
        """Menggambar ikon pause '||' di panel kiri atas."""
        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.btn_pause_hud.collidepoint(mouse_pos)
        icon_color = CYAN_GLOW if is_hover else WHITE

        bar_w = max(8, int(self.btn_pause_hud.width * 0.24))
        bar_h = max(26, int(self.btn_pause_hud.height * 0.72))
        gap = max(8, int(self.btn_pause_hud.width * 0.22))

        total_w = bar_w * 2 + gap
        start_x = self.btn_pause_hud.centerx - total_w // 2
        start_y = self.btn_pause_hud.centery - bar_h // 2

        pygame.draw.rect(surface, icon_color, (start_x, start_y, bar_w, bar_h), border_radius=4)
        pygame.draw.rect(surface, icon_color, (start_x + bar_w + gap, start_y, bar_w, bar_h), border_radius=4)

    def _draw_countdown(self, surface):
        """Menggambar teks hitung mundur 3-2-1 di tengah jalur permainan."""
        center_x = self.game_area_x + self.game_area_w // 2
        center_y = self.height // 2

        count_surf = self.font_countdown.render(str(self.countdown_value), True, WHITE)
        count_x = center_x - count_surf.get_width() // 2
        count_y = center_y - count_surf.get_height() // 2

        sub_text = "Lanjut dalam..." if self.resume_countdown_active else "Bersiap..."
        ready_surf = self.font_result_sub.render(sub_text, True, WHITE)
        ready_x = center_x - ready_surf.get_width() // 2
        ready_y = count_y - ready_surf.get_height() - 16

        surface.blit(ready_surf, (ready_x, ready_y))
        surface.blit(count_surf, (count_x, count_y))

    def _draw_pause_menu(self, surface):
        """Menggambar dialog menu Pause menggunakan overlay warisan dari LayarDasar."""
        self.gambar_overlay_gelap(surface, alpha=210, color=(10, 16, 26))

        card_w, card_h = 360, 300
        card_rect = pygame.Rect((self.width - card_w) // 2, (self.height - card_h) // 2, card_w, card_h)
        pygame.draw.rect(surface, (20, 32, 48), card_rect, border_radius=16)
        pygame.draw.rect(surface, CYAN_BORDER, card_rect, width=3, border_radius=16)

        title_surf = self.font_result_title.render("PAUSED", True, WHITE)
        surface.blit(title_surf, (card_rect.centerx - title_surf.get_width() // 2, card_rect.y + 26))

        mouse_pos = pygame.mouse.get_pos()
        buttons = [
            (self.btn_resume, "RESUME", (0, 175, 90), (20, 205, 110)),
            (self.btn_pause_settings, "SETTINGS", (0, 140, 205), (20, 170, 235)),
            (self.btn_pause_menu, "EXIT TO MENU", (165, 50, 60), (205, 65, 75)),
        ]

        for rect, label, col, hover_col in buttons:
            draw_col = hover_col if rect.collidepoint(mouse_pos) else col
            pygame.draw.rect(surface, draw_col, rect, border_radius=10)
            pygame.draw.rect(surface, WHITE, rect, width=2, border_radius=10)
            txt = self.font_btn.render(label, True, WHITE)
            surface.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

    def _draw_after_game(self, surface):
<<<<<<< Updated upstream
        """Menggambar kartu hasil akhir (TRACK COMPLETE / GAME OVER) beserta 3 ikon aksi."""
        self.gambar_overlay_gelap(surface, alpha=235, color=(5, 10, 26))

        card_w, card_h = 460, 325
        card_rect = pygame.Rect((self.width - card_w) // 2, (self.height - card_h) // 2, card_w, card_h)
        pygame.draw.rect(surface, (20, 32, 48), card_rect, border_radius=16)

        if self.song_finished:
            border_col = GREEN
            status_text = "TRACK COMPLETE!"
        else:
            border_col = RED
            status_text = "GAME OVER"

        pygame.draw.rect(surface, border_col, card_rect, width=3, border_radius=16)

        title_surf = self.font_result_title.render(status_text, True, border_col)
        song_surf = self.font_result_sub.render(self.song_title, True, GRAY)
        surface.blit(title_surf, (card_rect.centerx - title_surf.get_width() // 2, card_rect.y + 26))
        surface.blit(song_surf, (card_rect.centerx - song_surf.get_width() // 2, card_rect.y + 80))

        accuracy = int((self.score / self.total_notes) * 100) if self.total_notes > 0 else 0
        score_surf = self.font_result_sub.render(f"Score : {self.score} / {self.total_notes} Tiles", True, WHITE)
        acc_surf = self.font_result_sub.render(f"Accuracy : {accuracy}%", True, CYAN_GLOW)
        surface.blit(score_surf, (card_rect.centerx - score_surf.get_width() // 2, card_rect.y + 126))
        surface.blit(acc_surf, (card_rect.centerx - acc_surf.get_width() // 2, card_rect.y + 160))

        mouse_pos = pygame.mouse.get_pos()
        icon_buttons = [
            (self.btn_retry, self.icon_replay),
            (self.btn_pregame, self.icon_pilih_lagu),
            (self.btn_menu, self.icon_home),
        ]

        for rect, icon_surf in icon_buttons:
            is_hover = rect.collidepoint(mouse_pos)
            scale_bonus = 6 if is_hover else 0
            draw_w = rect.width + scale_bonus
            draw_h = rect.height + scale_bonus
            draw_x = rect.centerx - draw_w // 2
            draw_y = rect.centery - draw_h // 2

            if icon_surf is not None:
                img_to_draw = (
                    pygame.transform.smoothscale(icon_surf, (draw_w, draw_h))
                    if is_hover
                    else icon_surf
                )
                surface.blit(img_to_draw, (draw_x, draw_y))
            else:
                pygame.draw.circle(surface, CYAN_BORDER, rect.center, draw_w // 2)
=======
        """Tampilan RESULTS (font Arial, SONG FINISHED saat menang, PLEASE TRY AGAIN saat kalah)."""
        surface.blit(self.result_bg_surface, (0, 0))
        mouse_pos = pygame.mouse.get_pos()

        # 1. Bilah atas (kiri atas: tombol bulat '<' + RESULTS, kanan atas: YoNDtileS)
        top_strip_h = self._ry(73)
        pygame.draw.rect(surface, (8, 12, 22), (0, 0, self.width, top_strip_h))
        pygame.draw.line(surface, RES_BORDER, (0, top_strip_h), (self.width, top_strip_h), 1)

        poly_top = [
            (0, 0),
            (self._rx(834), 0),
            (self._rx(655), self._ry(109)),
            (0, self._ry(109)),
        ]
        pygame.draw.polygon(surface, (4, 6, 12), poly_top)
        pygame.draw.lines(surface, RES_BORDER, False, poly_top[1:], 2)

        back_hover = self.btn_res_back.collidepoint(mouse_pos)
        cx, cy = self.btn_res_back.center
        radius = self.btn_res_back.width // 2
        pygame.draw.circle(surface, RES_CYAN if back_hover else RES_WHITE, (cx, cy), radius)
        arm = int(radius * 0.36)
        pygame.draw.lines(
            surface,
            (4, 6, 12),
            False,
            [(cx + arm // 2, cy - arm), (cx - arm // 2 - 2, cy), (cx + arm // 2, cy + arm)],
            max(3, radius // 6),
        )
        if back_hover:
            pygame.draw.rect(surface, RES_CYAN, self.btn_res_back.inflate(6, 6), 2)

        res_title = self.font_res_26.render("RESULTS", True, RES_WHITE)
        surface.blit(res_title, (self._rx(120), self._ry(38)))

        brand_surf = self.font_res_24.render("YoNDtileS", True, RES_MUTED)
        surface.blit(brand_surf, brand_surf.get_rect(topright=(self._rx(1318), self._ry(40))))

        # 2. Header Atas: Judul Lagu di baris atas, status besar ("GAME OVER!" / "TRACK COMPLETE!") di bawahnya
        acc_pct = (self.hits / self.total_notes) * 100.0 if self.total_notes > 0 else 0.0
        song_display = (self.song_title or "NAMA LAGU").upper()
        song_surf = self.font_res_18.render(song_display, True, RES_MUTED)
        surface.blit(song_surf, (self._rx(80), self._ry(125)))

        status_text = "TRACK COMPLETE!" if self.song_finished else "GAME OVER!"
        status_surf = self.font_res_64.render(status_text, True, RES_WHITE)
        surface.blit(status_surf, (self._rx(80), self._ry(155)))

        pygame.draw.line(surface, RES_BORDER, (self._rx(80), self._ry(248)), (self._rx(1286), self._ry(248)), 1)

        # 3. Kotak FINAL SCORE: Rect(80, 269, 548, 300)
        panel = self._rrect(80, 269, 548, 300)
        pygame.draw.rect(surface, RES_PANEL_BG, panel)
        pygame.draw.rect(surface, RES_BORDER, panel, 1)

        lbl_final = self.font_res_18.render("FINAL SCORE", True, RES_MUTED)
        surface.blit(lbl_final, (self._rx(112), self._ry(295)))

        score_surf = self.font_res_112.render(f"{self.__score:04d}", True, RES_WHITE)
        surface.blit(score_surf, (self._rx(107), self._ry(329)))

        pygame.draw.line(surface, RES_CYAN, (self._rx(112), self._ry(466)), (self._rx(596), self._ry(466)), 2)

        # "SONG FINISHED" saat menang, "PLEASE TRY AGAIN" saat Game Over
        bottom_status_text = "SONG FINISHED" if self.song_finished else "PLEASE TRY AGAIN"
        cleared_surf = self.font_res_25.render(bottom_status_text, True, RES_WHITE)
        surface.blit(cleared_surf, (self._rx(112), self._ry(492)))

        # 4. Panel PERFORMANCE di kanan
        perf_lbl = self.font_res_18.render("PERFORMANCE", True, RES_MUTED)
        surface.blit(perf_lbl, (self._rx(668), self._ry(269)))

        for rx_pos, value_str, sub_lbl in (
            (668, f"{acc_pct:.1f}%", "ACCURACY"),
            (992, str(self.max_combo), "MAX COMBO"),
        ):
            val_surf = self.font_res_44.render(value_str, True, RES_WHITE)
            lbl_surf = self.font_res_18.render(sub_lbl, True, RES_MUTED)
            surface.blit(val_surf, (self._rx(rx_pos), self._ry(303)))
            surface.blit(lbl_surf, (self._rx(rx_pos), self._ry(361)))

        pygame.draw.line(surface, RES_BORDER, (self._rx(668), self._ry(400)), (self._rx(1286), self._ry(400)), 1)

        # 5. Kontrol Bawah: MAIN MENU & CHOOSE TRACK (sama besar dan rata tengah)
        for rect, label in (
            (self.btn_menu, "MAIN MENU"),
            (self.btn_pregame, "CHOOSE TRACK"),
        ):
            is_hover = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, RES_BTN_BG, rect)
            pygame.draw.rect(surface, RES_BORDER, rect, 1)
            txt_surf = self.font_res_23.render(label, True, RES_WHITE)
            surface.blit(txt_surf, txt_surf.get_rect(center=rect.center))
            if is_hover:
                pygame.draw.rect(surface, RES_CYAN, rect.inflate(6, 6), 2)

        # 6. Panel & Tombol PLAY AGAIN >> bersudut miring di kanan bawah
        pa_hover = self.btn_retry.collidepoint(mouse_pos)
        outer_pts = [
            (self._rx(815), self._ry(655)),
            (self.width, self._ry(655)),
            (self.width, self.height),
            (self._rx(649), self.height),
        ]
        pygame.draw.lines(surface, RES_BORDER, False, [outer_pts[3], outer_pts[0], outer_pts[1]], 1)

        inner_pts = [
            (self._rx(849), self._ry(664)),
            (self.width, self._ry(664)),
            (self.width, self.height),
            (self._rx(685), self.height),
        ]
        pygame.draw.polygon(surface, RES_BTN_BG if pa_hover else (4, 6, 12), inner_pts)
        pygame.draw.lines(surface, RES_CYAN if pa_hover else RES_BORDER, False, [inner_pts[3], inner_pts[0], inner_pts[1]], 2)

        pa_col = RES_CYAN if pa_hover else RES_WHITE
        pa_surf = self.font_res_34.render("PLAY AGAIN", True, pa_col)
        pa_cy = self._ry(718)
        pa_center = (self._rx(1055), pa_cy)
        surface.blit(pa_surf, pa_surf.get_rect(center=pa_center))

        ax = self._rx(1235)
        for offset in (0, self._rx(13)):
            pygame.draw.lines(
                surface,
                pa_col,
                False,
                [(ax + offset, pa_cy - self._ry(11)), (ax + offset + self._rx(10), pa_cy), (ax + offset, pa_cy + self._ry(11))],
                3,
            )
>>>>>>> Stashed changes

    def draw(self, surface, hand_detected=False, finger_x=0, finger_y=0, webcam_surface=None):
        """Merender seluruh elemen visual gameplay: jalur piano, tiles, kursor jari, skor, nyawa, dan webcam."""
        surface.blit(self.bg_surface, (0, 0))

        # Overlay panel samping kiri dan kanan
        side_overlay = pygame.Surface((self.side_panel_w, self.height), pygame.SRCALPHA)
        side_overlay.fill(SIDE_OVERLAY)
        surface.blit(side_overlay, (0, 0))
        surface.blit(side_overlay, (self.width - self.side_panel_w, 0))

        # Area 4 jalur permainan di tengah
        lane_bg = pygame.Surface((self.game_area_w, self.height), pygame.SRCALPHA)
        lane_bg.fill(LANE_OVERLAY)
        surface.blit(lane_bg, (self.game_area_x, 0))

        divider_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for i in range(5):
            x = self.game_area_x + i * self.column_width
            pygame.draw.line(divider_surf, LANE_DIVIDER, (x, 0), (x, self.height), 1)
        surface.blit(divider_surf, (0, 0))

        # Render seluruh balok tile yang sedang aktif
        for tile in self.tiles:
            tile.draw(surface)

        if self.countdown_value > 0:
            self._draw_countdown(surface)

        # Render indikator titik posisi jari telunjuk pemain
        if hand_detected:
            pygame.draw.circle(surface, CYAN_GLOW, (finger_x, finger_y), 16, width=3)
            pygame.draw.circle(surface, RED, (finger_x, finger_y), 8)

        self._draw_pause_icon(surface)

        # Render skor di panel kanan atas
        right_panel_cx = self.width - self.side_panel_w // 2
        score_label = self.font_score_label.render("SCORE", True, WHITE)
        score_text = self.font_score_val.render(f"{self.score:04d}", True, WHITE)

        surface.blit(score_label, (right_panel_cx - score_label.get_width() // 2, int(self.height * 0.085)))
        surface.blit(score_text, (right_panel_cx - score_text.get_width() // 2, int(self.height * 0.19)))

        # Render indikator bar nyawa (Lives)
        lives_y = int(self.height * 0.31)
        lives_label = self.font_lives.render(f"Nyawa: {self.lives}/{self.max_lives}", True, WHITE)
        surface.blit(lives_label, (right_panel_cx - lives_label.get_width() // 2, lives_y))

        pip_gap = 8
        pip_w = max(18, int((self.side_panel_w * 0.72 - (pip_gap * (self.max_lives - 1))) / self.max_lives))
        pip_h = 12
        total_pips_w = (pip_w * self.max_lives) + (pip_gap * (self.max_lives - 1))
        start_pip_x = right_panel_cx - total_pips_w // 2
        pip_y = lives_y + lives_label.get_height() + 8

        for i in range(self.max_lives):
            pip_rect = pygame.Rect(start_pip_x + i * (pip_w + pip_gap), pip_y, pip_w, pip_h)
            if i < self.lives:
                pip_col = GREEN if self.lives > 2 else RED
                pygame.draw.rect(surface, pip_col, pip_rect, border_radius=3)
            else:
                pygame.draw.rect(surface, (45, 55, 70), pip_rect, border_radius=3)
            pygame.draw.rect(surface, WHITE, pip_rect, width=1, border_radius=3)

        # Render kotak video kamera (Webcam) di kanan bawah
        if webcam_surface is not None:
            cam_scaled = pygame.transform.scale(webcam_surface, (self.webcam_rect.width, self.webcam_rect.height))
            surface.blit(cam_scaled, self.webcam_rect.topleft)
            pygame.draw.rect(surface, CYAN_BORDER, self.webcam_rect, width=2)
        else:
            pygame.draw.rect(surface, WEBCAM_BOX_BG, self.webcam_rect)
            cam_txt = self.font_webcam.render("WEBCAM", True, WEBCAM_TEXT_COL)
            surface.blit(
                cam_txt,
                (
                    self.webcam_rect.centerx - cam_txt.get_width() // 2,
                    self.webcam_rect.centery - cam_txt.get_height() // 2,
                ),
            )

        # Garis bingkai luar layar
        pygame.draw.rect(surface, CYAN_BORDER, (0, 0, self.width, self.height), width=3)

        # Tampilkan overlay selesai permainan atau menu jeda jika aktif
        if self.game_over or self.song_finished:
            self._draw_after_game(surface)
        elif self.paused:
            self._draw_pause_menu(surface)