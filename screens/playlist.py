import pygame
from screens.layar_dasar import LayarDasar
import core.musicConfig as musicConfig


class PlaylistScreen(LayarDasar):
    """Child Class untuk halaman pemutar musik (Playlist) dari folder assets/sounds."""

    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)

        # Memuat background lewat method warisan LayarDasar
        self.bg_image = self.muat_background("bgMainMenu.jpg")

        # Palet warna kartu lagu & kontrol
        self.bg_color = (26, 32, 46)
        self.card_color = (42, 52, 74)
        self.card_hover = (58, 72, 102)
        self.card_active = (0, 130, 190)
        self.white = (255, 255, 255)
        self.gray = (180, 190, 205)
        self.cyan = (0, 200, 255)

        self.font_title = pygame.font.SysFont("arial", 40, bold=True)
        self.font_sub = pygame.font.SysFont("arial", 20)
        self.font_song = pygame.font.SysFont("arial", 23, bold=True)
        self.font_btn = pygame.font.SysFont("arial", 22, bold=True)

        self.tracks = []
        self.track_rects = []
        self.current_index = None
        self.is_paused = False

        # Tombol kontrol navigasi bawah (Back, Pause/Resume, Stop)
        self.back_rect = pygame.Rect(40, self.height - 80, 160, 48)
        self.play_pause_rect = pygame.Rect(self.width // 2 - 140, self.height - 80, 135, 48)
        self.stop_rect = pygame.Rect(self.width // 2 + 15, self.height - 80, 135, 48)

        self.refresh_tracks()

    def refresh_tracks(self):
        """Memindai daftar file audio dan menyusun tombol kartu daftar lagu."""
        self.tracks = musicConfig.get_all_sounds()
        self.track_rects = []
        card_w = 600
        card_h = 58
        start_x = (self.width - card_w) // 2
        start_y = 145

        for idx, track in enumerate(self.tracks):
            rect = pygame.Rect(start_x, start_y + idx * 70, card_w, card_h)
            self.track_rects.append((idx, track, rect))

    def _play_track(self, idx):
        """Memutar lagu berdasarkan indeks kartu yang dipilih."""
        track = self.tracks[idx]
        musicConfig.play_audio_file(track["path"], volume=0.85)
        self.current_index = idx
        self.is_paused = False

    def handle_event(self, event):
        """Menangani klik pemilihan lagu, tombol Pause/Resume, Stop, dan tombol Back."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            musicConfig.stop_music()
            self.current_index = None
            return "MAIN_MENU"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, _, rect in self.track_rects:
                if rect.collidepoint(event.pos):
                    self._play_track(idx)
                    return None

            if self.play_pause_rect.collidepoint(event.pos) and self.current_index is not None:
                if self.is_paused:
                    pygame.mixer.music.unpause()
                    self.is_paused = False
                else:
                    pygame.mixer.music.pause()
                    self.is_paused = True

            if self.stop_rect.collidepoint(event.pos):
                musicConfig.stop_music()
                self.current_index = None
                self.is_paused = False

            if self.back_rect.collidepoint(event.pos):
                musicConfig.stop_music()
                self.current_index = None
                self.is_paused = False
                return "MAIN_MENU"

        return None

    def draw(self, surface):
        """Merender tampilan halaman playlist beserta status lagu yang sedang diputar."""
        surface.blit(self.bg_image, (0, 0))
        self.gambar_overlay_gelap(surface, alpha=210)
        mouse_pos = pygame.mouse.get_pos()

        title = self.font_title.render("PLAYLIST LAGU", True, self.white)
        sub = self.font_sub.render("Klik lagu dari folder assets/sounds untuk memutar", True, self.gray)
        surface.blit(title, (self.width // 2 - title.get_width() // 2, 42))
        surface.blit(sub, (self.width // 2 - sub.get_width() // 2, 92))

        if not self.track_rects:
            msg = self.font_song.render("Tidak ada file audio di folder assets/sounds", True, (255, 110, 110))
            surface.blit(msg, (self.width // 2 - msg.get_width() // 2, 240))
        else:
            for idx, track, rect in self.track_rects:
                is_playing = idx == self.current_index
                is_hover = rect.collidepoint(mouse_pos)
                col = self.card_active if is_playing else (self.card_hover if is_hover else self.card_color)

                pygame.draw.rect(surface, col, rect, border_radius=12)
                if is_playing:
                    pygame.draw.rect(surface, self.cyan, rect, width=2, border_radius=12)

                label = self.font_song.render(f"{idx + 1}. {track['title']}", True, self.white)
                surface.blit(label, (rect.x + 22, rect.centery - label.get_height() // 2))

                if is_playing:
                    status = "PAUSED" if self.is_paused else "PLAYING..."
                    st_surf = self.font_sub.render(status, True, self.cyan)
                    surface.blit(st_surf, (rect.right - st_surf.get_width() - 22, rect.centery - st_surf.get_height() // 2))

        # Render tombol kontrol bagian bawah
        back_col = (95, 105, 125) if self.back_rect.collidepoint(mouse_pos) else (70, 78, 95)
        pygame.draw.rect(surface, back_col, self.back_rect, border_radius=10)
        b_txt = self.font_btn.render("< BACK", True, self.white)
        surface.blit(b_txt, (self.back_rect.centerx - b_txt.get_width() // 2, self.back_rect.centery - b_txt.get_height() // 2))

        pp_label = "RESUME" if self.is_paused else "PAUSE"
        pp_col = (0, 165, 220) if self.current_index is not None else (85, 90, 100)
        pygame.draw.rect(surface, pp_col, self.play_pause_rect, border_radius=10)
        pp_txt = self.font_btn.render(pp_label, True, self.white)
        surface.blit(pp_txt, (self.play_pause_rect.centerx - pp_txt.get_width() // 2, self.play_pause_rect.centery - pp_txt.get_height() // 2))

        st_col = (195, 65, 75) if self.current_index is not None else (85, 90, 100)
        pygame.draw.rect(surface, st_col, self.stop_rect, border_radius=10)
        st_txt = self.font_btn.render("STOP", True, self.white)
        surface.blit(st_txt, (self.stop_rect.centerx - st_txt.get_width() // 2, self.stop_rect.centery - st_txt.get_height() // 2))