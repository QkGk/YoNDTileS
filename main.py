import sys
import cv2
import mediapipe as mp
import pygame

# Mengimpor modul konfigurasi audio dan seluruh kelas layar (Child Class dari LayarDasar)
import core.musicConfig as musicConfig
from screens.main_menu import MainMenu
from screens.pre_game import PreGameScreen
from screens.gameplay import GameplayScreen
from screens.playlist import PlaylistScreen
from screens.settings import SettingsScreen
from screens.credits import CreditsScreen


def main():
    # 1. Inisialisasi Pygame dan sistem audio mixer
    pygame.mixer.pre_init(44100, -16, 2, 2048)
    pygame.init()

    # Pengaturan ukuran jendela utama aplikasi (1000x600 piksel)
    SCREEN_WIDTH = 1000
    SCREEN_HEIGHT = 600
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("YoNDTileS")
    clock = pygame.time.Clock()

    # 2. Konfigurasi MediaPipe Hands untuk deteksi jari secara real-time melalui webcam
    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        max_num_hands=1,               # Maksimal mendeteksi 1 tangan
        min_detection_confidence=0.7,  # Ambang batas kepercayaan deteksi tangan
        min_tracking_confidence=0.7,   # Ambang batas kepercayaan pelacakan gerakan
    )
    cap = cv2.VideoCapture(0)          # Membuka kamera utama (indeks 0)

    # 3. Instansiasi objek setiap layar (semuanya merupakan turunan/Child Class dari LayarDasar)
    screens = {
        "MAIN_MENU": MainMenu(SCREEN_WIDTH, SCREEN_HEIGHT),
        "PRE_GAME": PreGameScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "GAMEPLAY": GameplayScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "PLAYLIST": PlaylistScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "SETTINGS": SettingsScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
        "CREDITS": CreditsScreen(SCREEN_WIDTH, SCREEN_HEIGHT),
    }

    current_state = "MAIN_MENU"    # Status layar yang sedang aktif ditampilkan
    previous_state = "MAIN_MENU"   # Menyimpan status layar sebelumnya (untuk navigasi kembali dari Settings)
    running = True

    # Loop utama permainan (berjalan terus selama aplikasi terbuka)
    while running:
        # --- A. Pengambilan Gambar Webcam & Pelacakan Ujung Jari Telunjuk ---
        hand_detected = False
        finger_x, finger_y = 0, 0
        webcam_surface = None

        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                # Membalik frame secara horizontal agar gerakan seperti cermin (mirror)
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = hands.process(rgb_frame)

                # Jika tangan terdeteksi, ambil koordinat landmark ke-8 (ujung jari telunjuk)
                if results.multi_hand_landmarks:
                    hand_detected = True
                    for hand_landmarks in results.multi_hand_landmarks:
                        index_tip = hand_landmarks.landmark[8]
                        finger_x = int(index_tip.x * SCREEN_WIDTH)
                        finger_y = int(index_tip.y * SCREEN_HEIGHT)
                        # Menggambar kerangka tulang tangan pada tampilan preview kamera
                        mp_draw.draw_landmarks(rgb_frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Mengonversi array gambar OpenCV menjadi Surface Pygame untuk ditampilkan di HUD
                webcam_surface = pygame.surfarray.make_surface(rgb_frame.swapaxes(0, 1))

        # Mengambil objek layar yang sedang aktif berdasarkan state saat ini
        active_screen = screens[current_state]

        # --- B. Penanganan Input / Event (Polymorphism pada handle_event) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            # Memanggil method handle_event() milik layar yang sedang aktif
            action = active_screen.handle_event(event)
            if not action:
                continue

            # Jika layar mengembalikan tuple (misal dari PreGameScreen: ("START_GAME", song_id))
            if isinstance(action, tuple):
                next_state, payload = action
                if next_state == "START_GAME" and payload:
                    # Sinkronkan volume dari SettingsScreen ke GameplayScreen sebelum lagu dimulai
                    volumes = screens["SETTINGS"].get_volumes()
                    screens["GAMEPLAY"].music_volume = volumes["music"]
                    screens["GAMEPLAY"].start_song(payload)
                    current_state = "GAMEPLAY"
                elif next_state == "MAIN_MENU":
                    current_state = "MAIN_MENU"

            # Jika layar mengembalikan string perintah perpindahan halaman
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
                    # Jika Settings dibuka dari menu Pause Gameplay, tombol Back kembali ke Gameplay
                    if current_state == "SETTINGS" and previous_state == "GAMEPLAY":
                        volumes = screens["SETTINGS"].get_volumes()
                        screens["GAMEPLAY"].music_volume = volumes["music"]
                        current_state = "GAMEPLAY"
                        previous_state = "MAIN_MENU"
                    else:
                        current_state = "MAIN_MENU"
                elif action in screens:
                    current_state = action

        # --- C. Pembaruan Logika & Rendering Layar (Polymorphism pada update & draw) ---
        if current_state == "GAMEPLAY":
            screens["GAMEPLAY"].update(hand_detected, finger_x, finger_y)
            screens["GAMEPLAY"].draw(screen, hand_detected, finger_x, finger_y, webcam_surface)
        else:
            active_screen.update()
            active_screen.draw(screen)

        pygame.display.flip()  # Memperbarui seluruh tampilan layar
        clock.tick(60)         # Membatasi kecepatan frame maksimal 60 FPS

    # --- D. Pembersihan Resource Saat Aplikasi Ditutup ---
    musicConfig.stop_music()
    if cap.isOpened():
        cap.release()
    hands.close()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()