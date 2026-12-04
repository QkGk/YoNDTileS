import cv2
import mediapipe as mp
import pygame
import core.musicConfig as musicConfig

from screens.main_menu import MainMenu
from screens.pre_game import PreGameScreen
from screens.gameplay import GameplayScreen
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

# Ukuran & Posisi Webcam di Pojok Kanan Atas (untuk layar selain Gameplay)
CAM_WIDTH = 180
CAM_HEIGHT = 135
CAM_X = SCREEN_WIDTH - CAM_WIDTH - 10
CAM_Y = 10

# Inisialisasi semua screen
main_menu = MainMenu(SCREEN_WIDTH, SCREEN_HEIGHT)
pre_game = PreGameScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
gameplay = GameplayScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
playlist_screen = PlaylistScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
settings_screen = SettingsScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
credits_screen = CreditsScreen(SCREEN_WIDTH, SCREEN_HEIGHT)

# Ambil koordinat area permainan dari GameplayScreen (aman untuk versi baru maupun lama)
AREA_W = getattr(gameplay, "game_area_w", getattr(gameplay, "game_area_width", 560))
AREA_X = getattr(gameplay, "game_area_x", getattr(gameplay, "scoreboard_width", 220))

game_state = "MAIN_MENU"
previous_state = "MAIN_MENU"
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
            finger_x = int(index_tip.x * AREA_W) + AREA_X
            finger_y = int(index_tip.y * SCREEN_HEIGHT)
            hand_detected = True
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # Konversi frame OpenCV (setelah draw_landmarks) ke Pygame Surface
    cam_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    cam_full_surface = pygame.surfarray.make_surface(cam_rgb.swapaxes(0, 1))

    # Event Handler berdasarkan state aktif
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_q:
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
                previous_state = "MAIN_MENU"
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
                if hasattr(settings_screen, "get_effective_music_volume"):
                    gameplay.music_volume = settings_screen.get_effective_music_volume()
                gameplay.start_song(song_id)
                game_state = "GAMEPLAY"

        elif game_state == "GAMEPLAY":
            next_state = gameplay.handle_event(event)
            if next_state == "SETTINGS":
                previous_state = "GAMEPLAY"
                game_state = "SETTINGS"
            elif next_state == "PRE_GAME":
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
            if next_state in ("MAIN_MENU", "BACK") or (isinstance(next_state, tuple) and next_state[0] == "MAIN_MENU"):
                if hasattr(settings_screen, "get_effective_music_volume"):
                    gameplay.music_volume = settings_screen.get_effective_music_volume()
                game_state = previous_state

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
        try:
            gameplay.draw(screen, hand_detected, finger_x, finger_y, webcam_surface=cam_full_surface)
        except TypeError:
            gameplay.draw(screen, hand_detected, finger_x, finger_y)
    elif game_state == "PLAYLIST":
        playlist_screen.draw(screen)
    elif game_state == "SETTINGS":
        settings_screen.draw(screen)
    elif game_state == "CREDITS":
        credits_screen.draw(screen)

    # Tampilkan preview webcam pojok kanan atas pada layar selain Gameplay
    if game_state != "GAMEPLAY":
        cam_small = pygame.transform.smoothscale(cam_full_surface, (CAM_WIDTH, CAM_HEIGHT))
        border_color = (0, 220, 120) if hand_detected else (0, 180, 255)
        pygame.draw.rect(
            screen,
            border_color,
            (CAM_X - 2, CAM_Y - 2, CAM_WIDTH + 4, CAM_HEIGHT + 4),
            border_radius=4,
        )
        screen.blit(cam_small, (CAM_X, CAM_Y))

    pygame.display.flip()
    clock.tick(60)

musicConfig.stop_music()
cap.release()
hands.close()
pygame.quit()