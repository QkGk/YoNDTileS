import os
import pygame
from screens.layar_dasar import LayarDasar


class AudioSlider:
    """Kelas komponen UI slider interaktif untuk mengatur persentase volume audio."""

    def __init__(self, track_start, track_end, top, title, description, initial_value, fonts, colors, handle_img=None):
        # Menyimpan koordinat batas kiri, kanan, lebar jalur slider, dan posisi vertikal
        self.track_start = track_start
        self.track_end = track_end
        self.track_width = track_end - track_start
        self.top = top

        # Menyimpan teks judul dan deskripsi opsi pengaturan
        self.title = title
        self.description = description
<<<<<<< Updated upstream
=======

        # Encapsulation: nilai persentase disimpan sebagai atribut private dan diinisialisasi lewat setter
        self.__value = 0
>>>>>>> Stashed changes
        self.value = initial_value

        # Menyimpan referensi font, palet warna, gambar handle opsional, dan status drag mouse
        self.fonts = fonts
        self.colors = colors
        self.handle_img = handle_img
        self.dragging = False

<<<<<<< Updated upstream
        # Area deteksi klik dan geser (drag) pada batang slider
=======
        # Area hitbox klik di sekitar garis slider agar mudah diklik/digeser oleh pengguna
>>>>>>> Stashed changes
        self.hit_rect = pygame.Rect(
            track_start - 16,
            top + 75,
            self.track_width + 32,
            40,
        )

<<<<<<< Updated upstream
    def _value_to_x(self):
        """Mengonversi nilai persentase (0-100) menjadi posisi koordinat X."""
        return int(self.track_start + (self.track_width * self.value / 100))

    def _update_from_mouse_x(self, mouse_x):
        """Menghitung persentase baru berdasarkan posisi kursor mouse saat digeser."""
=======
    @property
    def value(self) -> int:
        """Getter untuk mengambil nilai persentase volume saat ini (0-100)."""
        return self.__value

    @value.setter
    def value(self, val: int):
        """Setter untuk membatasi nilai volume agar selalu berada di rentang 0 hingga 100."""
        self.__value = max(0, min(100, int(val)))

    def _value_to_x(self):
        """Mengonversi nilai persentase (0-100) menjadi koordinat horizontal X pada jalur slider."""
        return int(self.track_start + (self.track_width * self.__value / 100))

    def _update_from_mouse_x(self, mouse_x):
        """Menghitung ulang nilai persentase berdasarkan posisi X kursor mouse."""
>>>>>>> Stashed changes
        ratio = (mouse_x - self.track_start) / self.track_width
        raw_val = round(ratio * 100)
        self.value = max(0, min(100, raw_val))

    def handle_event(self, event):
<<<<<<< Updated upstream
        """Menangani event klik dan geser (drag) mouse pada slider."""
=======
        """Menangani interaksi klik dan geser (drag) mouse pada slider."""
