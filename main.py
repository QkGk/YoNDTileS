
import random

# --- Konfigurasi Tile ---
COLUMN_WIDTH = SCREEN_WIDTH // 4
TILE_WIDTH = COLUMN_WIDTH
TILE_HEIGHT = 120
TILE_SPEED = 25

class Tile:
    def __init__(self, column):
        self.column = column
        self.x = column * COLUMN_WIDTH
        self.y = -TILE_HEIGHT
        self.width = TILE_WIDTH
        self.height = TILE_HEIGHT
        self.active = True

    def move(self):
        self.y += TILE_SPEED

    def draw(self, screen):
        pygame.draw.rect(
            screen,
            BLACK,
            (self.x, self.y, self.width, self.height)
        )
