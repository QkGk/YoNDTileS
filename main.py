import cv2
import mediapipe as mp
import pygame
<<<<<<< HEAD
import random
#12
=======

# Inisialisasi audio stereo sebelum pygame.init() agar MP3 terbaca lancar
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

cap = cv2.VideoCapture(0)  # webcam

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

font = pygame.font.Font(None, 40)
font_small = pygame.font.Font(None, 26)

# ==========================================
# TILE & PENGATURAN SINKRONISASI BEAT
# ==========================================
COLUMN_WIDTH = GAME_AREA_WIDTH // 4
TILE_WIDTH = 150
TILE_HEIGHT = 130

# Kecepatan jatuh berbasis waktu (0.45 px/ms = 450 px/detik) agar stabil di semua FPS
PIXELS_PER_MS = 0.45
HIT_LINE_Y = 0  # Posisi garis target ketukan piano
AUDIO_OFFSET_MS = 0  # Tekan [ atau ] saat main jika perlu menggeser ketukan +/- 10ms

# Waktu tempuh tile dari luar layar atas sampai pusat tile tepat di HIT_LINE_Y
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
        # Pusat tile (y + height/2) berada tepat di HIT_LINE_Y saat song_time_ms == target_ms
        time_diff = self.target_ms - song_time_ms
        self.y = int(HIT_LINE_Y - (self.height / 2) - (time_diff * PIXELS_PER_MS))

    def draw(self, surface):
        pygame.draw.rect(
            surface,
            BLACK,
            (self.x, self.y, self.width, self.height),
        )


def reset_game():
    musicConfig.stop_music()
    bm = musicConfig.load_beatmap()
    start_ticks = pygame.time.get_ticks()
    return [], bm, 0, False, False, False, start_ticks, 0


tiles, beatmap, score, game_over, song_finished, music_started, start_ticks, music_play_ticks = reset_game()
running = True

# ==========================================
# GAME LOOP
# ==========================================
while running:
    success, frame = cap.read()  # INPUT WEBCAM
    if not success:
        print("Gagal membaca frame webcam.")
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    finger_x, finger_y = 0, 0  # HAND TRACK
    hand_detected = False
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            finger_x = int(index_tip.x * GAME_AREA_WIDTH) + SCOREBOARD_WIDTH
            finger_y = int(index_tip.y * SCREEN_HEIGHT)
            hand_detected = True
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    for event in pygame.event.get():  # EVENT PYGAME
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and (game_over or song_finished):
                tiles, beatmap, score, game_over, song_finished, music_started, start_ticks, music_play_ticks = (
                    reset_game()
                )
            elif event.key == pygame.K_LEFTBRACKET:  # [ untuk memajukan beat 10ms
                AUDIO_OFFSET_MS -= 10
            elif event.key == pygame.K_RIGHTBRACKET:  # ] untuk memundurkan beat 10ms
                AUDIO_OFFSET_MS += 10

    # BACKGROUND
    screen.fill(WHITE)

    # Background scoreboard
    pygame.draw.rect(screen, (35, 45, 65), (0, 0, SCOREBOARD_WIDTH, SCREEN_HEIGHT))

    # Background panel kanan
    pygame.draw.rect(
        screen,
        (35, 45, 65),
        (SCOREBOARD_WIDTH + GAME_AREA_WIDTH, 0, SCREEN_WIDTH - SCOREBOARD_WIDTH - GAME_AREA_WIDTH, SCREEN_HEIGHT),
    )

    # Garis pemisah scoreboard dan game
    pygame.draw.line(screen, BLACK, (SCOREBOARD_WIDTH, 0), (SCOREBOARD_WIDTH, SCREEN_HEIGHT), 3)

    # Garis pembatas 4 kolom
    for i in range(1, 4):
        x = SCOREBOARD_WIDTH + i * COLUMN_WIDTH
        pygame.draw.line(screen, GRAY, (x, 0), (x, SCREEN_HEIGHT), 2)

    # Garis target ketukan piano (Hit Line)
    pygame.draw.line(
        screen,
        BLUE_LINE,
        (SCOREBOARD_WIDTH, HIT_LINE_Y),
        (SCOREBOARD_WIDTH + GAME_AREA_WIDTH, HIT_LINE_Y),
        3,
    )

    # SINKRONISASI MUSIK & SPAWN TILE DARI BEATMAP.JSON
    if not game_over and not song_finished:
        if not music_started:
            # Beri jeda awal (-LEAD_TIME_MS) agar nada di detik pertama tetap jatuh mulus dari atas layar
            song_time_ms = (pygame.time.get_ticks() - start_ticks) - LEAD_TIME_MS
            if song_time_ms >= 0:
                musicConfig.start_music(volume=0.8)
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

        # UPDATE & GAMBAR TILE
        for tile in tiles[:]:
            tile.sync_position(song_time_ms)
            tile.draw(screen)

            tile_rect = pygame.Rect(tile.x, tile.y, tile.width, tile.height)

            # Hand collision detector
            if hand_detected and tile_rect.collidepoint(finger_x, finger_y):
                tiles.remove(tile)
                score += 1
                print("TILE BERHASIL DITEKAN!")
                continue

            # Jika game over
            if tile.y > SCREEN_HEIGHT:
                game_over = True
                musicConfig.stop_music()
                print("GAME OVER!")
    else:
        for tile in tiles:
            tile.draw(screen)

    # Indikator posisi jari
    if hand_detected:
        pygame.draw.circle(screen, RED, (finger_x, finger_y), 15)

    # SCOREBOARD
    score_label = font.render("SCORE", True, WHITE)
    score_text = font.render(str(score), True, GREEN)
    offset_text = font_small.render(f"Offset: {AUDIO_OFFSET_MS}ms", True, GRAY)

    screen.blit(score_label, (55, 100))
    screen.blit(score_text, (85, 150))
    screen.blit(offset_text, (35, 220))

    # Game over / Selesai screen
    if game_over:
        game_over_text = font.render("GAME OVER", True, RED)
        restart_text = font_small.render("Tekan R untuk Restart", True, BLACK)
        screen.blit(game_over_text, (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 - 20))
        screen.blit(restart_text, (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - 95, SCREEN_HEIGHT // 2 + 25))
    elif song_finished:
        finish_text = font.render("SELESAI!", True, GREEN)
        restart_text = font_small.render("Tekan R untuk Main Lagi", True, BLACK)
        screen.blit(finish_text, (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - 65, SCREEN_HEIGHT // 2 - 20))
        screen.blit(restart_text, (SCOREBOARD_WIDTH + GAME_AREA_WIDTH // 2 - 105, SCREEN_HEIGHT // 2 + 25))

    # Update display
    pygame.display.flip()
    clock.tick(60)

    # Preview webcam
    cv2.imshow("Webcam Hand Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# CLEANUP
musicConfig.stop_music()
cap.release()
hands.close()
cv2.destroyAllWindows()
pygame.quit()