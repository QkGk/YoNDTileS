import os
import pygame


class MainMenu:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height

        # Warna teks & gradasi abu-abu (sesuai wireframe awal tanpa background gambar)
        self.white = (255, 255, 255)
        self.exit_color = (210, 210, 210)
        self.hover_color = (0, 200, 255)

        # Font (otomatis fallback ke font default jika font sistem tidak tersedia)
        self.font_title = pygame.font.SysFont("consolas", 72)
        self.font_primary = pygame.font.SysFont("arial", 38, bold=True)
        self.font_secondary = pygame.font.SysFont("arial", 22, bold=True)
        self.font_exit = pygame.font.SysFont("arial", 20, bold=True)

        # Konfigurasi item menu: (action, label, posisi_x, posisi_y, font, warna_normal, sudut_miring)
        menu_specs = [
            ("START", "START", 40, 215, self.font_primary, self.white, 0),
            ("PLAYLIST", "PLAYLIST", 40, 268, self.font_primary, self.white, 0),
            ("SETTINGS", "SETTINGS", 40, 365, self.font_secondary, self.white, 0),
            ("CREDITS", "CREDITS", 40, 402, self.font_secondary, self.white, 0),
            ("EXIT", "EXIT GAME", 40, 520, self.font_exit, self.exit_color, 2.5),
        ]

        self.menu_items = []
        for action, label, x, y, font, color, angle in menu_specs:
            surf = font.render(label, True, color)
            if angle != 0:
                surf = pygame.transform.rotozoom(surf, angle, 1.0)
            rect = surf.get_rect(topleft=(x, y))
            self.menu_items.append({
                "action": action,
                "label": label,
                "x": x,
                "y": y,
                "font": font,
                "color": color,
                "angle": angle,
                "rect": rect,
            })

        # Pre-render gradasi background agar ringan (60 FPS)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        bg_path = os.path.join(base_dir, "assets", "images", "bgMainMenu.jpg")  # Sesuaikan nama file .jpg
        raw_bg = pygame.image.load(bg_path).convert()
        self.bg_image = pygame.transform.scale(raw_bg, (self.width, self.height))

    def _create_gradient_surface(self):
        """Membuat gradasi abu-abu horizontal (gelap di kiri, terang di kanan)."""
        surface = pygame.Surface((self.width, self.height))
        left_color = (52, 52, 52)
        mid_color = (160, 160, 160)
        right_color = (176, 176, 176)
        transition_end = int(self.width * 0.30)

        for x in range(self.width):
            if x < transition_end:
                ratio = x / transition_end
                c1, c2 = left_color, mid_color
            else:
                ratio = (x - transition_end) / max(1, (self.width - transition_end))
                c1, c2 = mid_color, right_color

            r = int(c1[0] + (c2[0] - c1[0]) * ratio)
            g = int(c1[1] + (c2[1] - c1[1]) * ratio)
            b = int(c1[2] + (c2[2] - c1[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (x, 0), (x, self.height))

        return surface

    def handle_event(self, event):
        """Mengembalikan nama aksi saat teks menu diklik."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for item in self.menu_items:
                if item["rect"].collidepoint(event.pos):
                    return item["action"]
        return None

    def draw(self, surface):
        # 1. Gambar background gradasi abu-abu
        surface.blit(self.bg_image, (0, 0))

        # 2. Gambar judul kiri atas: YoNDtileS
        title_surf = self.font_title.render("YoNDtileS", True, self.white)
        surface.blit(title_surf, (40, 50))

        # 3. Gambar item menu + efek hover saat kursor diarahkan ke teks
        mouse_pos = pygame.mouse.get_pos()
        for item in self.menu_items:
            is_hovered = item["rect"].collidepoint(mouse_pos)
            color = self.hover_color if is_hovered else item["color"]
            offset_x = 8 if is_hovered else 0

            surf = item["font"].render(item["label"], True, color)
            if item["angle"] != 0:
                surf = pygame.transform.rotozoom(surf, item["angle"], 1.0)

            surface.blit(surf, (item["x"] + offset_x, item["y"]))