
import cv2
import mediapipe as mp
import pygame
import random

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

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

pygame.display.set_caption("Air Piano Tiles")

clock = pygame.time.Clock()

# Warna
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)
GREEN = (0, 200, 0)

# Font
font = pygame.font.Font(None, 40)

#==========================================
#            Konfigurasi Tile
#==========================================
COLUMN_WIDTH = SCREEN_WIDTH // 4

TILE_WIDTH = 150
TILE_HEIGHT = 80
TILE_SPEED = 10

class Tile:
    def __init__(self, column):

        self.column = column
        self.x = column * COLUMN_WIDTH + (COLUMN_WIDTH - TILE_WIDTH) // 2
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
                index_tip.x * SCREEN_WIDTH
            )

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

    for i in range(1, 4):

        pygame.draw.line(
            screen,
            GRAY,
            (i * COLUMN_WIDTH, 0),
            (i * COLUMN_WIDTH, SCREEN_HEIGHT),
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
    # K. MENAMPILKAN SCORE
    # --------------------------------------

    score_text = font.render(
        f"Score: {score}",
        True,
        RED
    )

    screen.blit(
        score_text,
        (20, 20)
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