>>>>>>> Stashed changes
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hit_rect.collidepoint(event.pos):
                self.dragging = True
                self._update_from_mouse_x(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_from_mouse_x(event.pos[0])
            return True
        return False

    def draw(self, surface):
<<<<<<< Updated upstream
        """Menggambar label judul, nilai persentase, garis slider, dan tombol geser."""
        title_surf = self.fonts["item_title"].render(self.title, True, self.colors["primary"])
        surface.blit(title_surf, (self.track_start, self.top))

        val_surf = self.fonts["value"].render(f"{self.value}%", True, self.colors["primary"])
=======
        """Merender label judul, nilai persentase, deskripsi, jalur bar, dan tombol geser slider."""
        # Render judul pengaturan di sisi kiri atas
        title_surf = self.fonts["item_title"].render(self.title, True, self.colors["primary"])
        surface.blit(title_surf, (self.track_start, self.top))

        # Render angka persentase volume rata kanan sejajar dengan ujung jalur slider
        val_surf = self.fonts["value"].render(f"{self.__value}%", True, self.colors["primary"])
>>>>>>> Stashed changes
        surface.blit(val_surf, (self.track_end - val_surf.get_width(), self.top + 3))

        # Render teks deskripsi di bawah judul
        desc_surf = self.fonts["description"].render(self.description, True, self.colors["secondary"])
        surface.blit(desc_surf, (self.track_start, self.top + 36))

        # Koordinat vertikal dan posisi X indikator saat ini
        track_y = self.top + 93
        track_h = 4
        curr_x = self._value_to_x()

<<<<<<< Updated upstream
        # Garis jalur slider latar belakang dan garis aktif berwarna cyan
=======
        # Gambar jalur latar belakang slider (bagian yang belum terisi)
>>>>>>> Stashed changes
        pygame.draw.rect(
            surface,
            self.colors["divider"],
            (self.track_start, track_y, self.track_width, track_h),
            border_radius=2,
        )

        # Gambar jalur aktif berwarna aksen dari titik awal hingga posisi indikator
        if curr_x > self.track_start:
            pygame.draw.rect(
                surface,
                self.colors["accent"],
                (self.track_start, track_y, curr_x - self.track_start, track_h),
                border_radius=2,
            )

<<<<<<< Updated upstream
        # Lingkaran pegangan slider
=======
        # Gambar tombol geser (handle) menggunakan gambar kustom atau lingkaran vektor fallback
>>>>>>> Stashed changes
        center_y = track_y + track_h // 2
        if self.handle_img:
            rect = self.handle_img.get_rect(center=(curr_x, center_y))
            surface.blit(self.handle_img, rect)
        else:
            pygame.draw.circle(surface, self.colors["accent"], (curr_x, center_y), 11)
            pygame.draw.circle(surface, self.colors["bg"], (curr_x, center_y), 5)


class SettingsScreen(LayarDasar):
    """Child Class untuk halaman pengaturan volume audio permainan."""

    def __init__(self, screen_width, screen_height):
        # Memanggil konstruktor Parent Class (LayarDasar)
        super().__init__(screen_width, screen_height)

<<<<<<< Updated upstream
        # Palet warna antarmuka halaman Settings
=======
        # Palet warna tema gelap dengan aksen cyan untuk tampilan Settings
>>>>>>> Stashed changes
        self.colors = {
            "bg": (7, 16, 22),
            "primary": (245, 248, 252),
            "secondary": (182, 194, 205),
            "muted": (113, 131, 144),
            "divider": (57, 73, 85),
            "sidebar_selected": (16, 28, 38),
            "accent": (129, 224, 235),
        }

        # Direktori aset gambar dan font kustom
        self.asset_dir = str(self.root_dir / "assets")
        self.font_dir = str(self.root_dir / "assets" / "fonts")

        # Memuat kumpulan font, gambar latar belakang, dan ikon opsional
        self.fonts = self._load_fonts()
        self.bg_image = self._load_optional_image("settings-audio-background.png", (self.width, self.height))
        self.back_image = self._load_optional_image("back.png")
        self.handle_image = self._load_optional_image("slider-handle.png")

        # Geometri pembagian area sidebar kiri dan area konten utama di sebelah kanan
        self.sidebar_w = int(self.width * 0.25)
        self.content_x = self.sidebar_w + 48
        self.content_right = self.width - 48
        self.back_rect = pygame.Rect(24, 28, 190, 48)

<<<<<<< Updated upstream
        # Instansiasi 3 objek AudioSlider (Master, Music, dan Tiles effect)
=======
        # Mengatur jarak vertikal antar slider dan membuat 3 kontrol volume audio
>>>>>>> Stashed changes
        spacing_y = max(130, (self.height - 210) // 3)
        start_y = 165

        self.sliders = [
            AudioSlider(
                self.content_x,
                self.content_right,
                start_y,
                "Master volume",
                "Overall volume for all game audio.",
                80,
                self.fonts,
                self.colors,
                self.handle_image,
            ),
            AudioSlider(
                self.content_x,
                self.content_right,
                start_y + spacing_y,
                "Music volume",
                "Playback volume of the selected track.",
                70,
                self.fonts,
                self.colors,
                self.handle_image,
            ),
            AudioSlider(
                self.content_x,
                self.content_right,
                start_y + spacing_y * 2,
                "Tiles effect",
                "Sound effects when you hit or miss a tile.",
                90,
                self.fonts,
                self.colors,
                self.handle_image,
            ),
        ]

        # Terapkan nilai volume awal ke mixer audio Pygame
        self._apply_audio_volumes()

    def _get_font(self, filename, fallback_name, size, bold=False):
<<<<<<< Updated upstream
        """Memuat font kustom dari folder assets/fonts dengan fallback ke font sistem."""
=======
        """Memuat font kustom dari folder assets/fonts atau menggunakan font sistem jika tidak ada."""
>>>>>>> Stashed changes
        font_path = os.path.join(self.font_dir, filename)
        if os.path.exists(font_path):
            return pygame.font.Font(font_path, size)
        return pygame.font.SysFont(fallback_name, size, bold=bold)

    def _load_fonts(self):
        """Menyiapkan dictionary seluruh variasi font yang dipakai di layar Settings."""
        return {
            "settings": self._get_font("Goldman-Regular.ttf", "arial", 26, bold=True),
            "eyebrow": self._get_font("JetBrainsMono-Regular.ttf", "consolas", 13, bold=True),
            "category": self._get_font("Goldman-Bold.ttf", "arial", 22, bold=True),
            "brand": self._get_font("JetBrainsMono-Regular.ttf", "consolas", 16),
            "heading": self._get_font("Goldman-Bold.ttf", "arial", 34, bold=True),
            "subtitle": self._get_font("Goldman-Regular.ttf", "arial", 17),
            "item_title": self._get_font("Goldman-Regular.ttf", "arial", 22),
            "value": self._get_font("JetBrainsMono-Regular.ttf", "consolas", 20, bold=True),
            "description": self._get_font("Goldman-Regular.ttf", "arial", 15),
        }

    def _load_optional_image(self, filename, scale_to=None):
<<<<<<< Updated upstream
        """Memuat gambar ikon opsional jika tersedia di folder aset."""
=======
        """Mencari dan memuat gambar ikon opsional dari beberapa sub-folder aset."""
>>>>>>> Stashed changes
        candidates = [
            os.path.join(self.asset_dir, filename),
            os.path.join(self.asset_dir, "images", filename),
            os.path.join(self.asset_dir, "screens", filename),
        ]
        for path in candidates:
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                if scale_to:
                    img = pygame.transform.smoothscale(img, scale_to)
                return img
        return None

    def _apply_audio_volumes(self):
<<<<<<< Updated upstream
        """Menerapkan hasil perkalian Master Volume dan Music Volume ke pygame.mixer."""
        master = self.sliders[0].value / 100.0
        music = self.sliders[1].value / 100.0
=======
        """Menghitung volume musik efektif (Master x Music) dan menerapkannya ke pygame.mixer."""
        master = self._sliders[0].value / 100.0
        music = self._sliders[1].value / 100.0
>>>>>>> Stashed changes
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(master * music)

    def get_volumes(self):
<<<<<<< Updated upstream
        """Mengembalikan dictionary nilai volume (0.0 - 1.0) untuk dipakai oleh GameplayScreen."""
        master = self.sliders[0].value / 100.0
        music = self.sliders[1].value / 100.0
        sfx = self.sliders[2].value / 100.0
=======
        """Mengembalikan dictionary nilai normalisasi (0.0 - 1.0) untuk master, music, dan sfx."""
        master = self._sliders[0].value / 100.0
        music = self._sliders[1].value / 100.0
        sfx = self._sliders[2].value / 100.0
>>>>>>> Stashed changes
        return {
            "master": master,
            "music": master * music,
            "sfx": master * sfx,
        }

    def handle_event(self, event):
<<<<<<< Updated upstream
        """Menangani tombol kembali (ESC / klik Back) dan interaksi pada ketiga slider volume."""
=======
        """Menangani tombol kembali (ESC / klik tombol Back) serta interaksi pada ketiga slider."""
>>>>>>> Stashed changes
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MAIN_MENU"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MAIN_MENU"

<<<<<<< Updated upstream
        for slider in self.sliders:
=======
        # Teruskan event ke setiap slider dan perbarui volume audio jika nilainya berubah
        for slider in self._sliders:
>>>>>>> Stashed changes
            if slider.handle_event(event):
                self._apply_audio_volumes()

        return None

<<<<<<< Updated upstream
    def draw(self, surface):
        """Merender sidebar kategori Settings dan panel kontrol slider di sisi kanan."""
        if self.bg_image:
            surface.blit(self.bg_image, (0, 0))
        else:
            surface.fill(self.colors["bg"])
=======
    def draw(self, surface, **kwargs):
        """Merender latar belakang, sidebar navigasi, header kategori, dan seluruh slider volume."""
        # Gambar background dan lapisan overlay gelap transparan
        surface.blit(self.bg_image, (0, 0))
        self.gambar_overlay_gelap(surface, alpha=170)
>>>>>>> Stashed changes

        mouse_pos = pygame.mouse.get_pos()

        # Garis pemisah vertikal antara sidebar kiri dan panel konten kanan
<<<<<<< Updated upstream
        pygame.draw.line(
            surface,
            self.colors["divider"],
            (self.sidebar_w, 0),
            (self.sidebar_w, self.height),
            1,
        )

        # Render tombol kembali di sudut kiri atas
=======
        pygame.draw.line(surface, self.colors["divider"], (self.sidebar_w, 0), (self.sidebar_w, self.height), 1)

        # Efek sorotan tombol kembali saat kursor diarahkan (hover)
>>>>>>> Stashed changes
        is_back_hover = self.back_rect.collidepoint(mouse_pos)
        if is_back_hover:
            pygame.draw.rect(surface, self.colors["sidebar_selected"], self.back_rect, border_radius=8)

        # Gambar ikon panah kembali (gambar aset jika ada, atau panah vektor fallback)
        if self.back_image:
            surface.blit(self.back_image, (32, 36))
        else:
            arrow_col = self.colors["accent"] if is_back_hover else self.colors["primary"]
            pygame.draw.lines(surface, arrow_col, False, [(52, 42), (40, 52), (52, 62)], 3)
            pygame.draw.line(surface, arrow_col, (40, 52), (62, 52), 3)

        # Render teks judul "Settings" dan sub-label "PREFERENCES" di sidebar
        settings_txt = self.fonts["settings"].render("Settings", True, self.colors["primary"])
        surface.blit(settings_txt, (82, 37))

        # Render kategori aktif "Audio" pada sidebar
        eyebrow_txt = self.fonts["eyebrow"].render("PREFERENCES", True, self.colors["secondary"])
        surface.blit(eyebrow_txt, (32, 118))

        # Render item kategori "Audio" yang sedang aktif dengan indikator garis aksen di kiri
        cat_rect = pygame.Rect(18, 152, self.sidebar_w - 36, 54)
        pygame.draw.rect(surface, self.colors["sidebar_selected"], cat_rect, border_radius=4)
        pygame.draw.rect(surface, self.colors["accent"], (18, 152, 4, 54))

        cat_txt = self.fonts["category"].render("Audio", True, self.colors["primary"])
        surface.blit(cat_txt, (38, 165))

        # Render watermark nama game di pojok kiri bawah sidebar
        brand_txt = self.fonts["brand"].render("YoNDtileS", True, self.colors["muted"])
        surface.blit(brand_txt, (32, self.height - 46))

<<<<<<< Updated upstream
        # Render judul bagian kanan dan ketiga slider audio
=======
        # Render judul bagian kanan ("Audio"), subjudul, dan garis pembatas horizontal
>>>>>>> Stashed changes
        heading_txt = self.fonts["heading"].render("Audio", True, self.colors["primary"])
        surface.blit(heading_txt, (self.content_x, 34))

        sub_txt = self.fonts["subtitle"].render("Balance the sound of your session.", True, self.colors["secondary"])
        surface.blit(sub_txt, (self.content_x, 82))

        pygame.draw.line(
            surface,
            self.colors["divider"],
            (self.content_x, 125),
            (self.content_right, 125),
            1,
        )

<<<<<<< Updated upstream
        for slider in self.sliders:
            slider.draw(surface)

        pygame.draw.line(
            surface,
            self.colors["divider"],
            (self.content_x, self.height - 46),
            (self.content_right, self.height - 46),
            1,
        )
=======
        # Gambar ketiga komponen AudioSlider
        for slider in self._sliders:
            slider.draw(surface)

        # Garis pembatas horizontal penutup 
        pygame.draw.line(surface, self.colors["divider"], (self.content_x, self.height - 46), (self.content_right, self.height - 46), 1)
>>>>>>> Stashed changes
