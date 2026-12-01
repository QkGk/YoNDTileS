import cv2
import mediapipe as mp
import pygame
import musicConfig

from screens.main_menu import MainMenu
from screens.pre_game import PreGameScreen
from screens.gameplay import GameplayScreen, SCOREBOARD_WIDTH, GAME_AREA_WIDTH
from screens.playlist import PlaylistScreen
from screens.settings import SettingsScreen
from screens.credits import CreditsScreen

pygame.init()

# Setup MediaPipe & Webcam
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
)
cap = cv2.VideoCapture(0)

# Setup Layar Utama
pygame.display.set_caption("YoNDTileS")
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

# Inisialisasi semua screen
main_menu = MainMenu(SCREEN_WIDTH, SCREEN_HEIGHT)
pre_game = PreGameScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
gameplay = GameplayScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
playlist_screen = PlaylistScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
settings_screen = SettingsScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
credits_screen = CreditsScreen(SCREEN_WIDTH, SCREEN_HEIGHT)

game_state = "MAIN_MENU"
running = True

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

    # Event Handler berdasarkan state aktif
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif game_state == "MAIN_MENU":
            action = main_menu.handle_event(event)
            if action == "START":
                pre_game.refresh_songs()
                game_state = "PRE_GAME"
            elif action == "PLAYLIST":
                playlist_screen.refresh_tracks()
                game_state = "PLAYLIST"
            elif action == "SETTINGS":
                game_state = "SETTINGS"
            elif action == "CREDITS":
                game_state = "CREDITS"
            elif action == "EXIT":
                running = False

        elif game_state == "PRE_GAME":
            next_state, song_id = pre_game.handle_event(event)
            if next_state == "MAIN_MENU":
                game_state = "MAIN_MENU"
            elif next_state == "START_GAME" and song_id:
                gameplay.start_song(song_id)
                game_state = "GAMEPLAY"

        elif game_state == "GAMEPLAY":
            next_state = gameplay.handle_event(event)
            if next_state == "PRE_GAME":
                pre_game.refresh_songs()
                game_state = "PRE_GAME"
            elif next_state == "MAIN_MENU":
                game_state = "MAIN_MENU"

        elif game_state == "PLAYLIST":
            next_state = playlist_screen.handle_event(event)
            if next_state == "MAIN_MENU":
                game_state = "MAIN_MENU"

        elif game_state == "SETTINGS":
            next_state = settings_screen.handle_event(event)
            if next_state == "MAIN_MENU":
                game_state = "MAIN_MENU"

        elif game_state == "CREDITS":
            next_state = credits_screen.handle_event(event)
            if next_state == "MAIN_MENU":
                game_state = "MAIN_MENU"

    # Update & Render layar sesuai state aktif
    if game_state == "MAIN_MENU":
        main_menu.draw(screen)
    elif game_state == "PRE_GAME":
        pre_game.draw(screen)
    elif game_state == "GAMEPLAY":
        gameplay.update(hand_detected, finger_x, finger_y)
        gameplay.draw(screen, hand_detected, finger_x, finger_y)
    elif game_state == "PLAYLIST":
        playlist_screen.draw(screen)
    elif game_state == "SETTINGS":
        settings_screen.draw(screen)
    elif game_state == "CREDITS":
        credits_screen.draw(screen)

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