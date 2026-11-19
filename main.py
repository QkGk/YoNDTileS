
import cv2
import mediapipe as mp
import pygame
import random

#PAK HASAN DOSEN PALING JAGO

# ==========================================
# KONFIGURASI LAYOUT
# ==========================================

#inisialisasi MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
)
#webcam capture
cap = cv2.VideoCapture(0)
#init pygame
pygame.init()

pygame.display.set_caption("ProjectPianoo")
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
SCOREBOARD_WIDTH = 200
GAME_AREA_WIDTH = 600
screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)
clock = pygame.time.Clock()
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)
GREEN = (0, 200, 0)
font = pygame.font.Font(None, 40)

#==========================================
# TILE
#==========================================
COLUMN_WIDTH = GAME_AREA_WIDTH // 4

TILE_WIDTH = 150
TILE_HEIGHT = 80
TILE_SPEED = 10

class Tile:
    def __init__(self, column):

        self.column = column
        self.x = SCOREBOARD_WIDTH + column * COLUMN_WIDTH + (COLUMN_WIDTH - TILE_WIDTH) // 2
        self.y = -TILE_HEIGHT
        self.width = TILE_WIDTH
        self.height = TILE_HEIGHT

    def move(self):
        self.y += TILE_SPEED

    def draw(self, screen):
        pygame.draw.rect(
            screen,
            BLACK,
            (self.x, self.y, self.width, self.height)
        )

# ==========================================
# VARIABEL GAME
# ==========================================

running = True

tiles = []

spawn_timer = 0
spawn_interval = 30
score = 0
game_over = False

# ==========================================
# 6. GAME LOOP
# ==========================================

while running:

    # --------------------------------------
    # A. INPUT WEBCAM
    # --------------------------------------

    success, frame = cap.read()
    if not success:
        print("Gagal membaca frame webcam.")
        break

    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )
    results = hands.process(rgb_frame)

    # --------------------------------------
    # B. HAND TRACKING
    # --------------------------------------

    finger_x, finger_y = 0, 0
    hand_detected = False
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:

            index_tip = hand_landmarks.landmark[
                mp_hands.HandLandmark.INDEX_FINGER_TIP
            ]

            finger_x = int(
                index_tip.x * GAME_AREA_WIDTH 
            ) + SCOREBOARD_WIDTH

            finger_y = int(
                index_tip.y * SCREEN_HEIGHT
            )
            hand_detected = True
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

    # --------------------------------------
    # C. EVENT PYGAME
    # --------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # --------------------------------------
    # D. BACKGROUND
    # --------------------------------------

    screen.fill(WHITE)

    # --------------------------------------
    # E. GAMBAR 4 KOLOM
    # --------------------------------------

    # Background scoreboard
    pygame.draw.rect(
        screen,
        (35, 45, 65),
        (0, 0, SCOREBOARD_WIDTH, SCREEN_HEIGHT)
    )

    # Garis pemisah scoreboard dan game
    pygame.draw.line(
        screen,
        BLACK,
        (SCOREBOARD_WIDTH, 0),
        (SCOREBOARD_WIDTH, SCREEN_HEIGHT),
        3
    )

    # Garis pembatas 4 kolom
    for i in range(1, 4):

        x = SCOREBOARD_WIDTH + i * COLUMN_WIDTH

        pygame.draw.line(
            screen,
            GRAY,
            (x, 0),
            (x, SCREEN_HEIGHT),
            2
        )

    # --------------------------------------
    # F. SPAWN TILE
    # --------------------------------------

    if not game_over:
        spawn_timer += 1
        if spawn_timer >= spawn_interval:
            random_column = random.randint(0, 3)
            tiles.append(
                Tile(random_column)
            )
            spawn_timer = 0

    # --------------------------------------
    # G. UPDATE TILE
    # --------------------------------------

    if not game_over:
        for tile in tiles[:]:
            tile.move()
            tile.draw(screen)
            tile_rect = pygame.Rect(
                tile.x,
                tile.y,
                tile.width,
                tile.height
            )
            # ----------------------------------
            # H. COLLISION DETECTION
            # ----------------------------------

            if hand_detected:
                if tile_rect.collidepoint(
                    finger_x,
                    finger_y
                ):
                    tiles.remove(tile)
                    score += 1
                    print("TILE BERHASIL DITEKAN!")
                    continue

            # ----------------------------------
            # I. GAME OVER
            # ----------------------------------

            if tile.y > SCREEN_HEIGHT:
                game_over = True
                print("GAME OVER!")

    # --------------------------------------
    # J. INDIKATOR POSISI JARI
    # --------------------------------------

    if hand_detected:
        pygame.draw.circle(
            screen,
            RED,
            (finger_x, finger_y),
            15
        )

    # --------------------------------------
    # K. SCOREBOARD
    # --------------------------------------

    score_label = font.render(
        "SCORE",
        True,
        WHITE
    )

    score_text = font.render(
        str(score),
        True,
        GREEN
    )

    screen.blit(
        score_label,
        (55, 100)
    )

    screen.blit(
        score_text,
        (85, 150)
    )

    # --------------------------------------
    # L. GAME OVER SCREEN
    # --------------------------------------

    if game_over:

        game_over_text = font.render(
            "GAME OVER",
            True,
            GRAY
        )
        screen.blit(
            game_over_text,
            (SCREEN_WIDTH // 2 - 100,
             SCREEN_HEIGHT // 2)
        )

    # --------------------------------------
    # M. UPDATE DISPLAY
    # --------------------------------------

    pygame.display.flip()
    clock.tick(60)

    # --------------------------------------
    # N. PREVIEW WEBCAM
    # --------------------------------------

    cv2.imshow(
        "Webcam Hand Tracking",
        frame
    )
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ==========================================
# 7. CLEAN UP
# ==========================================

cap.release()
hands.close()
cv2.destroyAllWindows()
pygame.quit()
