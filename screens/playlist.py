import pygame
import musicConfig

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_PANEL = (35, 45, 65)
HOVER_PANEL = (55, 75, 110)


class PlaylistScreen:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.font = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 30)

        self.daftar_lagu = musicConfig.get_playlist()
        self.playlist_buttons = []
        self.back_rect = pygame.Rect(40, 40, 140, 45)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return ("MAIN_MENU", None)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return ("MAIN_MENU", None)

            for song_id, btn_rect in self.playlist_buttons:
                if btn_rect.collidepoint(event.pos):
                    return ("GAMEPLAY", song_id)

        return None

    def update(self, hand_pos):
        pass

    def draw(self, screen):
        screen.fill(WHITE)
        mouse_pos = pygame.mouse.get_pos()

        # Tombol Kembali
        back_color = HOVER_PANEL if self.back_rect.collidepoint(mouse_pos) else DARK_PANEL
        pygame.draw.rect(screen, back_color, self.back_rect, border_radius=8)
        back_text = self.font_small.render("< MENU", True, WHITE)
        screen.blit(
            back_text,
            (
                self.back_rect.centerx - back_text.get_width() // 2,
                self.back_rect.centery - back_text.get_height() // 2,
            ),
        )

        # Judul
        judul = self.font.render("PILIH LAGU PIANO", True, BLACK)
        subjudul = self.font_small.render("Klik judul lagu untuk mulai bermain (ESC untuk kembali)", True, (100, 100, 100))
        screen.blit(judul, (self.width // 2 - judul.get_width() // 2, 70))
        screen.blit(subjudul, (self.width // 2 - subjudul.get_width() // 2, 125))

        # Daftar Tombol Lagu
        self.playlist_buttons = []
        for idx, lagu in enumerate(self.daftar_lagu):
            btn_rect = pygame.Rect(self.width // 2 - 250, 195 + idx * 75, 500, 55)
            warna_tombol = HOVER_PANEL if btn_rect.collidepoint(mouse_pos) else DARK_PANEL
            pygame.draw.rect(screen, warna_tombol, btn_rect, border_radius=10)

            teks_lagu = self.font_small.render(f"{idx + 1}. {lagu['title']}", True, WHITE)
            screen.blit(
                teks_lagu,
                (
                    btn_rect.centerx - teks_lagu.get_width() // 2,
                    btn_rect.centery - teks_lagu.get_height() // 2,
                ),
            )
            self.playlist_buttons.append((lagu["id"], btn_rect))