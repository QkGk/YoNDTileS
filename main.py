import cv2
import mediapipe as mp
import pygame
<<<<<<< HEAD
import random
#12
=======

# Inisialisasi audio stereo sebelum pygame.init()
pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
pygame.init()
>>>>>>> 068612cd3d40bbb5eb51f0486746156aadb6e69b


import musicConfig

# ==========================================
# INISIALISASI MP & WEBCAM
# ==========================================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
)

cap = cv2.VideoCapture(0)

# ==========================================
# VARIABEL GAME
# ==========================================
pygame.display.set_caption("ProjectPianoo")
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
SCOREBOARD_WIDTH = 200
GAME_AREA_WIDTH = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)
GREEN = (0, 200, 0)
BLUE_LINE = (0, 180, 255)
DARK_PANEL = (35, 45, 65)

font = pygame.font.Font(None, 40)
font_small = pygame.font.Font(None, 26)

# ==========================================
# TILE & SINKRONISASI BEAT
# ==========================================
COLUMN_WIDTH = GAME_AREA_WIDTH // 4
TILE_WIDTH = 150
TILE_HEIGHT = 130

PIXELS_PER_MS = 0.45
HIT_LINE_Y = 0
AUDIO_OFFSET_MS = 0
LEAD_TIME_MS = int((HIT_LINE_Y + TILE_HEIGHT / 2) / PIXELS_PER_MS)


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


def reset_game(song_id):
    musicConfig.stop_music()
    bm = musicConfig.load_beatmap(song_id)
    start_ticks = pygame.time.get_ticks()
    return [], bm, 0, False, False, False, start_ticks, 0


# ==========================================
# STATE AWAL: HALAMAN PLAYLIST
# ==========================================
daftar_lagu = musicConfig.get_playlist()
selected_song_id = daftar_lagu[0]["id"] if daftar_lagu else None
playlist_buttons = []
game_state = "PLAYLIST"  # Mulai dari menu pilih lagu, BUKAN langsung "PLAYING"

tiles, beatmap, score, game_over, song_finished, music_started, start_ticks, music_play_ticks = (
    [],
    [],
    0,
    False,
    False,
    False,
    0,
    0,
)
running = True

