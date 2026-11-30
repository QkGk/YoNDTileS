import pygame
import musicConfig

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)
GREEN = (0, 200, 0)
BLUE_LINE = (0, 180, 255)
DARK_PANEL = (35, 45, 65)


class Tile:
    def __init__(self, column, target_ms, game_area_x, column_width, tile_width, tile_height, hit_line_y, pixels_per_ms):
        self.column = column
        self.target_ms = target_ms
        self.x = game_area_x + column * column_width + (column_width - tile_width) // 2
        self.y = -tile_height
        self.width = tile_width
        self.height = tile_height
        self.hit_line_y = hit_line_y
        self.pixels_per_ms = pixels_per_ms

    def sync_position(self, song_time_ms):
        time_diff = self.target_ms - song_time_ms
        self.y = int(self.hit_line_y - (self.height / 2) - (time_diff * self.pixels_per_ms))

    def draw(self, surface):
        pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height))


class GameplayScreen:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        self.game_area_width = 600
        self.scoreboard_width = (width - self.game_area_width) // 2
        self.column_width = self.game_area_width // 4

        self.tile_width = 140
        self.tile_height = 130
        self.pixels_per_ms = 0.45
        self.hit_line_y = int(height * 0.78)
        self.audio_offset_ms = 0
        self.lead_time_ms = int((self.hit_line_y + self.tile_height / 2) / self.pixels_per_ms)

        self.font = pygame.font.Font(None, 44)
        self.font_small = pygame.font.Font(None, 28)

        self.selected_song_id = None
        self.tiles = []
        self.beatmap = []
        self.score = 0
        self.game_over = False
        self.song_finished = False
        self.music_started = False
        self.start_ticks = 0
        self.music_play_ticks = 0

        self.hand_detected = False
        self.finger_x = 0
        self.finger_y = 0

    def start_song(self, song_id):
        self.selected_song_id = song_id
        musicConfig.stop_music()
        self.tiles = []
        self.beatmap = musicConfig.load_beatmap(song_id)
        self.score = 0
        self.game_over = False
        self.song_finished = False
        self.music_started = False
        self.start_ticks = pygame.time.get_ticks()
        self.music_play_ticks = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and self.selected_song_id:
                self.start_song(self.selected_song_id)
            elif event.key == pygame.K_ESCAPE:
                musicConfig.stop_music()
                return ("PLAYLIST", None)
            elif event.key == pygame.K_LEFTBRACKET:
                self.audio_offset_ms -= 10
            elif event.key == pygame.K_RIGHTBRACKET:
                self.audio_offset_ms += 10
        return None

    def update(self, hand_pos):
        if hand_pos:
            self.hand_detected = True
            self.finger_x = int(hand_pos[0] * self.game_area_width) + self.scoreboard_width
            self.finger_y = int(hand_pos[1] * self.height)
        else:
            self.hand_detected = False

        if self.game_over or self.song_finished:
            return

        if not self.music_started:
            song_time_ms = (pygame.time.get_ticks() - self.start_ticks) - self.lead_time_ms
            if song_time_ms >= 0:
                musicConfig.start_music(self.selected_song_id, volume=0.8)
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
                        self.scoreboard_width,
                        self.column_width,
                        self.tile_width,
                        self.tile_height,
                        self.hit_line_y,
                        self.pixels_per_ms,
                    )
                )
                note["spawned"] = True

        if self.music_started and not pygame.mixer.music.get_busy() and len(self.tiles) == 0:
            self.song_finished = True

        for tile in self.tiles[:]:
            tile.sync_position(song_time_ms)
            tile_rect = pygame.Rect(tile.x, tile.y, tile.width, tile.height)

            if self.hand_detected and tile_rect.collidepoint(self.finger_x, self.finger_y):
                self.tiles.remove(tile)
                self.score += 1
                continue

            if tile.y > self.height:
                self.game_over = True
                musicConfig.stop_music()

    def draw(self, screen):
        screen.fill(WHITE)

        # Panel Kiri & Kanan
        pygame.draw.rect(screen, DARK_PANEL, (0, 0, self.scoreboard_width, self.height))
        pygame.draw.rect(
            screen,
            DARK_PANEL,
            (
                self.scoreboard_width + self.game_area_width,
                0,
                self.width - self.scoreboard_width - self.game_area_width,
                self.height,
            ),
        )

        # Garis Pembatas Kolom & Hit Line
        pygame.draw.line(screen, BLACK, (self.scoreboard_width, 0), (self.scoreboard_width, self.height), 3)
        for i in range(1, 4):
            x = self.scoreboard_width + i * self.column_width
            pygame.draw.line(screen, GRAY, (x, 0), (x, self.height), 2)

        pygame.draw.line(
            screen,
            BLUE_LINE,
            (self.scoreboard_width, self.hit_line_y),
            (self.scoreboard_width + self.game_area_width, self.hit_line_y),
            3,
        )

        # Gambar Tile
        for tile in self.tiles:
            tile.draw(screen)

        # Indikator Jari
        if self.hand_detected:
            pygame.draw.circle(screen, RED, (self.finger_x, self.finger_y), 15)

        # Scoreboard
        score_label = self.font.render("SCORE", True, WHITE)
        score_text = self.font.render(str(self.score), True, GREEN)
        hint_r = self.font_small.render("R : Restart", True, GRAY)
        hint_esc = self.font_small.render("ESC : Playlist", True, GRAY)

        screen.blit(score_label, (60, 100))
        screen.blit(score_text, (95, 150))
        screen.blit(hint_r, (40, 240))
        screen.blit(hint_esc, (40, 275))

        # Status Game Over / Selesai
        center_x = self.scoreboard_width + self.game_area_width // 2
        if self.game_over:
            game_over_text = self.font.render("GAME OVER", True, RED)
            restart_text = self.font_small.render("Tekan R untuk Restart | ESC untuk Playlist", True, BLACK)
            screen.blit(game_over_text, (center_x - game_over_text.get_width() // 2, self.height // 2 - 20))
            screen.blit(restart_text, (center_x - restart_text.get_width() // 2, self.height // 2 + 30))
        elif self.song_finished:
            finish_text = self.font.render("SELESAI!", True, GREEN)
            restart_text = self.font_small.render("Tekan R untuk Main Lagi | ESC untuk Playlist", True, BLACK)
            screen.blit(finish_text, (center_x - finish_text.get_width() // 2, self.height // 2 - 20))
            screen.blit(restart_text, (center_x - restart_text.get_width() // 2, self.height // 2 + 30))