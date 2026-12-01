import pygame

WHITE = (255, 255, 255)
GRAY = (150, 150, 150)
RED = (255, 80, 80)


class MainMenuScreen:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        self.font_title = pygame.font.SysFont("Courier New", 72, bold=True)
        self.font_menu = pygame.font.SysFont("Trebuchet MS", 42, bold=True)
        self.font_exit = pygame.font.SysFont("Trebuchet MS", 28, bold=True)

        try:
            bg = pygame.image.load("bgMainMenu.jpg")
            self.bg_image = pygame.transform.scale(bg, (width, height))
        except FileNotFoundError:
            self.bg_image = pygame.Surface((width, height))
            self.bg_image.fill((10, 10, 25))

        self.menu_items = {
            "START": {"pos": (80, 280), "rect": None},
            "PLAYLIST": {"pos": (80, 340), "rect": None},
            "SETTINGS": {"pos": (80, 440), "rect": None},
            "CREDITS": {"pos": (80, 490), "rect": None},
            "EXIT GAME": {"pos": (80, 620), "rect": None},
        }

        for key, val in self.menu_items.items():
            font_to_use = self.font_exit if key == "EXIT GAME" else self.font_menu
            text_surface = font_to_use.render(key, True, WHITE)
            text_rect = text_surface.get_rect(topleft=val["pos"])
            text_rect.inflate_ip(20, 10)
            val["rect"] = text_rect

        self.pointer_pos = None
        self.hovered_item = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered_item == "START":
                return ("GAMEPLAY", None)
            elif self.hovered_item == "PLAYLIST":
                return ("PLAYLIST", None)
            elif self.hovered_item == "SETTINGS":
                return ("SETTINGS", None)
            elif self.hovered_item == "CREDITS":
                return ("CREDITS", None)
            elif self.hovered_item == "EXIT GAME":
                return ("QUIT", None)
        return None

    def update(self, hand_pos):
        if hand_pos:
            self.pointer_pos = (int(hand_pos[0] * self.width), int(hand_pos[1] * self.height))
        else:
            self.pointer_pos = None

        active_pointer = self.pointer_pos if self.pointer_pos else pygame.mouse.get_pos()

        self.hovered_item = None
        for name, data in self.menu_items.items():
            if data["rect"].collidepoint(active_pointer):
                self.hovered_item = name

    def draw(self, screen):
        screen.blit(self.bg_image, (0, 0))

        shadow_title = self.font_title.render("YoNDtileS", True, (0, 0, 0))
        title_text = self.font_title.render("YoNDtileS", True, WHITE)
        screen.blit(shadow_title, (78, 98))
        screen.blit(title_text, (80, 95))

        for name, data in self.menu_items.items():
            is_hovered = name == self.hovered_item
            color = RED if (is_hovered and name == "EXIT GAME") else (GRAY if is_hovered else WHITE)
            font_to_use = self.font_exit if name == "EXIT GAME" else self.font_menu
            offset_x = 10 if is_hovered else 0
            text_surface = font_to_use.render(name, True, color)
            screen.blit(text_surface, (data["pos"][0] + offset_x, data["pos"][1]))

        if self.pointer_pos:
            pygame.draw.circle(screen, (0, 255, 0), self.pointer_pos, 15)
            pygame.draw.circle(screen, WHITE, self.pointer_pos, 5)