# ==========================================
# GAME LOOP
# ==========================================
while running:
    success, frame = cap.read()
    if not success:
        print("Gagal membaca frame webcam.")
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    finger_x, finger_y = 0, 0
    hand_detected = False
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            finger_x = int(index_tip.x * GAME_AREA_WIDTH) + SCOREBOARD_WIDTH
            finger_y = int(index_tip.y * SCREEN_HEIGHT)
            hand_detected = True
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # EVENT HANDLER
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif game_state == "PLAYLIST":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for song_id, btn_rect in playlist_buttons:
                    if btn_rect.collidepoint(event.pos):
                        selected_song_id = song_id
                        tiles, beatmap, score, game_over, song_finished, music_started, start_ticks, music_play_ticks = (
                            reset_game(selected_song_id)
                        )
                        game_state = "PLAYING"

        elif game_state == "PLAYING":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    tiles, beatmap, score, game_over, song_finished, music_started, start_ticks, music_play_ticks = (
                        reset_game(selected_song_id)
                    )
                elif event.key == pygame.K_ESCAPE:
                    musicConfig.stop_music()
                    game_state = "PLAYLIST"
                elif event.key == pygame.K_LEFTBRACKET:
                    AUDIO_OFFSET_MS -= 10
                elif event.key == pygame.K_RIGHTBRACKET:
                    AUDIO_OFFSET_MS += 10

    screen.fill(WHITE)

    # ==========================================
    # TAMPILAN 1: HALAMAN PILIH LAGU (PLAYLIST)
    # ==========================================
    if game_state == "PLAYLIST":
        judul = font.render("PILIH LAGU PIANO", True, BLACK)
        subjudul = font_small.render("Klik judul lagu untuk mulai bermain", True, (100, 100, 100))
        screen.blit(judul, (SCREEN_WIDTH // 2 - judul.get_width() // 2, 70))
        screen.blit(subjudul, (SCREEN_WIDTH // 2 - subjudul.get_width() // 2, 115))

        playlist_buttons = []
        mouse_pos = pygame.mouse.get_pos()

        for idx, lagu in enumerate(daftar_lagu):
            btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 220, 175 + idx * 75, 440, 55)
            warna_tombol = (55, 75, 110) if btn_rect.collidepoint(mouse_pos) else DARK_PANEL
            pygame.draw.rect(screen, warna_tombol, btn_rect, border_radius=10)

            teks_lagu = font_small.render(f"{idx + 1}. {lagu['title']}", True, WHITE)
            screen.blit(
                teks_lagu,
                (
                    btn_rect.centerx - teks_lagu.get_width() // 2,
                    btn_rect.centery - teks_lagu.get_height() // 2,
                ),
            )
            playlist_buttons.append((lagu["id"], btn_rect))

    # ==========================================
    # TAMPILAN 2: HALAMAN BERMAIN (PLAYING)
    # ==========================================
    elif game_state == "PLAYING":
        pygame.draw.rect(screen, DARK_PANEL, (0, 0, SCOREBOARD_WIDTH, SCREEN_HEIGHT))
        pygame.draw.rect(
            screen,
            DARK_PANEL,
            (SCOREBOARD_WIDTH + GAME_AREA_WIDTH, 0, SCREEN_WIDTH - SCOREBOARD_WIDTH - GAME_AREA_WIDTH, SCREEN_HEIGHT),
        )
        pygame.draw.line(screen, BLACK, (SCOREBOARD_WIDTH, 0), (SCOREBOARD_WIDTH, SCREEN_HEIGHT), 3)

        for i in range(1, 4):
            x = SCOREBOARD_WIDTH + i * COLUMN_WIDTH
            pygame.draw.line(screen, GRAY, (x, 0), (x, SCREEN_HEIGHT), 2)

        pygame.draw.line(
            screen,
            BLUE_LINE,
            (SCOREBOARD_WIDTH, HIT_LINE_Y),
            (SCOREBOARD_WIDTH + GAME_AREA_WIDTH, HIT_LINE_Y),
            3,
        )

        if not game_over and not song_finished:
            if not music_started:
                song_time_ms = (pygame.time.get_ticks() - start_ticks) - LEAD_TIME_MS
                if song_time_ms >= 0:
                    musicConfig.start_music(selected_song_id, volume=0.8)
                    music_started = True
                    music_play_ticks = pygame.time.get_ticks()
            else:
                pos_ms = musicConfig.get_music_pos_ms()
                raw_ms = pos_ms if pos_ms >= 0 else (pygame.time.get_ticks() - music_play_ticks)
                song_time_ms = raw_ms - AUDIO_OFFSET_MS

            for note in beatmap:
                if not note["spawned"] and song_time_ms >= note["time_ms"] - LEAD_TIME_MS:
                    tiles.append(Tile(note["column"], note["time_ms"]))
                    note["spawned"] = True

            if music_started and not pygame.mixer.music.get_busy() and len(tiles) == 0:
                song_finished = True

            for tile in tiles[:]:
                tile.sync_position(song_time_ms)
                tile.draw(screen)
                tile_rect = pygame.Rect(tile.x, tile.y, tile.width, tile.height)

                if hand_detected and tile_rect.collidepoint(finger_x, finger_y):
                    tiles.remove(tile)
                    score += 1
                    continue

                if tile.y > SCREEN_HEIGHT:
                    game_over = True
                    musicConfig.stop_music()
        else:
            for tile in tiles:
                tile.draw(screen)

        if hand_detected:
            pygame.draw.circle(screen, RED, (finger_x, finger_y), 15)

        score_label = font.render("SCORE", True, WHITE)
        score_text = font.render(str(score), True, GREEN)
        hint_r = font_small.render("R : Restart", True, GRAY)
        hint_esc = font_small.render("ESC : Playlist", True, GRAY)

        screen.blit(score_label, (55, 100))
        screen.blit(score_text, (85, 150))
        screen.blit(hint_r, (35, 240))
        screen.blit(hint_esc, (35, 270))

        if game_over:
            game_over_text = font.render("GAME OVER", True, RED)
            restart_text = font_small.render("Tekan R untuk Restart | ESC untuk Playlist", True, BLACK)
            screen.blit(
                game_over_text,
                (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20),
            )
            screen.blit(
                restart_text,
                (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 25),
            )
        elif song_finished:
            finish_text = font.render("SELESAI!", True, GREEN)
            restart_text = font_small.render("Tekan R untuk Main Lagi | ESC untuk Playlist", True, BLACK)
            screen.blit(
                finish_text,
                (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - finish_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20),
            )
            screen.blit(
                restart_text,
                (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 25),
            )

    pygame.display.flip()
    clock.tick(60)

    cv2.imshow("Webcam Hand Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

musicConfig.stop_music()
cap.release()
hands.close()
cv2.destroyAllWindows()
pygame.quit()