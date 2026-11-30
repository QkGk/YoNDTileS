import pygame


class CreditsScreen:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.font = pygame.font.Font(None, 52)
        self.font_small = pygame.font.Font(None, 30)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return ("MAIN_MENU", None)
        return None

    def update(self, hand_pos):
        pass

    def draw(self, screen):
        screen.fill((20, 25, 40))
        title = self.font.render("CREDITS", True, (255, 255, 255))
        hint = self.font_small.render("YoNDtileS - Tekan ESC untuk kembali ke Main Menu", True, (180, 180, 180))
        screen.blit(title, (self.width // 2 - title.get_width() // 2, 120))
        screen.blit(hint, (self.width // 2 - hint.get_width() // 2, 200))