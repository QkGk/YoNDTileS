from collections import deque
from pathlib import Path
import pygame
from screens.layar_dasar import LayarDasar
import core.musicConfig as musicConfig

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
COUNTDOWN_MS = 3000


# Class entitas balok nada (tile) yang mengatur posisi, hitbox, dan rendering
class Tile:
    """Kelas entitas balok nada (tile) dengan enkapsulasi koordinat & hitbox."""

    def __init__(self, column, target_ms, lane_x, column_width, tile_width, tile_height, hit_line_y):
        self._column = column
        self._target_ms = target_ms
        self._x = lane_x + column * column_width + (column_width - tile_width) // 2
        self._y = -tile_height
        self._width = tile_width
        self._height = tile_height
        self._hit_line_y = hit_line_y

    @property
    def y(self) -> int:
        return self._y

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self._x, self._y, self._width, self._height)

    # Menyinkronkan posisi vertikal (Y) tile berdasarkan waktu lagu agar pas dengan ketukan
    def sync_position(self, song_time_ms):
        time_diff = self._target_ms - song_time_ms
        self._y = int(self._hit_line_y - (self._height / 2) - (time_diff * PIXELS_PER_MS))

    # Menggambar balok nada beserta border glow-nya ke layar
    def draw(self, surface):
        tile_rect = self.rect
        pygame.draw.rect(surface, BLACK, tile_rect, border_radius=4)
        pygame.draw.rect(surface, CYAN_GLOW, tile_rect, width=2, border_radius=4)


