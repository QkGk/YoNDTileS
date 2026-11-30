import os
import math
import cv2
import pygame

# ==========================================
# KONSTANTA (disamakan dengan main.py)
# ==========================================
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "assets", "images")

# Ganti nama file sesuai gambar yang kamu taruh di assets/images
BACKGROUND_FILE = "pregame_bg.png"
BACK_ICON_FILE = "back.png"
START_FILE = None  # opsional, kalau tombol START berupa gambar

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
CYAN = (60, 200, 230)
CARD_COLOR = (12, 30, 60)
CARD_SELECTED = (18, 50, 95)
CARD_BORDER = (40, 110, 190)
THUMB_COLOR = (22, 62, 100)

HEADER_HEIGHT = 80
LIST_WIDTH = 400
CARD_HEIGHT = 110
CARD_GAP = 20
CARD_PADDING_X = 20

DWELL_TIME = 1.0        # detik menahan jari di tombol/kartu agar "klik"
SCROLL_ZONE = 70        # area (px) di tepi atas/bawah list untuk scroll pakai jari
SCROLL_SPEED = 8

TRACKS = [
    {"title": "NEON DRIFT",    "subtitle": "Sub-title", "info": "02:30 / 120 BPM / Synthwave"},
    {"title": "AFTER HOURS",   "subtitle": "Sub-title", "info": "02:45 / 110 BPM / Lo-fi"},
    {"title": "MIDNIGHT RUN",  "subtitle": "Sub-title", "info": "03:00 / 128 BPM / Electro"},
    {"title": "PULSE DRIVE",   "subtitle": "Sub-title", "info": "02:20 / 140 BPM / Techno"},
    {"title": "Track 05",      "subtitle": "Sub-title", "info": "Track length / BPM / Genre"},
    {"title": "Track 06",      "subtitle": "Sub-title", "info": "Track length / BPM / Genre"},
]


# ==========================================
# HELPER
# ==========================================
def load_image(filename, size=None):
    """Load gambar dari assets/images. Return None kalau tidak ketemu."""
    if not filename:
        return None
    path = os.path.join(IMAGE_DIR, filename)
    try:
        img = pygame.image.load(path).convert_alpha()
        if size:
            img = pygame.transform.smoothscale(img, size)
        return img
    except (pygame.error, FileNotFoundError):
        return None


def make_gradient_background(width, height):
    """Background cadangan (langit malam) kalau gambar belum ada."""
    surf = pygame.Surface((width, height))
    top = (5, 10, 35)
    bottom = (30, 100, 180)
    for y in range(height):
        t = y / height
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (width, y))
    pygame.draw.circle(surf, (230, 230, 255), (width - 200, 130), 12)
    pygame.draw.circle(surf, (10, 20, 50), (width - 195, 127), 11)
    return surf


def draw_dwell_ring(screen, pos, progress):
    """Lingkaran progress di sekitar jari saat menahan untuk klik."""
    if progress <= 0:
        return
    rect = pygame.Rect(0, 0, 44, 44)
    rect.center = pos
    end_angle = -math.pi / 2 + progress * 2 * math.pi
    pygame.draw.arc(screen, CYAN, rect, -math.pi / 2, end_angle, 5)


