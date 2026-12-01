import pygame
import core.musicConfig as musicConfig


class PreGameScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height

        self.bg_color = (210, 210, 210)
        self.panel_color = (42, 52, 74)
        self.panel_hover = (58, 72, 102)
        self.panel_selected = (0, 130, 190)
        self.accent_cyan = (0, 200, 255)
        self.green_btn = (0, 185, 95)
        self.green_hover = (20, 215, 115)
        self.disabled_btn = (90, 95, 105)
        self.back_btn_color = (70, 78, 95)
        self.back_btn_hover = (95, 105, 125)
        self.white = (255, 255, 255)
        self.gray = (185, 195, 210)

        self.font_title = pygame.font.SysFont("arial", 40, bold=True)
        self.font_sub = pygame.font.SysFont("arial", 20)
        self.font_song = pygame.font.SysFont("arial", 24, bold=True)
        self.font_btn = pygame.font.SysFont("arial", 24, bold=True)

        self.songs = []
        self.selected_song_id = None
        self.song_cards = []

        # Tombol BACK (pojok kiri bawah) & START (pojok kanan bawah)
        self.back_rect = pygame.Rect(40, self.height - 85, 160, 52)
        self.start_rect = pygame.Rect(self.width - 230, self.height - 85, 190, 52)

        self.refresh_songs()

    def refresh_songs(self):
        """Memuat ulang daftar lagu yang tersedia."""
        self.songs = musicConfig.get_playlist()
        if self.songs and self.selected_song_id is None:
            self.selected_song_id = self.songs[0]["id"]

        self.song_cards = []
        card_w = 560
        card_h = 62
        start_x = (self.width - card_w) // 2
        start_y = 155

        for idx, song in enumerate(self.songs):
            rect = pygame.Rect(start_x, start_y + idx * 78, card_w, card_h)
            self.song_cards.append((song, rect))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return ("MAIN_MENU", None)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Klik kartu lagu
            for song, rect in self.song_cards:
                if rect.collidepoint(event.pos):
                    self.selected_song_id = song["id"]
                    return (None, None)

            # Klik tombol BACK
            if self.back_rect.collidepoint(event.pos):
                return ("MAIN_MENU", None)

            # Klik tombol START di pojok kanan bawah
            if self.start_rect.collidepoint(event.pos) and self.selected_song_id is not None:
                return ("START_GAME", self.selected_song_id)

        return (None, None)

    def draw(self, surface):
        surface.fill(self.bg_color)
        mouse_pos = pygame.mouse.get_pos()

        # Header
        title = self.font_title.render("PRE-GAME : PILIH LAGU", True, self.white)
        sub = self.font_sub.render("Pilih lagu yang ingin dimainkan, lalu tekan START di pojok kanan bawah", True, self.gray)
        surface.blit(title, (self.width // 2 - title.get_width() // 2, 48))
        surface.blit(sub, (self.width // 2 - sub.get_width() // 2, 100))

        # Daftar kartu lagu
        if not self.song_cards:
            empty_txt = self.font_song.render("Tidak ada file lagu ditemukan di assets/sounds", True, (255, 100, 100))
            surface.blit(empty_txt, (self.width // 2 - empty_txt.get_width() // 2, 250))
        else:
            for idx, (song, rect) in enumerate(self.song_cards):
                is_selected = song["id"] == self.selected_song_id
                is_hover = rect.collidepoint(mouse_pos)

                if is_selected:
                    bg = self.panel_selected
                elif is_hover:
                    bg = self.panel_hover
                else:
                    bg = self.panel_color

                pygame.draw.rect(surface, bg, rect, border_radius=12)
                if is_selected:
                    pygame.draw.rect(surface, self.accent_cyan, rect, width=3, border_radius=12)

                label = self.font_song.render(f"{idx + 1}. {song['title']}", True, self.white)
                surface.blit(label, (rect.x + 24, rect.centery - label.get_height() // 2))

                if is_selected:
                    badge = self.font_sub.render("DIPILIH", True, self.accent_cyan)
                    surface.blit(badge, (rect.right - badge.get_width() - 24, rect.centery - badge.get_height() // 2))

        # Tombol BACK (pojok kiri bawah)
        back_col = self.back_btn_hover if self.back_rect.collidepoint(mouse_pos) else self.back_btn_color
        pygame.draw.rect(surface, back_col, self.back_rect, border_radius=10)
        back_txt = self.font_btn.render("< BACK", True, self.white)
        surface.blit(back_txt, (self.back_rect.centerx - back_txt.get_width() // 2, self.back_rect.centery - back_txt.get_height() // 2))

        # Tombol START (pojok kanan bawah)
        if self.selected_song_id is not None:
            start_col = self.green_hover if self.start_rect.collidepoint(mouse_pos) else self.green_btn
        else:
            start_col = self.disabled_btn

        pygame.draw.rect(surface, start_col, self.start_rect, border_radius=10)
        start_txt = self.font_btn.render("START >", True, self.white)
        surface.blit(start_txt, (self.start_rect.centerx - start_txt.get_width() // 2, self.start_rect.centery - start_txt.get_height() // 2))