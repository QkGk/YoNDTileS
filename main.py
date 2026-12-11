import sys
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


def main():
    # 1. Inisialisasi Pygame & Audio Mixer
    pygame.mixer.pre_init(44100, -16, 2, 2048)
    pygame.init()

    SCREEN_WIDTH = 1000
    SCREEN_HEIGHT = 600
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("YoNDTileS")
    clock = pygame.time.Clock()

    # 2. Setup MediaPipe Hand Tracking & Webcam
    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )
    cap = cv2.VideoCapture(0)

    # 3. Instansiasi Semua Layar (Child Class dari LayarDasar)
    screens = {
        "MAIN_MENU": MainMenu(SCREEN_WIDTH, SCREEN_HEIGHT),
        "PRE_GAME": PreGameScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "GAMEPLAY": GameplayScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "PLAYLIST": PlaylistScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "SETTINGS": SettingsScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "CREDITS": CreditsScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
    }

    current_state = "MAIN_MENU"
    previous_state = "MAIN_MENU"
    running = True

    while running:
        # --- A. Proses Webcam & Deteksi Jari Telunjuk ---
        hand_detected = False
        finger_x, finger_y = 0, 0
        webcam_surface = None

        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = hands.process(rgb_frame)

                if results.multi_hand_landmarks:
                    hand_detected = True
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Landmark 8 = ujung jari telunjuk (INDEX_FINGER_TIP)
                        index_tip = hand_landmarks.landmark[8]
                        finger_x = int(index_tip.x * SCREEN_WIDTH)
                        finger_y = int(index_tip.y * SCREEN_HEIGHT)
                        mp_draw.draw_landmarks(rgb_frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                webcam_surface = pygame.surfarray.make_surface(rgb_frame.swapaxes(0, 1))

        active_screen = screens[current_state]

        # --- B. Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            action = active_screen.handle_event(event)
            if not action:
                continue

            if isinstance(action, tuple):
                next_state, payload = action
                if next_state == "START_GAME" and payload:
                    volumes = screens["SETTINGS"].get_volumes()
                    screens["GAMEPLAY"].music_volume = volumes["music"]
                    screens["GAMEPLAY"].start_song(payload)
                    current_state = "GAMEPLAY"
                elif next_state == "MAIN_MENU":
                    current_state = "MAIN_MENU"

            elif isinstance(action, str):
                if action == "EXIT":
                    running = False
                    break
                elif action == "START":
                    screens["PRE_GAME"].refresh_songs()
                    current_state = "PRE_GAME"
                elif action == "PLAYLIST":
                    screens["PLAYLIST"].refresh_tracks()
                    current_state = "PLAYLIST"
                elif action == "SETTINGS":
                    previous_state = current_state
                    current_state = "SETTINGS"
                elif action == "MAIN_MENU":
                    if current_state == "SETTINGS" and previous_state == "GAMEPLAY":
                        volumes = screens["SETTINGS"].get_volumes()
                        screens["GAMEPLAY"].music_volume = volumes["music"]
                        current_state = "GAMEPLAY"
                        previous_state = "MAIN_MENU"
                    else:
                        current_state = "MAIN_MENU"
                elif action in screens:
                    current_state = action

        # --- C. Update & Render Layar Aktif (Polymorphism) ---
        if current_state == "GAMEPLAY":
            screens["GAMEPLAY"].update(hand_detected, finger_x, finger_y)
            screens["GAMEPLAY"].draw(screen, hand_detected, finger_x, finger_y, webcam_surface)
        else:
            active_screen.update()
            active_screen.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    # --- D. Cleanup Resource ---
    musicConfig.stop_music()
    if cap.isOpened():
        cap.release()
    hands.close()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()