from collections import deque
from pathlib import Path
import sys
import pygame

# Tambahkan root proyek ke sys.path agar 'import core.musicConfig' selalu ditemukan
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import core.musicConfig as musicConfig  # pyright: ignore[reportMissingImports]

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

PIXELS_PER_MS = 0.45
COUNTDOWN_MS = 3000  # Timer 3 detik sebelum mulai / lanjut


class Tile:
    def __init__(self, column, target_ms, lane_x, column_width, tile_width, tile_height, hit_line_y):
        self.column = column
        self.target_ms = target_ms
        self.x = lane_x + column * column_width + (column_width - tile_width) // 2
        self.y = -tile_height
        self.width = tile_width
        self.height = tile_height
        self.hit_line_y = hit_line_y

    def sync_position(self, song_time_ms):
        time_diff = self.target_ms - song_time_ms
        self.y = int(self.hit_line_y - (self.height / 2) - (time_diff * PIXELS_PER_MS))

    def draw(self, surface):
        tile_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surface, BLACK, tile_rect, border_radius=4)
        pygame.draw.rect(surface, CYAN_GLOW, tile_rect, width=2, border_radius=4)


class GameplayScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height
        self.audio_offset_ms = 0
        self.music_volume = 0.8

        # --- Konfigurasi Tampilan RESULTS (After-Game) ---
        self.res_bg = "#050a1a"
        self.res_panel = "#0b1629"
        self.res_btn_bg = "#081326"
        self.res_white = "#ffffff"
        self.res_muted = "#bac9e0"
        self.res_cyan = "#77e4f0"
        self.res_border = "#435570"

        self.font_res_display = lambda sz: pygame.font.SysFont(["Goldman", "DejaVu Sans"], sz)
        self.font_res_mono = lambda sz: pygame.font.SysFont(["JetBrains Mono", "DejaVu Sans Mono"], sz)

        # Tombol navigasi layar RESULTS (skala 1000x600)
        self.btn_res_back = pygame.Rect(35, 22, 38, 38)
        self.btn_res_menu = pygame.Rect(58, 505, 195, 50)
        self.btn_res_tracks = pygame.Rect(270, 505, 245, 50)
        self.btn_res_replay = pygame.Rect(620, 505, 322, 50)

        # Variabel statistik tambahan (pastikan di-reset ke 0 di fungsi reset/start)
        self.song_title = "NAMA LAGU"
        self.max_combo = 0
        self.accuracy = 0.0

        # Proporsi layout sesuai desain: Panel Kiri (22%) | 4 Kolom Game (56%) | Panel Kanan (22%)
        self.side_panel_w = int(round(self.width * 0.22))
        self.game_area_x = self.side_panel_w
        self.game_area_w = self.width - (self.side_panel_w * 2)
        self.column_width = self.game_area_w // 4

        self.tile_width = self.column_width - 8
        self.tile_height = int(round(self.height * 0.21))
        self.hit_line_y = 0
        self.lead_time_ms = int((self.hit_line_y + self.tile_height / 2) / PIXELS_PER_MS)

        # Muat langsung gambar bgGameplay.jpg
        self.bg_surface = self._build_background()

        # Font bergaya bersih & monospace sesuai desain
        self.font_score_label = pygame.font.SysFont("consolas", max(26, int(self.height * 0.068)), bold=True)
        self.font_score_val = pygame.font.SysFont("consolas", max(32, int(self.height * 0.082)), bold=True)
        self.font_lives = pygame.font.SysFont("consolas", max(18, int(self.height * 0.036)), bold=True)
        self.font_webcam = pygame.font.SysFont("consolas", max(16, int(self.height * 0.032)), bold=True)
        self.font_countdown = pygame.font.SysFont("arial", 110, bold=True)
        self.font_result_title = pygame.font.SysFont("arial", 44, bold=True)
        self.font_result_sub = pygame.font.SysFont("arial", 22)
        self.font_btn = pygame.font.SysFont("arial", 20, bold=True)

        # State game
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

        # State Pause & Resume Countdown
        self.paused = False
        self.pause_start_ticks = 0
        self.resume_countdown_active = False
        self.resume_countdown_start_ticks = 0

        # Tombol ikon Pause "||" di pojok kiri atas
        pause_size = max(44, int(self.height * 0.085))
        self.btn_pause_hud = pygame.Rect(
            int(self.width * 0.022),
            int(self.height * 0.032),
            pause_size,
            pause_size,
        )

        # Kotak Webcam di panel kanan bawah
        cam_margin = int(self.side_panel_w * 0.07)
        cam_w = self.side_panel_w - (cam_margin * 2)
        cam_h = int(cam_w * 0.62)
        self.webcam_rect = pygame.Rect(
            self.width - self.side_panel_w + cam_margin,
            self.height - cam_h - int(self.height * 0.055),
            cam_w,
            cam_h,
        )

        # Tombol Ikon dari file aset asli (replay.jpg, pilih_musik.jpg, home.jpg) tanpa teks di bawahnya
        center_x = self.width // 2
        center_y = self.height // 2
        icon_size = 78
        icon_gap = 44
        icon_y = center_y + 52

        self.btn_retry = pygame.Rect(center_x - icon_size // 2 - icon_size - icon_gap, icon_y, icon_size, icon_size)
        self.btn_pregame = pygame.Rect(center_x - icon_size // 2, icon_y, icon_size, icon_size)
        self.btn_menu = pygame.Rect(center_x + icon_size // 2 + icon_gap, icon_y, icon_size, icon_size)

        self.icon_replay = self._load_icon_asset(["replay.jpg"], icon_size)
        self.icon_pilih_lagu = self._load_icon_asset(
            ["pilih_lagu.jpg"],
            icon_size,
        )
        self.icon_home = self._load_icon_asset(["home.jpg"], icon_size)

        # Tombol pada tampilan Pause Menu
        btn_w, btn_h = 250, 46
        self.btn_resume = pygame.Rect(center_x - btn_w // 2, center_y - 45, btn_w, btn_h)
        self.btn_pause_settings = pygame.Rect(center_x - btn_w // 2, center_y + 15, btn_w, btn_h)
        self.btn_pause_menu = pygame.Rect(center_x - btn_w // 2, center_y + 75, btn_w, btn_h)

    def _build_background(self):
        """Memuat gambar bgGameplay.jpg dari root proyek atau folder aset."""
        candidates = [
            ROOT_DIR / "bgGameplay.jpg",
            ROOT_DIR / "asset" / "bgGameplay.jpg",
            ROOT_DIR / "assets" / "bgGameplay.jpg",
            ROOT_DIR / "assets" / "images" / "bgGameplay.jpg",
            ROOT_DIR / "public" / "assets" / "python" / "bgGameplay.jpg",
            Path("bgGameplay.jpg"),
        ]
        for img_path in candidates:
            if img_path.exists():
                bg = pygame.image.load(str(img_path)).convert()
                return pygame.transform.smoothscale(bg, (self.width, self.height))

        surf = pygame.Surface((self.width, self.height))
        surf.fill((8, 22, 42))
        return surf

    def _load_icon_asset(self, filenames, size):
        """Memuat gambar ikon dari folder asset, menghapus background putih & abu-abu kotak-kotak, lalu ngepasin ukurannya."""
        search_dirs = [
            ROOT_DIR / "asset",
            ROOT_DIR / "assets",
            ROOT_DIR / "assets" / "images",
            ROOT_DIR / "public" / "assets" / "python",
            ROOT_DIR,
            Path("."),
        ]
        for folder in search_dirs:
            for fname in filenames:
                img_path = folder / fname
                if img_path.exists():
                    raw = pygame.image.load(str(img_path)).convert_alpha()
                    w, h = raw.get_size()

                    # Hapus background luar (baik putih maupun kotak-kotak abu-abu netral) dari 4 sudut
                    visited = [[False] * w for _ in range(h)]
                    queue = deque()
                    for sx, sy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
                        visited[sy][sx] = True
                        queue.append((sx, sy))

                    while queue:
                        x, y = queue.popleft()
                        r, g, b, _ = raw.get_at((x, y))
                        # Cek apakah warna netral (selisih R, G, B kecil = abu-abu / putih) dan tidak terlalu gelap
                        is_neutral_bg = (max(r, g, b) - min(r, g, b) < 22) and (min(r, g, b) > 95)
                        if is_neutral_bg:
                            raw.set_at((x, y), (r, g, b, 0))
                            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                                if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                                    visited[ny][nx] = True
                                    queue.append((nx, ny))

                    # Cari bounding box tepat di pinggir objek tombol yang tersisa
                    min_x, min_y = w, h
                    max_x, max_y = 0, 0
                    found = False
                    for y in range(h):
                        for x in range(w):
                            if raw.get_at((x, y))[3] > 20:
                                if x < min_x:
                                    min_x = x
                                if x > max_x:
                                    max_x = x
                                if y < min_y:
                                    min_y = y
                                if y > max_y:
                                    max_y = y
                                found = True

                    if found and max_x > min_x and max_y > min_y:
                        crop_rect = pygame.Rect(min_x, min_y, max_x - min_x + 1, max_y - min_y + 1).clip(raw.get_rect())
                        cropped = raw.subsurface(crop_rect).copy()
                    else:
                        cropped = raw

                    # Scale tepat memenuhi kotak 'size' agar besar tombol musik sama persis dengan tombol kiri & kanan
                    cw, ch = cropped.get_size()
                    scale_ratio = min(size / max(1, cw), size / max(1, ch))
                    new_w = max(1, int(round(cw * scale_ratio)))
                    new_h = max(1, int(round(ch * scale_ratio)))
                    scaled = pygame.transform.smoothscale(cropped, (new_w, new_h))

                    final_surf = pygame.Surface((size, size), pygame.SRCALPHA)
                    final_surf.blit(scaled, ((size - new_w) // 2, (size - new_h) // 2))
                    return final_surf

        return None

    def start_song(self, song_id):
        """Memulai atau me-restart lagu tertentu dengan timer hitung mundur 3 detik."""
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
        """Menjeda gameplay dan musik."""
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
        """Memulai countdown 3 detik sebelum melanjutkan gameplay dan musik."""
        if self.paused:
            self.paused = False
            self.resume_countdown_active = True
            self.resume_countdown_start_ticks = pygame.time.get_ticks()
            self.countdown_value = 3

    def handle_event(self, event):
        """Mengembalikan aksi navigasi ('SETTINGS', 'PRE_GAME', 'MAIN_MENU') atau None."""
        is_after_game = self.game_over or self.song_finished
        if self.game_over or self.song_finished:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_res_back.collidepoint(event.pos) or self.btn_res_menu.collidepoint(event.pos):
                    return "MAIN_MENU"
                elif self.btn_res_tracks.collidepoint(event.pos):
                    return "PRE_GAME"
                elif self.btn_res_replay.collidepoint(event.pos):
                    return "RESTART"
            return None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and not is_after_game:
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
            if self.paused and not is_after_game:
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

            if not is_after_game and self.btn_pause_hud.collidepoint(event.pos):
                self.pause_game()
                return None

            if is_after_game:
                if self.btn_retry.collidepoint(event.pos):
                    self.start_song(self.selected_song_id)
                elif self.btn_pregame.collidepoint(event.pos):
                    musicConfig.stop_music()
                    return "PRE_GAME"
                elif self.btn_menu.collidepoint(event.pos):
                    musicConfig.stop_music()
                    return "MAIN_MENU"

        return None

    def update(self, hand_detected, finger_x, finger_y):
        """Update timer 3 detik, posisi tile, skor, serta deteksi menang/kalah."""
        if self.paused or self.game_over or self.song_finished:
            return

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

        if elapsed_ms < COUNTDOWN_MS:
            remaining_ms = COUNTDOWN_MS - elapsed_ms
            self.countdown_value = (remaining_ms // 1000) + 1
            return
        else:
            self.countdown_value = 0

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

        if self.music_started and not pygame.mixer.music.get_busy() and len(self.tiles) == 0:
            self.song_finished = True
            return

        for tile in self.tiles[:]:
            tile.sync_position(song_time_ms)
            tile_rect = pygame.Rect(tile.x, tile.y, tile.width, tile.height)

            if hand_detected and tile_rect.collidepoint(finger_x, finger_y):
                self.tiles.remove(tile)
                self.score += 1
                self.hits += 1
                self.combo += 1
                self.max_combo = max(self.max_combo, self.combo)
                if self.total_notes > 0:
                    self.accuracy = (self.hits / self.total_notes) * 100
                continue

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
        """Menggambar ikon dua batang vertikal putih '||' di pojok kiri atas."""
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
        """Menampilkan angka hitung mundur 3-2-1 di tengah area permainan."""
        center_x = self.game_area_x + self.game_area_w // 2
        center_y = self.height // 2

        pygame.draw.circle(surface, (12, 22, 36), (center_x, center_y), 72)
        pygame.draw.circle(surface, CYAN_GLOW, (center_x, center_y), 72, width=4)

        count_surf = self.font_countdown.render(str(self.countdown_value), True, WHITE)
        surface.blit(
            count_surf,
            (center_x - count_surf.get_width() // 2, center_y - count_surf.get_height() // 2),
        )

        sub_text = "Lanjut dalam..." if self.resume_countdown_active else "Bersiap..."
        ready_surf = self.font_result_sub.render(sub_text, True, WHITE)
        surface.blit(ready_surf, (center_x - ready_surf.get_width() // 2, center_y + 88))

    def _draw_pause_menu(self, surface):
        """Tampilan overlay Pause saat gameplay dijeda."""
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((10, 16, 26, 210))
        surface.blit(overlay, (0, 0))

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
<<<<<<< HEAD
        """Tampilan After-Game (Results — Track Complete / Game Over) dengan gambar dari aset."""
=======
        """Tampilan layar RESULTS (After-Game) bergaya YoNDtileS."""
        # 1. Background gelap transparan menutupi area gameplay
>>>>>>> 51cb10372017f215f52d2300b27f4b545bfd3cfc
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((5, 10, 26, 235))
        surface.blit(overlay, (0, 0))

<<<<<<< HEAD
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
=======
        # Helper render teks
        def draw_text(value, pos, size, color=self.res_white, display=False, anchor="topleft"):
            font = self.font_res_display(size) if display else self.font_res_mono(size)
            img = font.render(str(value), True, color)
            surface.blit(img, img.get_rect(**{anchor: pos}))
>>>>>>> 51cb10372017f215f52d2300b27f4b545bfd3cfc

        # Render 3 gambar tombol dari folder asset tanpa teks label di bawahnya
        mouse_pos = pygame.mouse.get_pos()
<<<<<<< HEAD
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

        # Helper gambar tombol dengan efek hover CYAN
        def draw_btn(rect, label, size=18, border=self.res_border, color=self.res_white):
            if border:
                pygame.draw.rect(surface, self.res_btn_bg, rect)
                pygame.draw.rect(surface, border, rect, 1)
            if label:
                draw_text(label, rect.center, size, color, display=True, anchor="center")
            if rect.collidepoint(mouse_pos):
                pygame.draw.rect(surface, self.res_cyan, rect.inflate(6, 6), 2)

        # 2. Header / Top Bar
        draw_btn(self.btn_res_back, "<", size=20, border=None)
        draw_text("RESULTS", (88, 28), 22, display=True)
        # Posisi brand digeser agar tidak bertabrakan dengan webcam di pojok kanan atas
        draw_text("YoNDtileS", (790, 30), 20, self.res_muted, anchor="topright")

        # 3. Judul Lagu & Garis Pembatas
        draw_text("SESSION COMPLETE", (58, 95), 14, self.res_muted)
        draw_text(self.song_title.upper(), (58, 118), 46, display=True)
        pygame.draw.line(surface, self.res_border, (58, 185), (942, 185), 1)

        # 4. Panel Skor Kiri
        panel = pygame.Rect(58, 205, 410, 245)
        pygame.draw.rect(surface, self.res_panel, panel)
        pygame.draw.rect(surface, self.res_border, panel, 1)

        # Hitung akurasi & grade
        acc = getattr(self, "accuracy", 100.0 if self.song_finished else 0.0)
        combo = getattr(self, "max_combo", 0)
        status_text = "TRACK CLEARED" if (self.song_finished and acc >= 60) else "TRY AGAIN"
        grade = "A" if acc >= 90 else ("B" if acc >= 60 else "C")

        draw_text("FINAL SCORE", (82, 225), 14, self.res_muted)
        draw_text(self.score, (78, 250), 82)
        pygame.draw.line(surface, self.res_cyan, (82, 362), (444, 362), 2)
        draw_text(status_text, (82, 385), 20, display=True)
        draw_text(grade, (440, 376), 42, self.res_cyan, display=True, anchor="topright")

        # 5. Panel Performa Kanan
        draw_text("PERFORMANCE", (495, 205), 14, self.res_muted)
        stats = [
            (495, f"{acc:.1f}%", "ACCURACY"),
            (735, combo, "MAX COMBO"),
        ]
        for x, val, lbl in stats:
            draw_text(val, (x, 232), 34)
            draw_text(lbl, (x, 280), 14, self.res_muted)
        pygame.draw.line(surface, self.res_border, (495, 315), (942, 315), 1)

        # 6. Tombol Aksi Bawah
        draw_btn(self.btn_res_menu, "MAIN MENU", size=17, border=self.res_border, color=self.res_muted)
        draw_btn(self.btn_res_tracks, "CHOOSE TRACK", size=19, border=self.res_white, color=self.res_white)
        draw_btn(self.btn_res_replay, "PLAY AGAIN  >", size=24, border=None, color=self.res_white)
>>>>>>> 51cb10372017f215f52d2300b27f4b545bfd3cfc

    def draw(self, surface, hand_detected, finger_x, finger_y, webcam_surface=None):
        # Gambar latar belakang bgGameplay.jpg
        surface.blit(self.bg_surface, (0, 0))

        # Overlay gelap semi-transparan di panel kiri & kanan agar teks/ikon kontras
        side_overlay = pygame.Surface((self.side_panel_w, self.height), pygame.SRCALPHA)
        side_overlay.fill(SIDE_OVERLAY)
        surface.blit(side_overlay, (0, 0))
        surface.blit(side_overlay, (self.width - self.side_panel_w, 0))

        # Area tengah (4 jalur piano semi-transparan + garis pemisah vertikal tipis)
        lane_bg = pygame.Surface((self.game_area_w, self.height), pygame.SRCALPHA)
        lane_bg.fill(LANE_OVERLAY)
        surface.blit(lane_bg, (self.game_area_x, 0))

        divider_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for i in range(5):
            x = self.game_area_x + i * self.column_width
            pygame.draw.line(divider_surf, LANE_DIVIDER, (x, 0), (x, self.height), 1)
        surface.blit(divider_surf, (0, 0))

        # Gambar tiles yang jatuh
        for tile in self.tiles:
            tile.draw(surface)

        # Hitung mundur 3-2-1 jika masih dalam masa tunggu
        if self.countdown_value > 0:
            self._draw_countdown(surface)

        # Titik jari telunjuk
        if hand_detected:
            pygame.draw.circle(surface, CYAN_GLOW, (finger_x, finger_y), 16, width=3)
            pygame.draw.circle(surface, RED, (finger_x, finger_y), 8)

        # Ikon Pause di panel kiri atas
        self._draw_pause_icon(surface)

        # SCORE & angka skor di panel kanan atas
        right_panel_cx = self.width - self.side_panel_w // 2
        score_label = self.font_score_label.render("SCORE", True, WHITE)
        score_text = self.font_score_val.render(f"{self.score:04d}", True, WHITE)

        surface.blit(score_label, (right_panel_cx - score_label.get_width() // 2, int(self.height * 0.085)))
        surface.blit(score_text, (right_panel_cx - score_text.get_width() // 2, int(self.height * 0.19)))

        # Indikator Nyawa (LIVES) di bawah SCORE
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

        # Kotak WEBCAM di panel kanan bawah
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

        # Bingkai luar biru cyan mengelilingi layar
        pygame.draw.rect(surface, CYAN_BORDER, (0, 0, self.width, self.height), width=3)

        # Overlay After-Game atau Pause Menu
        if self.game_over or self.song_finished:
            self._draw_after_game(surface)
        elif self.paused:
            self._draw_pause_menu(surface)