# Class utama layar permainan untuk mekanik Piano Tiles, skor, nyawa, pause, dan HUD
class GameplayScreen(LayarDasar):
    """Child Class utama untuk mekanik permainan Piano Tiles, skor, nyawa, dan HUD."""

    # Inisialisasi layout area permainan, font, status game, dan aset tombol HUD
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)

        # Encapsulation: atribut konfigurasi & status inti bersifat private
        self.__audio_offset_ms = 0
        self.__music_volume = 0.8
        self.__score = 0
        self.__max_lives = 5
        self.__lives = 5

        self.side_panel_w = int(round(self.width * 0.22))
        self.game_area_x = self.side_panel_w
        self.game_area_w = self.width - (self.side_panel_w * 2)
        self.column_width = self.game_area_w // 4

        self.tile_width = self.column_width - 8
        self.tile_height = int(round(self.height * 0.21))
        self.hit_line_y = 0
        self.lead_time_ms = int((self.hit_line_y + self.tile_height / 2) / PIXELS_PER_MS)

        self.bg_surface = self.muat_background("bgGameplay.jpg", fallback_color=(8, 22, 42))

        self.font_score_label = pygame.font.SysFont("consolas", max(26, int(self.height * 0.068)), bold=True)
        self.font_score_val = pygame.font.SysFont("consolas", max(32, int(self.height * 0.082)), bold=True)
        self.font_lives = pygame.font.SysFont("consolas", max(18, int(self.height * 0.036)), bold=True)
        self.font_webcam = pygame.font.SysFont("consolas", max(16, int(self.height * 0.032)), bold=True)
        self.font_countdown = pygame.font.SysFont("arial", 110, bold=True)
        self.font_result_title = pygame.font.SysFont("arial", 44, bold=True)
        self.font_result_sub = pygame.font.SysFont("arial", 22)
        self.font_btn = pygame.font.SysFont("arial", 20, bold=True)

        self.selected_song_id = None
        self.song_title = ""
        self.tiles = []
        self.beatmap = []
        self.total_notes = 0
        self.hits = 0
        self.combo = 0
        self.max_combo = 0
        self.accuracy = 0.0
        self.game_over = False
        self.song_finished = False
        self.music_started = False
        self.start_ticks = 0
        self.music_play_ticks = 0
        self.countdown_value = 0

        self.paused = False
        self.pause_start_ticks = 0
        self.resume_countdown_active = False
        self.resume_countdown_start_ticks = 0

        pause_size = max(44, int(self.height * 0.085))
        self.btn_pause_hud = pygame.Rect(int(self.width * 0.022), int(self.height * 0.032), pause_size, pause_size)

        cam_margin = int(self.side_panel_w * 0.07)
        cam_w = self.side_panel_w - (cam_margin * 2)
        cam_h = int(cam_w * 0.62)
        self.webcam_rect = pygame.Rect(
            self.width - self.side_panel_w + cam_margin,
            self.height - cam_h - int(self.height * 0.055),
            cam_w,
            cam_h,
        )

        center_x, center_y = self.width // 2, self.height // 2
        icon_size, icon_gap, icon_y = 78, 44, center_y + 52
        self.btn_retry = pygame.Rect(center_x - icon_size // 2 - icon_size - icon_gap, icon_y, icon_size, icon_size)
        self.btn_pregame = pygame.Rect(center_x - icon_size // 2, icon_y, icon_size, icon_size)
        self.btn_menu = pygame.Rect(center_x + icon_size // 2 + icon_gap, icon_y, icon_size, icon_size)

        self.icon_replay = self._load_icon_asset(["replay.jpg"], icon_size)
        self.icon_pilih_lagu = self._load_icon_asset(["pilih_lagu.jpg"], icon_size)
        self.icon_home = self._load_icon_asset(["home.jpg"], icon_size)

        btn_w, btn_h = 250, 46
        self.btn_resume = pygame.Rect(center_x - btn_w // 2, center_y - 45, btn_w, btn_h)
        self.btn_pause_settings = pygame.Rect(center_x - btn_w // 2, center_y + 15, btn_w, btn_h)
        self.btn_pause_menu = pygame.Rect(center_x - btn_w // 2, center_y + 75, btn_w, btn_h)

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

    # Memuat ikon tombol, menghapus background polos (flood-fill), lalu melakukan crop & scaling
    def _load_icon_asset(self, filenames, size):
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
                    visited = [[False] * w for _ in range(h)]
                    queue = deque()
                    for sx, sy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
                        visited[sy][sx] = True
                        queue.append((sx, sy))

                    while queue:
                        x, y = queue.popleft()
                        r, g, b, _ = raw.get_at((x, y))
                        if (max(r, g, b) - min(r, g, b) < 22) and (min(r, g, b) > 95):
                            raw.set_at((x, y), (r, g, b, 0))
                            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                                if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                                    visited[ny][nx] = True
                                    queue.append((nx, ny))

                    min_x, min_y, max_x, max_y, found = w, h, 0, 0, False
                    for y in range(h):
                        for x in range(w):
                            if raw.get_at((x, y))[3] > 20:
                                min_x, max_x = min(min_x, x), max(max_x, x)
                                min_y, max_y = min(min_y, y), max(max_y, y)
                                found = True

                    if found and max_x > min_x and max_y > min_y:
                        crop_rect = pygame.Rect(min_x, min_y, max_x - min_x + 1, max_y - min_y + 1).clip(raw.get_rect())
                        cropped = raw.subsurface(crop_rect).copy()
                    else:
                        cropped = raw

                    cw, ch = cropped.get_size()
                    scale_ratio = min(size / max(1, cw), size / max(1, ch))
                    new_w, new_h = max(1, int(round(cw * scale_ratio))), max(1, int(round(ch * scale_ratio)))
                    scaled = pygame.transform.smoothscale(cropped, (new_w, new_h))

                    final_surf = pygame.Surface((size, size), pygame.SRCALPHA)
                    final_surf.blit(scaled, ((size - new_w) // 2, (size - new_h) // 2))
                    return final_surf
        return None

    # Mereset seluruh state permainan dan memuat beatmap lagu baru sebelum countdown dimulai
    def start_song(self, song_id):
        musicConfig.stop_music()
        self.selected_song_id = song_id
        self.song_title = musicConfig.PLAYLIST.get(song_id, {}).get("title", song_id)
        self.beatmap = musicConfig.load_beatmap(song_id)
        self.total_notes = len(self.beatmap)
        self.tiles = []
        self.__score = 0
        self.hits = 0
        self.combo = 0
        self.max_combo = 0
        self.accuracy = 0.0
        self.__lives = self.__max_lives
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

    # Menjeda permainan, mencatat waktu jeda, dan menghentikan musik sementara
    def pause_game(self):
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

    # Melanjutkan permainan dari status pause dengan memicu countdown 3 detik
    def resume_game(self):
        if self.paused:
            self.paused = False
            self.resume_countdown_active = True
            self.resume_countdown_start_ticks = pygame.time.get_ticks()
            self.countdown_value = 3

    # Menangani input mouse & keyboard (pause, retry, kalibrasi offset audio, dan navigasi menu)
    def handle_event(self, event):
        if self.game_over or self.song_finished:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_retry.collidepoint(event.pos) and self.selected_song_id:
                    self.start_song(self.selected_song_id)
                elif self.btn_pregame.collidepoint(event.pos):
                    musicConfig.stop_music()
                    return "PRE_GAME"
                elif self.btn_menu.collidepoint(event.pos):
                    musicConfig.stop_music()
                    return "MAIN_MENU"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r and self.selected_song_id:
                self.start_song(self.selected_song_id)
            return None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.resume_game() if self.paused else self.pause_game()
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

    # Loop logika utama: mengatur countdown, sinkronisasi musik, spawn tile, deteksi sentuhan jari, dan nyawa
    def update(self, hand_detected=False, finger_x=0, finger_y=0, **kwargs):
        if self.paused or self.game_over or self.song_finished:
            return

        if self.resume_countdown_active:
            resume_elapsed = pygame.time.get_ticks() - self.resume_countdown_start_ticks
            if resume_elapsed < COUNTDOWN_MS:
                self.countdown_value = ((COUNTDOWN_MS - resume_elapsed) // 1000) + 1
                return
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
            self.countdown_value = ((COUNTDOWN_MS - elapsed_ms) // 1000) + 1
            return
        self.countdown_value = 0

        if not self.music_started:
            song_time_ms = (elapsed_ms - COUNTDOWN_MS) - self.lead_time_ms
            if song_time_ms >= 0:
                musicConfig.start_music(self.selected_song_id, volume=self.__music_volume)
                self.music_started = True
                self.music_play_ticks = pygame.time.get_ticks()
        else:
            pos_ms = musicConfig.get_music_pos_ms()
            raw_ms = pos_ms if pos_ms >= 0 else (pygame.time.get_ticks() - self.music_play_ticks)
            song_time_ms = raw_ms - self.__audio_offset_ms

        for note in self.beatmap:
            if not note["spawned"] and song_time_ms >= note["time_ms"] - self.lead_time_ms:
                self.tiles.append(
                    Tile(note["column"], note["time_ms"], self.game_area_x, self.column_width, self.tile_width, self.tile_height, self.hit_line_y)
                )
                note["spawned"] = True

        if self.music_started and not pygame.mixer.music.get_busy() and len(self.tiles) == 0:
            self.song_finished = True
            return

        for tile in self.tiles[:]:
            tile.sync_position(song_time_ms)
            if hand_detected and tile.rect.collidepoint(finger_x, finger_y):
                self.tiles.remove(tile)
                self.__score += 1
                self.hits += 1
                self.combo += 1
                self.max_combo = max(self.max_combo, self.combo)
                if self.total_notes > 0:
                    self.accuracy = (self.hits / self.total_notes) * 100
                continue

            if tile.y > self.height:
                self.tiles.remove(tile)
                self.combo = 0
                self.__lives = max(0, self.__lives - 1)
                if self.__lives == 0:
                    self.game_over = True
                    musicConfig.stop_music()
                    break

    # Menggambar ikon tombol pause di pojok kiri atas HUD
    def _draw_pause_icon(self, surface):
        icon_color = CYAN_GLOW if self.btn_pause_hud.collidepoint(pygame.mouse.get_pos()) else WHITE
        bar_w = max(8, int(self.btn_pause_hud.width * 0.24))
        bar_h = max(26, int(self.btn_pause_hud.height * 0.72))
        gap = max(8, int(self.btn_pause_hud.width * 0.22))
        start_x = self.btn_pause_hud.centerx - (bar_w * 2 + gap) // 2
        start_y = self.btn_pause_hud.centery - bar_h // 2
        pygame.draw.rect(surface, icon_color, (start_x, start_y, bar_w, bar_h), border_radius=4)
        pygame.draw.rect(surface, icon_color, (start_x + bar_w + gap, start_y, bar_w, bar_h), border_radius=4)

    # Menampilkan angka hitung mundur (3, 2, 1) di tengah jalur permainan
    def _draw_countdown(self, surface):
        center_x, center_y = self.game_area_x + self.game_area_w // 2, self.height // 2
        count_surf = self.font_countdown.render(str(self.countdown_value), True, WHITE)
        count_y = center_y - count_surf.get_height() // 2
        ready_surf = self.font_result_sub.render("Lanjut dalam..." if self.resume_countdown_active else "Bersiap...", True, WHITE)
        surface.blit(ready_surf, (center_x - ready_surf.get_width() // 2, count_y - ready_surf.get_height() - 16))
        surface.blit(count_surf, (center_x - count_surf.get_width() // 2, count_y))

    # Merender overlay dan kartu menu Pause (Resume, Settings, Exit)
    def _draw_pause_menu(self, surface):
        self.gambar_overlay_gelap(surface, alpha=210, color=(10, 16, 26))
        card_rect = pygame.Rect((self.width - 360) // 2, (self.height - 300) // 2, 360, 300)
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
            pygame.draw.rect(surface, hover_col if rect.collidepoint(mouse_pos) else col, rect, border_radius=10)
            pygame.draw.rect(surface, WHITE, rect, width=2, border_radius=10)
            txt = self.font_btn.render(label, True, WHITE)
            surface.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

    # Merender layar hasil akhir (Track Complete / Game Over) beserta skor, akurasi, dan tombol aksi
    def _draw_after_game(self, surface):
        self.gambar_overlay_gelap(surface, alpha=235, color=(5, 10, 26))
        card_rect = pygame.Rect((self.width - 460) // 2, (self.height - 325) // 2, 460, 325)
        pygame.draw.rect(surface, (20, 32, 48), card_rect, border_radius=16)

        border_col = GREEN if self.song_finished else RED
        status_text = "TRACK COMPLETE!" if self.song_finished else "GAME OVER"
        pygame.draw.rect(surface, border_col, card_rect, width=3, border_radius=16)

        title_surf = self.font_result_title.render(status_text, True, border_col)
        song_surf = self.font_result_sub.render(self.song_title, True, GRAY)
        surface.blit(title_surf, (card_rect.centerx - title_surf.get_width() // 2, card_rect.y + 26))
        surface.blit(song_surf, (card_rect.centerx - song_surf.get_width() // 2, card_rect.y + 80))

        accuracy = int((self.__score / self.total_notes) * 100) if self.total_notes > 0 else 0
        score_surf = self.font_result_sub.render(f"Score : {self.__score} / {self.total_notes} Tiles", True, WHITE)
        acc_surf = self.font_result_sub.render(f"Accuracy : {accuracy}%", True, CYAN_GLOW)
        surface.blit(score_surf, (card_rect.centerx - score_surf.get_width() // 2, card_rect.y + 126))
        surface.blit(acc_surf, (card_rect.centerx - acc_surf.get_width() // 2, card_rect.y + 160))

        mouse_pos = pygame.mouse.get_pos()
        for rect, icon_surf in [(self.btn_retry, self.icon_replay), (self.btn_pregame, self.icon_pilih_lagu), (self.btn_menu, self.icon_home)]:
            is_hover = rect.collidepoint(mouse_pos)
            bonus = 6 if is_hover else 0
            draw_w, draw_h = rect.width + bonus, rect.height + bonus
            if icon_surf is not None:
                img = pygame.transform.smoothscale(icon_surf, (draw_w, draw_h)) if is_hover else icon_surf
                surface.blit(img, (rect.centerx - draw_w // 2, rect.centery - draw_h // 2))
            else:
                pygame.draw.circle(surface, CYAN_BORDER, rect.center, draw_w // 2)

    # Merender seluruh elemen gameplay: jalur nada, tile, kursor jari, skor, nyawa, webcam, dan overlay
    def draw(self, surface, hand_detected=False, finger_x=0, finger_y=0, webcam_surface=None, **kwargs):
        surface.blit(self.bg_surface, (0, 0))

        side_overlay = pygame.Surface((self.side_panel_w, self.height), pygame.SRCALPHA)
        side_overlay.fill(SIDE_OVERLAY)
        surface.blit(side_overlay, (0, 0))
        surface.blit(side_overlay, (self.width - self.side_panel_w, 0))

        lane_bg = pygame.Surface((self.game_area_w, self.height), pygame.SRCALPHA)
        lane_bg.fill(LANE_OVERLAY)
        surface.blit(lane_bg, (self.game_area_x, 0))

        divider_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for i in range(5):
            x = self.game_area_x + i * self.column_width
            pygame.draw.line(divider_surf, LANE_DIVIDER, (x, 0), (x, self.height), 1)
        surface.blit(divider_surf, (0, 0))

        for tile in self.tiles:
            tile.draw(surface)

        if self.countdown_value > 0:
            self._draw_countdown(surface)

        if hand_detected:
            pygame.draw.circle(surface, CYAN_GLOW, (finger_x, finger_y), 16, width=3)
            pygame.draw.circle(surface, RED, (finger_x, finger_y), 8)

        self._draw_pause_icon(surface)

        #skor dan nyawa
        right_panel_cx = self.width - self.side_panel_w // 2
        score_label = self.font_score_label.render("SCORE", True, WHITE)
        score_text = self.font_score_val.render(f"{self.__score:04d}", True, WHITE)
        surface.blit(score_label, (right_panel_cx - score_label.get_width() // 2, int(self.height * 0.085)))
        surface.blit(score_text, (right_panel_cx - score_text.get_width() // 2, int(self.height * 0.19)))

        lives_y = int(self.height * 0.31)
        lives_label = self.font_lives.render(f"Nyawa: {self.__lives}/{self.__max_lives}", True, WHITE)
        surface.blit(lives_label, (right_panel_cx - lives_label.get_width() // 2, lives_y))

        pip_gap = 8
        pip_w = max(18, int((self.side_panel_w * 0.72 - (pip_gap * (self.__max_lives - 1))) / self.__max_lives))
        total_pips_w = (pip_w * self.__max_lives) + (pip_gap * (self.__max_lives - 1))
        start_pip_x = right_panel_cx - total_pips_w // 2
        pip_y = lives_y + lives_label.get_height() + 8

        for i in range(self.__max_lives):
            pip_rect = pygame.Rect(start_pip_x + i * (pip_w + pip_gap), pip_y, pip_w, 12)
            pip_col = (GREEN if self.__lives > 2 else RED) if i < self.__lives else (45, 55, 70)
            pygame.draw.rect(surface, pip_col, pip_rect, border_radius=3)
            pygame.draw.rect(surface, WHITE, pip_rect, width=1, border_radius=3)

        if webcam_surface is not None:
            cam_scaled = pygame.transform.scale(webcam_surface, (self.webcam_rect.width, self.webcam_rect.height))
            surface.blit(cam_scaled, self.webcam_rect.topleft)
            pygame.draw.rect(surface, CYAN_BORDER, self.webcam_rect, width=2)
        else:
            pygame.draw.rect(surface, WEBCAM_BOX_BG, self.webcam_rect)
            cam_txt = self.font_webcam.render("WEBCAM", True, WEBCAM_TEXT_COL)
            surface.blit(cam_txt, (self.webcam_rect.centerx - cam_txt.get_width() // 2, self.webcam_rect.centery - cam_txt.get_height() // 2))

        pygame.draw.rect(surface, CYAN_BORDER, (0, 0, self.width, self.height), width=3)

        if self.game_over or self.song_finished:
            self._draw_after_game(surface)
        elif self.paused:
            self._draw_pause_menu(surface)