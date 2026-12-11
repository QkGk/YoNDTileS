import pygame
from screens.layar_dasar import LayarDasar


class CreditsScreen(LayarDasar):
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)
        self.font_title = pygame.font.SysFont("arial", 42, bold=True)
        self.font_text = pygame.font.SysFont("arial", 24)
        self.font_btn = pygame.font.SysFont("arial", 22, bold=True)
        self.back_rect = pygame.Rect(40, self.height - 80, 160, 48)
        self.bg_image = self.muat_background("bgMainMenu.jpg")

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MAIN_MENU"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MAIN_MENU"
        return None

    def draw(self, surface):
        surface.blit(self.bg_image, (0, 0))
        self.gambar_overlay_gelap(surface, alpha=210)

        mouse_pos = pygame.mouse.get_pos()

        title = self.font_title.render("CREDITS", True, (255, 255, 255))
        info1 = self.font_text.render("YoNDTileS — Project Pianoo", True, (0, 200, 255))
        info2 = self.font_text.render("Placeholder — Daftar tim pengembang akan ditambahkan di sini.", True, (185, 195, 210))
        surface.blit(title, (self.width // 2 - title.get_width() // 2, 160))
        surface.blit(info1, (self.width // 2 - info1.get_width() // 2, 235))
        surface.blit(info2, (self.width // 2 - info2.get_width() // 2, 280))

        col = (95, 105, 125) if self.back_rect.collidepoint(mouse_pos) else (70, 78, 95)
        pygame.draw.rect(surface, col, self.back_rect, border_radius=10)
        txt = self.font_btn.render("< BACK", True, (255, 255, 255))
        surface.blit(txt, (self.back_rect.centerx - txt.get_width() // 2, self.back_rect.centery - txt.get_height() // 2))