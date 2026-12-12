import pygame
from screens.layar_dasar import LayarDasar


class MainMenu(LayarDasar):
    """Child Class yang mewarisi LayarDasar untuk menampilkan halaman Menu Utama."""

    def __init__(self, screen_width, screen_height):
        # Memanggil konstruktor kelas induk (LayarDasar)
        super().__init__(screen_width, screen_height)

        # Palet warna teks menu
        self.white = (255, 255, 255)
        self.exit_color = (210, 210, 210)
        self.hover_color = (0, 200, 255)

        # Inisialisasi font judul dan tombol menu
        self.font_title = pygame.font.SysFont("consolas", 72)
        self.font_primary = pygame.font.SysFont("arial", 38, bold=True)
        self.font_secondary = pygame.font.SysFont("arial", 22, bold=True)
        self.font_exit = pygame.font.SysFont("arial", 20, bold=True)

        # Daftar spesifikasi tombol menu
        menu_specs = [
            ("START", "START", 40, 215, self.font_primary, self.white, 0),
            ("PLAYLIST", "PLAYLIST", 40, 268, self.font_primary, self.white, 0),
            ("SETTINGS", "SETTINGS", 40, 365, self.font_secondary, self.white, 0),
            ("CREDITS", "CREDITS", 40, 402, self.font_secondary, self.white, 0),
            ("EXIT", "EXIT GAME", 40, 520, self.font_exit, self.exit_color, 2.5),
        ]

        # Membangun area deteksi klik (Rect) untuk setiap item menu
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

        # Memuat gambar background menggunakan method warisan dari LayarDasar
        self.bg_image = self.muat_background("bgMainMenu.jpg")

    def handle_event(self, event):
        """Override method handle_event untuk mendeteksi klik mouse pada item menu."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for item in self.menu_items:
                if item["rect"].collidepoint(event.pos):
                    return item["action"]
        return None

    def draw(self, surface):
        """Override method draw untuk merender background, judul, dan efek hover menu."""
        surface.blit(self.bg_image, (0, 0))

        # Render judul game di sudut kiri atas
        title_surf = self.font_title.render("YoNDtileS", True, self.white)
        surface.blit(title_surf, (40, 50))

        # Render setiap item menu dengan animasi geser & perubahan warna saat kursor mendekat
        mouse_pos = pygame.mouse.get_pos()
        for item in self.menu_items:
            is_hovered = item["rect"].collidepoint(mouse_pos)
            color = self.hover_color if is_hovered else item["color"]
            offset_x = 8 if is_hovered else 0

            surf = item["font"].render(item["label"], True, color)
            if item["angle"] != 0:
                surf = pygame.transform.rotozoom(surf, item["angle"], 1.0)

            surface.blit(surf, (item["x"] + offset_x, item["y"]))