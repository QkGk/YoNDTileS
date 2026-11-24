import cv2
import mediapipe as mp
import pygame
import sys

pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 1366, 768
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("YoNDtileS - Main Menu")
clock = pygame.time.Clock()

#Warna
WHITE = (255, 255, 255)
GRAY = (150, 150, 150)
RED = (255, 80, 80)
BLUE_TINT = (0, 0, 50, 100)

font_title = pygame.font.SysFont("Courier New", 72, bold=True)
font_menu = pygame.font.SysFont("Trebuchet MS", 42, bold=True)
font_exit = pygame.font.SysFont("Trebuchet MS", 28, bold=True)

try:
    bg_image = pygame.image.load("bgMainMenu.jpg")
    bg_image = pygame.transform.scale(bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
except FileNotFoundError: #fallback
    bg_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    bg_image.fill((10, 10, 25))

cap = cv2.VideoCapture(0) #camera
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)


menu_items = {
    "START": {"pos": (80, 280), "rect": None},
    "PLAYLIST": {"pos": (80, 340), "rect": None},
    "SETTINGS": {"pos": (80, 440), "rect": None},
    "CREDITS": {"pos": (80, 490), "rect": None},
    "EXIT GAME": {"pos": (80, 620), "rect": None}
}

# rect/hitbox
for key, val in menu_items.items():
    font_to_use = font_exit if key == "EXIT GAME" else font_menu
    text_surface = font_to_use.render(key, True, WHITE)
    text_rect = text_surface.get_rect(topleft=val["pos"])
    text_rect.inflate_ip(20, 10) #hitbox luwih gampang di klik
    val["rect"] = text_rect

def draw_menu(hovered_item):
    screen.blit(bg_image, (0, 0))
    # 2. Overlay Kamera (TBD)

    shadow_title = font_title.render("YoNDtileS", True, (0, 0, 0))
    title_text = font_title.render("YoNDtileS", True, WHITE)
    screen.blit(shadow_title, (78, 98))
    screen.blit(title_text, (80, 95))

    # 4. Render Menu Items
    for name, data in menu_items.items():
        is_hovered = (name == hovered_item)
        color = RED if (is_hovered and name == "EXIT GAME") else (GRAY if is_hovered else WHITE)
        font_to_use = font_exit if name == "EXIT GAME" else font_menu
        offset_x = 10 if is_hovered else 0
        text_surface = font_to_use.render(name, True, color)
        screen.blit(text_surface, (data["pos"][0] + offset_x, data["pos"][1]))

# --- GAME LOOP ---
running = True
while running:
    ret, frame = cap.read()
    pointer_pos = None # Koordinat 'tangan' atau 'jari' sebagai mouse
    
    if ret:
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        
        # Deteksi jari
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                index_finger = hand_landmarks.landmark[8] # Landmark 8 adalah ujung jari telunjuk
                pointer_pos = (int(index_finger.x * SCREEN_WIDTH), int(index_finger.y * SCREEN_HEIGHT))

    mouse_pos = pygame.mouse.get_pos()
    active_pointer = pointer_pos if pointer_pos else mouse_pos
    
    hovered_item = None
    for name, data in menu_items.items():
        if data["rect"].collidepoint(active_pointer):
            hovered_item = name

    # C. Event Handler
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hovered_item == "START":
                print("Memulai Game...") #pindah state game
            elif hovered_item == "PLAYLIST":
                print("Membuka Playlist...")
            elif hovered_item == "SETTINGS":
                print("Membuka Settings...")
            elif hovered_item == "CREDITS":
                print("Menampilkan Credits...")
            elif hovered_item == "EXIT GAME":
                running = False

    draw_menu(hovered_item)
    
    if pointer_pos: #render pointer
        pygame.draw.circle(screen, (0, 255, 0), pointer_pos, 15) # Lingkaran hijau penunjuk jari
        pygame.draw.circle(screen, WHITE, pointer_pos, 5)

    pygame.display.flip()
    clock.tick(60)

# Clean Up
cap.release()
cv2.destroyAllWindows()
pygame.quit()
sys.exit()