import pygame
import core.musicConfig as musicConfig

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 65, 65)
GRAY = (200, 200, 200)
GREEN = (0, 210, 100)
BLUE_LINE = (0, 180, 255)
DARK_PANEL = (35, 45, 65)

SCOREBOARD_WIDTH = 200
GAME_AREA_WIDTH = 600
COLUMN_WIDTH = GAME_AREA_WIDTH // 4
TILE_WIDTH = 150
TILE_HEIGHT = 130
PIXELS_PER_MS = 0.45
HIT_LINE_Y = 0
LEAD_TIME_MS = int((HIT_LINE_Y + TILE_HEIGHT / 2) / PIXELS_PER_MS)
COUNTDOWN_MS = 3000  # Timer 3 detik sebelum mulai


class Tile:
    def __init__(self, column, target_ms):
        self.column = column
        self.target_ms = target_ms
        self.x = SCOREBOARD_WIDTH + column * COLUMN_WIDTH + (COLUMN_WIDTH - TILE_WIDTH) // 2
        self.y = -TILE_HEIGHT
        self.width = TILE_WIDTH
        self.height = TILE_HEIGHT

    def sync_position(self, song_time_ms):
        time_diff = self.target_ms - song_time_ms
        self.y = int(HIT_LINE_Y - (self.height / 2) - (time_diff * PIXELS_PER_MS))

    def draw(self, surface):
        pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height))


class GameplayScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height
        self.audio_offset_ms = 0

        self.font = pygame.font.Font(None, 40)
        self.font_small = pygame.font.Font(None, 26)
        self.font_countdown = pygame.font.SysFont("arial", 110, bold=True)
        self.font_result_title = pygame.font.SysFont("arial", 46, bold=True)
        self.font_result_sub = pygame.font.SysFont("arial", 24)
        self.font_btn = pygame.font.SysFont("arial", 22, bold=True)

        # State game
        self.selected_song_id = None
        self.song_title = ""
        self.tiles = []
        self.beatmap = []
        self.total_notes = 0
        self.score = 0
        self.game_over = False
        self.song_finished = False
        self.music_started = False
        self.start_ticks = 0
        self.music_play_ticks = 0
        self.countdown_value = 0

        # Tombol pada tampilan After-Game
        center_x = self.width // 2
        self.btn_retry = pygame.Rect(center_x - 230, 390, 145, 48)
        self.btn_pregame = pygame.Rect(center_x - 72, 390, 145, 48)
        self.btn_menu = pygame.Rect(center_x + 86, 390, 145, 48)

    def start_song(self, song_id):
        """Memulai atau me-restart lagu tertentu dengan timer hitung mundur 3 detik."""
        musicConfig.stop_music()
        self.selected_song_id = song_id
        self.song_title = musicConfig.PLAYLIST.get(song_id, {}).get("title", song_id)
        self.beatmap = musicConfig.load_beatmap(song_id)
        self.total_notes = len(self.beatmap)
        self.tiles = []
        self.score = 0
        self.game_over = False
        self.song_finished = False
        self.music_started = False
        self.start_ticks = pygame.time.get_ticks()
        self.music_play_ticks = 0
        self.countdown_value = 3

    def handle_event(self, event):
        """Mengembalikan aksi navigasi ('PRE_GAME', 'MAIN_MENU') atau None."""
        is_after_game = self.game_over or self.song_finished

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and self.selected_song_id:
                self.start_song(self.selected_song_id)
            elif event.key == pygame.K_ESCAPE:
                musicConfig.stop_music()
                return "PRE_GAME"
            elif event.key == pygame.K_LEFTBRACKET:
                self.audio_offset_ms -= 10
            elif event.key == pygame.K_RIGHTBRACKET:
                self.audio_offset_ms += 10

        # Klik tombol saat After-Game muncul
        if is_after_game and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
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
        if self.game_over or self.song_finished:
            return

        elapsed_ms = pygame.time.get_ticks() - self.start_ticks

        # Fase hitung mundur 3 detik sebelum musik & spawn dimulai
        if elapsed_ms < COUNTDOWN_MS:
            remaining_ms = COUNTDOWN_MS - elapsed_ms
            self.countdown_value = (remaining_ms // 1000) + 1
            return
        else:
            self.countdown_value = 0

        if not self.music_started:
            song_time_ms = (elapsed_ms - COUNTDOWN_MS) - LEAD_TIME_MS
            if song_time_ms >= 0:
                musicConfig.start_music(self.selected_song_id, volume=0.8)
                self.music_started = True
                self.music_play_ticks = pygame.time.get_ticks()
        else:
            pos_ms = musicConfig.get_music_pos_ms()
            raw_ms = pos_ms if pos_ms >= 0 else (pygame.time.get_ticks() - self.music_play_ticks)
            song_time_ms = raw_ms - self.audio_offset_ms

        for note in self.beatmap:
            if not note["spawned"] and song_time_ms >= note["time_ms"] - LEAD_TIME_MS:
                self.tiles.append(Tile(note["column"], note["time_ms"]))
                note["spawned"] = True

        # Cek jika lagu sudah selesai dan semua tile sudah habis -> MENANG
        if self.music_started and not pygame.mixer.music.get_busy() and len(self.tiles) == 0:
            self.song_finished = True
            return

        for tile in self.tiles[:]:
            tile.sync_position(song_time_ms)
            tile_rect = pygame.Rect(tile.x, tile.y, tile.width, tile.height)

            if hand_detected and tile_rect.collidepoint(finger_x, finger_y):
                self.tiles.remove(tile)
                self.score += 1
                continue

            # Cek jika tile lolos ke bawah layar -> KALAH
            if tile.y > self.height:
                self.game_over = True
                musicConfig.stop_music()
                break

    def _draw_countdown(self, surface):
        """Menampilkan angka hitung mundur 3-2-1 di tengah area permainan."""
        center_x = SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2
        center_y = self.height // 2

        # Lingkaran latar belakang angka
        pygame.draw.circle(surface, DARK_PANEL, (center_x, center_y), 75)
        pygame.draw.circle(surface, BLUE_LINE, (center_x, center_y), 75, width=4)

        count_surf = self.font_countdown.render(str(self.countdown_value), True, WHITE)
        surface.blit(
            count_surf,
            (center_x - count_surf.get_width() // 2, center_y - count_surf.get_height() // 2),
        )

        ready_surf = self.font_result_sub.render("Bersiap...", True, DARK_PANEL)
        surface.blit(ready_surf, (center_x - ready_surf.get_width() // 2, center_y + 92))

    def _draw_after_game(self, surface):
        """Tampilan After-Game (Results — Track Complete / Game Over) di dalam gameplay.py."""
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((15, 20, 32, 210))
        surface.blit(overlay, (0, 0))

        # Kartu hasil di tengah layar
        card_w, card_h = 520, 320
        card_rect = pygame.Rect((self.width - card_w) // 2, (self.height - card_h) // 2, card_w, card_h)
        pygame.draw.rect(surface, (32, 42, 62), card_rect, border_radius=16)

        if self.song_finished:
            border_col = GREEN
            status_text = "TRACK COMPLETE!"
        else:
            border_col = RED
            status_text = "GAME OVER"

        pygame.draw.rect(surface, border_col, card_rect, width=3, border_radius=16)

        # Judul hasil & nama lagu
        title_surf = self.font_result_title.render(status_text, True, border_col)
        song_surf = self.font_result_sub.render(self.song_title, True, GRAY)
        surface.blit(title_surf, (card_rect.centerx - title_surf.get_width() // 2, card_rect.y + 30))
        surface.blit(song_surf, (card_rect.centerx - song_surf.get_width() // 2, card_rect.y + 88))

        # Skor & Akurasi
        accuracy = int((self.score / self.total_notes) * 100) if self.total_notes > 0 else 0
        score_surf = self.font_result_sub.render(f"Score : {self.score} / {self.total_notes} Tiles", True, WHITE)
        acc_surf = self.font_result_sub.render(f"Accuracy : {accuracy}%", True, (0, 200, 255))
        surface.blit(score_surf, (card_rect.centerx - score_surf.get_width() // 2, card_rect.y + 145))
        surface.blit(acc_surf, (card_rect.centerx - acc_surf.get_width() // 2, card_rect.y + 182))

        # Tombol navigasi After-Game
        mouse_pos = pygame.mouse.get_pos()
        buttons = [
            (self.btn_retry, "MAIN LAGI", (0, 175, 90), (20, 205, 110)),
            (self.btn_pregame, "PILIH LAGU", (0, 140, 205), (20, 170, 235)),
            (self.btn_menu, "MAIN MENU", (80, 90, 110), (105, 118, 142)),
        ]

        for rect, label, col, hover_col in buttons:
            draw_col = hover_col if rect.collidepoint(mouse_pos) else col
            pygame.draw.rect(surface, draw_col, rect, border_radius=10)
            txt = self.font_btn.render(label, True, WHITE)
            surface.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

    def draw(self, surface, hand_detected, finger_x, finger_y):
        surface.fill(WHITE)

        # Panel kiri & kanan
        pygame.draw.rect(surface, DARK_PANEL, (0, 0, SCOREBOARD_WIDTH, self.height))
        pygame.draw.rect(
            surface,
            DARK_PANEL,
            (SCOREBOARD_WIDTH + GAME_AREA_WIDTH, 0, self.width - SCOREBOARD_WIDTH - GAME_AREA_WIDTH, self.height),
        )
        pygame.draw.line(surface, BLACK, (SCOREBOARD_WIDTH, 0), (SCOREBOARD_WIDTH, self.height), 3)

        # Garis pemisah 4 kolom & hit line
        for i in range(1, 4):
            x = SCOREBOARD_WIDTH + i * COLUMN_WIDTH
            pygame.draw.line(surface, GRAY, (x, 0), (x, self.height), 2)

        pygame.draw.line(
            surface,
            BLUE_LINE,
            (SCOREBOARD_WIDTH, HIT_LINE_Y),
            (SCOREBOARD_WIDTH + GAME_AREA_WIDTH, HIT_LINE_Y),
            3,
        )

        # Gambar tiles
        for tile in self.tiles:
            tile.draw(surface)

        # Tampilkan hitung mundur 3-2-1 jika masih dalam masa tunggu
        if self.countdown_value > 0:
            self._draw_countdown(surface)

        # Titik jari telunjuk
        if hand_detected:
            pygame.draw.circle(surface, RED, (finger_x, finger_y), 15)

        # Info skor di panel kiri
        score_label = self.font.render("SCORE", True, WHITE)
        score_text = self.font.render(str(self.score), True, GREEN)
        hint_r = self.font_small.render("R : Restart", True, GRAY)
        hint_esc = self.font_small.render("ESC : Pre-Game", True, GRAY)

        surface.blit(score_label, (55, 100))
        surface.blit(score_text, (85, 150))
        surface.blit(hint_r, (35, 240))
        surface.blit(hint_esc, (35, 270))

        # Tampilkan layar After-Game jika menang atau kalah
        if self.game_over or self.song_finished:
            self._draw_after_game(surface)