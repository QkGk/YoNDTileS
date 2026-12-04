import os
import pygame


class SettingsScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height
        self.font_title = pygame.font.SysFont("arial", 42, bold=True)
        self.font_text = pygame.font.SysFont("arial", 24)
        self.font_btn = pygame.font.SysFont("arial", 22, bold=True)
        self.back_rect = pygame.Rect(40, self.height - 80, 160, 48)

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        bg_path = os.path.join(base_dir, "assets", "images", "bgMainMenu.jpg")
        raw_bg = pygame.image.load(bg_path).convert()
        self.bg_image = pygame.transform.scale(raw_bg, (self.width, self.height))

        self.font_title = pygame.font.SysFont("arial", 42, bold=True)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MAIN_MENU"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MAIN_MENU"
        return None

    def draw(self, surface):
        surface.blit(self.bg_image, (0, 0))
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        surface.blit(overlay, (0, 0))

        mouse_pos = pygame.mouse.get_pos()

        title = self.font_title.render("SETTINGS", True, (255, 255, 255))
        info = self.font_text.render("Placeholder — Pengaturan Audio & Kamera akan ditambahkan di sini.", True, (185, 195, 210))
        surface.blit(title, (self.width // 2 - title.get_width() // 2, 160))
        surface.blit(info, (self.width // 2 - info.get_width() // 2, 240))

        col = (95, 105, 125) if self.back_rect.collidepoint(mouse_pos) else (70, 78, 95)
        pygame.draw.rect(surface, col, self.back_rect, border_radius=10)
        txt = self.font_btn.render("< BACK", True, (255, 255, 255))
        surface.blit(txt, (self.back_rect.centerx - txt.get_width() // 2, self.back_rect.centery - txt.get_height() // 2))