# ==========================================
# LAYAR PRE-GAME
# ==========================================
class PreGame:
    def __init__(self, screen):
        self.screen = screen
        self.title_font = pygame.font.Font(None, 34)
        self.sub_font = pygame.font.Font(None, 24)
        self.info_font = pygame.font.Font(None, 18)
        self.num_font = pygame.font.Font(None, 20)
        self.start_font = pygame.font.Font(None, 80)

        # Background
        bg = load_image(BACKGROUND_FILE)
        if bg:
            self.background = pygame.transform.smoothscale(
                bg.convert(), (SCREEN_WIDTH, SCREEN_HEIGHT)
            )
        else:
            self.background = make_gradient_background(SCREEN_WIDTH, SCREEN_HEIGHT)

        self.back_icon = load_image(BACK_ICON_FILE, (50, 50))
        self.start_img = load_image(START_FILE)

        # Area
        self.list_rect = pygame.Rect(
            0, HEADER_HEIGHT, LIST_WIDTH, SCREEN_HEIGHT - HEADER_HEIGHT
        )
        self.back_center = (55, HEADER_HEIGHT // 2)
        self.back_radius = 26
        self.start_points = [
            (640, 520), (SCREEN_WIDTH, 520),
            (SCREEN_WIDTH, SCREEN_HEIGHT), (560, SCREEN_HEIGHT),
        ]
        self.start_rect = pygame.Rect(560, 520, SCREEN_WIDTH - 560, 80)

        # State
        self.selected = 0
        self.scroll = 0
        content_h = len(TRACKS) * (CARD_HEIGHT + CARD_GAP) + CARD_GAP
        self.max_scroll = max(0, content_h - self.list_rect.height)

        # Dwell (klik pakai jari)
        self.dwell_target = None
        self.dwell_start = 0

    # ---------- posisi kartu ----------
    def card_rect(self, i):
        y = (self.list_rect.top + CARD_GAP
             + i * (CARD_HEIGHT + CARD_GAP) - self.scroll)
        return pygame.Rect(CARD_PADDING_X, y, LIST_WIDTH - 2 * CARD_PADDING_X, CARD_HEIGHT)

    # ---------- hit test ----------
    def target_at(self, pos):
        """Return target di posisi pos: ('back',) ('start',) ('track', i) atau None."""
        px, py = pos
        if math.hypot(px - self.back_center[0], py - self.back_center[1]) <= self.back_radius:
            return ("back", None)
        if self.start_rect.collidepoint(pos) and self._in_start_poly(pos):
            return ("start", None)
        if self.list_rect.collidepoint(pos):
            for i in range(len(TRACKS)):
                if self.card_rect(i).collidepoint(pos):
                    return ("track", i)
        return None

    def _in_start_poly(self, pos):
        # tepi kiri miring: dari (560,600) ke (640,520)
        px, py = pos
        x_edge = 560 + (SCREEN_HEIGHT - py)
        return px >= x_edge

    # ---------- scroll ----------
    def scroll_by(self, amount):
        self.scroll = max(0, min(self.max_scroll, self.scroll + amount))

    def hand_scroll(self, pos):
        """Scroll otomatis saat jari di tepi atas/bawah area list."""
        if not self.list_rect.collidepoint(pos):
            return
        if pos[1] < self.list_rect.top + SCROLL_ZONE:
            self.scroll_by(-SCROLL_SPEED)
        elif pos[1] > self.list_rect.bottom - SCROLL_ZONE:
            self.scroll_by(SCROLL_SPEED)

    # ---------- aksi ----------
    def activate(self, target):
        """Return hasil layar kalau aksi mengakhiri pre-game, selain itu None."""
        kind, idx = target
        if kind == "back":
            return ("back", None)
        if kind == "start":
            return ("start", self.selected)
        if kind == "track":
            self.selected = idx
        return None

    # ---------- gambar ----------
    def draw(self, pointer, hover, dwell_progress):
        screen = self.screen
        screen.blit(self.background, (0, 0))

        # Header hitam dengan sisi miring
        pygame.draw.polygon(
            screen, BLACK,
            [(0, 0), (520, 0), (440, HEADER_HEIGHT), (0, HEADER_HEIGHT)]
        )
        pygame.draw.line(screen, (90, 100, 130), (520, 0), (440, HEADER_HEIGHT), 1)

        # Tombol back
        if self.back_icon:
            screen.blit(self.back_icon, self.back_icon.get_rect(center=self.back_center))
        else:
            pygame.draw.circle(screen, WHITE, self.back_center, self.back_radius)
            cx, cy = self.back_center
            pygame.draw.lines(
                screen, BLACK, False,
                [(cx + 5, cy - 11), (cx - 6, cy), (cx + 5, cy + 11)], 4
            )

        # Playlist (di-clip supaya tidak keluar area)
        screen.set_clip(self.list_rect)
        for i, track in enumerate(TRACKS):
            r = self.card_rect(i)
            if r.bottom < self.list_rect.top or r.top > self.list_rect.bottom:
                continue
            is_sel = i == self.selected
            is_hover = hover == ("track", i)
            color = CARD_SELECTED if (is_sel or is_hover) else CARD_COLOR
            pygame.draw.rect(screen, color, r)
            pygame.draw.rect(screen, CARD_BORDER if is_sel else (25, 60, 110), r, 2 if is_sel else 1)

            thumb = pygame.Rect(r.x + 15, r.y + 20, 70, 70)
            pygame.draw.rect(screen, THUMB_COLOR, thumb)
            pygame.draw.rect(screen, CARD_BORDER, thumb, 1)

            tx = thumb.right + 20
            screen.blit(self.title_font.render(track["title"], True, WHITE), (tx, r.y + 14))
            screen.blit(self.sub_font.render(track["subtitle"], True, (200, 215, 235)), (tx, r.y + 48))
            screen.blit(self.info_font.render(track["info"], True, CYAN), (tx, r.y + 82))
            num = self.num_font.render(f"{i + 1:02d}", True, (170, 190, 220))
            screen.blit(num, (r.right - num.get_width() - 12, r.y + 10))
        screen.set_clip(None)

        # Tombol START
        start_color = (25, 25, 45) if hover == ("start", None) else (8, 8, 20)
        pygame.draw.polygon(screen, start_color, self.start_points)
        pygame.draw.polygon(screen, (120, 130, 170), self.start_points, 1)
        if self.start_img:
            screen.blit(self.start_img, self.start_img.get_rect(center=self.start_rect.center))
        else:
            label = self.start_font.render("START >>", True, WHITE)
            screen.blit(label, label.get_rect(center=(self.start_rect.centerx + 30, self.start_rect.centery)))

        # Pointer (jari / mouse)
        if pointer:
            pygame.draw.circle(screen, (255, 0, 0), pointer, 12)
            draw_dwell_ring(screen, pointer, dwell_progress)

    # ---------- loop utama ----------
    def run(self, clock, cap=None, hands=None, mp_hands=None, mp_draw=None):
        """
        Jalankan layar pre-game.
        Return: ("start", index_lagu) | ("back", None) | ("quit", None)
        Kalau cap & hands diberikan, jari telunjuk dipakai sebagai kursor
        (tahan 1 detik untuk klik). Mouse tetap bisa dipakai.
        """
        last_mouse = None

        while True:
            now = pygame.time.get_ticks() / 1000.0
            pointer = None
            use_hand = False

            # --- input webcam ---
            if cap is not None and hands is not None:
                ok, frame = cap.read()
                if ok:
                    frame = cv2.flip(frame, 1)
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    res = hands.process(rgb)
                    if res.multi_hand_landmarks:
                        lm = res.multi_hand_landmarks[0]
                        tip = lm.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                        pointer = (
                            max(0, min(SCREEN_WIDTH - 1, int(tip.x * SCREEN_WIDTH))),
                            max(0, min(SCREEN_HEIGHT - 1, int(tip.y * SCREEN_HEIGHT))),
                        )
                        use_hand = True
                        if mp_draw is not None:
                            mp_draw.draw_landmarks(frame, lm, mp_hands.HAND_CONNECTIONS)
                    cv2.imshow("Webcam Hand Tracking", frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        return ("quit", None)

            # --- event pygame (mouse) ---
            clicked = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return ("quit", None)
                if event.type == pygame.MOUSEWHEEL:
                    self.scroll_by(-event.y * 40)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    clicked = True
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return ("back", None)
                    if event.key == pygame.K_RETURN:
                        return ("start", self.selected)
                    if event.key == pygame.K_DOWN:
                        self.selected = min(len(TRACKS) - 1, self.selected + 1)
                    if event.key == pygame.K_UP:
                        self.selected = max(0, self.selected - 1)

            mouse_pos = pygame.mouse.get_pos()
            if not use_hand:
                if mouse_pos != last_mouse or clicked:
                    pointer = mouse_pos
                last_mouse = mouse_pos
                if pointer is None:
                    pointer = mouse_pos

            hover = self.target_at(pointer) if pointer else None

            # Klik mouse
            if clicked and not use_hand and hover:
                result = self.activate(hover)
                if result:
                    return result

            # Dwell klik pakai jari + scroll pakai jari
            dwell_progress = 0
            if use_hand:
                self.hand_scroll(pointer)
                if hover and hover != self.dwell_target:
                    self.dwell_target = hover
                    self.dwell_start = now
                elif not hover:
                    self.dwell_target = None
                if self.dwell_target:
                    dwell_progress = min(1.0, (now - self.dwell_start) / DWELL_TIME)
                    if dwell_progress >= 1.0:
                        result = self.activate(self.dwell_target)
                        self.dwell_target = None
                        if result:
                            return result
            else:
                self.dwell_target = None

            self.draw(pointer, hover, dwell_progress)
            pygame.display.flip()
            clock.tick(60)


def pre_game_screen(screen, clock, cap=None, hands=None, mp_hands=None, mp_draw=None):
    """Fungsi praktis untuk dipanggil dari main.py."""
    return PreGame(screen).run(clock, cap, hands, mp_hands, mp_draw)

#tes