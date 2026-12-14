import math
import os
import pygame
from pathlib import Path
import core.musicConfig as musicConfig
from screens.layar_dasar import LayarDasar

COVER_NAME_MAP = {
    "happy_birthday": ["happy birthday", "happy_birthday", "icon1", "icon 1"],
    "happy birthday": ["happy birthday", "happy_birthday", "icon1", "icon 1"],
    "river_flows": ["river flows", "river_flows", "river flows in you", "icon2", "icon 2"],
    "river flows in you": ["river flows", "river_flows", "river flows in you", "icon2", "icon 2"],
    "twinkle_star": ["twinkle", "twinkle_star", "twinkle twinkle little star", "icon3", "icon 3"],
    "twinkle": ["twinkle", "twinkle_star", "twinkle twinkle little star", "icon3", "icon 3"],
    "twinkle twinkle little star": ["twinkle", "twinkle_star", "twinkle twinkle little star", "icon3", "icon 3"],
    "canon_in_d": ["canon", "canon_in_d", "canon in d", "icon4", "icon 4"],
    "canon in d": ["canon", "canon_in_d", "canon in d", "icon4", "icon 4"],
}

# Palet Warna Playlist
BG_BASE = (6, 19, 44)
TEXT_PRIMARY = (240, 250, 255)
TEXT_SECONDARY = (158, 191, 219)
BADGE_TEXT = (204, 235, 255)
BADGE_BG = (61, 125, 199, 140)
BACK_BTN_FILL = (33, 99, 186, 158)
BACK_BTN_STROKE = (204, 235, 255, 179)
CARD_BG = (6, 31, 59, 184)
CARD_HOVER_BG = (10, 42, 76, 210)
CARD_BORDER = (97, 184, 219, 87)
SEL_CARD_BG = (14, 46, 82, 230)
CYAN_NEON = (99, 240, 255)
BTN_BG = (6, 56, 89, 220)
BTN_BORDER = (82, 184, 214, 179)
SEL_BTN_BG = (6, 56, 89, 255)
RAIL_BG = (77, 120, 148)
COVER_BORDER = (178, 214, 242, 158)

DEFAULT_METADATA = {
    "happy birthday": {"duration": 116, "initial_time": 38, "bpm": 90, "genre": "Traditional", "accent": (72, 168, 235)},
    "river flows in you": {"duration": 134, "initial_time": 42, "bpm": 136, "genre": "Classical", "accent": (99, 240, 255)},
    "twinkle twinkle little star": {"duration": 100, "initial_time": 29, "bpm": 100, "genre": "Lullaby", "accent": (125, 196, 255)},
    "canon in d": {"duration": 195, "initial_time": 68, "bpm": 80, "genre": "Classical", "accent": (88, 150, 230)},
}


def format_time(seconds: float) -> str:
    seconds = max(0, int(seconds))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def parse_duration(value, default: float = 120.0) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip()
        if ":" in text:
            parts = text.split(":")
            try:
                if len(parts) == 2:
                    return int(parts[0]) * 60 + float(parts[1])
                if len(parts) == 3:
                    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
            except ValueError:
                return default
        try:
            return float(text)
        except ValueError:
            return default
    return default


class PlaylistScreen(LayarDasar):
    """Child Class dari LayarDasar untuk halaman pemutar musik (Playlist)."""

    def __init__(self, screen_width: int, screen_height: int):
        super().__init__(screen_width, screen_height)

        font_family = "inter,segoe ui,arial"
        self.font_header = pygame.font.SysFont(font_family, 22, bold=True)
        self.font_badge = pygame.font.SysFont(font_family, 11, bold=True)
        self.font_back = pygame.font.SysFont(font_family, 30)
        self.font_title_sm = pygame.font.SysFont(font_family, 14, bold=True)
        self.font_meta_sm = pygame.font.SysFont(font_family, 10)
        self.font_title_lg = pygame.font.SysFont(font_family, 21, bold=True)
        self.font_meta_lg = pygame.font.SysFont(font_family, 12)
        self.font_time = pygame.font.SysFont(font_family, 10)
        self.white = (255, 255, 255)
        self.cyan = (0, 210, 255)
        self.font_title = pygame.font.SysFont("arial", 34, bold=True)
        self.font_subtitle = pygame.font.SysFont("arial", 16)

        self.back_rect = pygame.Rect(36, 30, 44, 44)

        # Encapsulation: state internal pemutar lagu
        self._tracks = []
        self._active_index = 0
        self._is_playing = False
        self._times = []
        self._play_start_ticks = 0
        self._play_offset_sec = 0.0
        self._is_dragging_slider = False
        self._scroll_offset = 0.0

        self._card_anim = []
        self._last_frame_ticks = pygame.time.get_ticks()

        self.back_center = (49, 50)
        self.back_radius = 23
        self.card_rects = []
        self.play_btn_rects = []
        self.slider_rect = pygame.Rect(0, 0, 0, 0)

        # Memuat background lewat method warisan LayarDasar
        self.bg_surface = self.muat_background(
            ["bgPlaylist.jpg", "bgPlaylist.png", "bgPregame_2.jpg", "bgPregame.jpg"],
            cover_scale=True,
            return_none_if_missing=True,
        )
        self._cover_cache = {}

        self.refresh_tracks()

    @property
    def active_index(self) -> int:
        return self._active_index

    @property
    def is_playing(self) -> bool:
        return self._is_playing

    def _find_asset_cover(self, track) -> str | None:
        """Mencari file ikon lagu di folder assets/ berdasarkan id atau judul lagu."""
        base_root = getattr(self, "root_dir", Path(__file__).resolve().parent.parent)
        cover_dirs = [
            base_root / "assets",
            base_root / "assets" / "icons",
            base_root / "assets" / "covers",
            base_root / "assets" / "images",
        ]

        sid = str(track.get("id", "")).strip().lower()
        title_key = str(track.get("title", "")).strip().lower()

        candidate_stems = []
        for lookup in (sid, title_key):
            if lookup in COVER_NAME_MAP:
                candidate_stems.extend(COVER_NAME_MAP[lookup])
            if lookup:
                candidate_stems.append(lookup)
                candidate_stems.append(lookup.replace(" ", "_"))
                candidate_stems.append(f"icon_{lookup}")
                candidate_stems.append(f"cover_{lookup}")

        # Hilangkan duplikat dengan tetap mempertahankan urutan prioritas
        unique_stems = list(dict.fromkeys(candidate_stems))

        for folder in cover_dirs:
            for stem in unique_stems:
                for ext in (".png", ".jpg", ".jpeg", ".webp"):
                    candidate = folder / f"{stem}{ext}"
                    if candidate.is_file():
                        return str(candidate)
        return None

    def _get_cover_surface(self, track, size: int) -> pygame.Surface:
        key = (track.get("id") or track["title"], size)
        if key in self._cover_cache:
            return self._cover_cache[key]

        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cover_path = track.get("cover_path")
        if not (cover_path and os.path.isfile(cover_path)):
            cover_path = self._find_asset_cover(track)

        loaded = False
        if cover_path and os.path.isfile(cover_path):
            try:
                img = pygame.image.load(cover_path).convert_alpha()
                iw, ih = img.get_size()
                scale = max(size / iw, size / ih)
                nw, nh = int(iw * scale), int(ih * scale)
                scaled = pygame.transform.smoothscale(img, (nw, nh))
                surf.blit(scaled, ((size - nw) // 2, (size - nh) // 2))
                loaded = True
            except Exception:
                loaded = False

        if not loaded:
            accent = track.get("accent", (80, 190, 240))
            for y in range(size):
                t = y / max(1, size - 1)
                pygame.draw.line(
                    surf,
                    (int(10 + accent[0] * 0.45 * t), int(28 + accent[1] * 0.45 * t), int(58 + accent[2] * 0.55 * t), 255),
                    (0, y), (size, y),
                )
            pygame.draw.circle(surf, (*accent, 75), (int(size * 0.72), int(size * 0.3)), int(size * 0.28))
            pygame.draw.circle(surf, (240, 250, 255, 200), (int(size * 0.42), int(size * 0.65)), max(3, size // 10))
            stem_x = int(size * 0.42) + max(2, size // 11)
            pygame.draw.line(surf, (240, 250, 255, 210), (stem_x, int(size * 0.65)), (stem_x, int(size * 0.28)), max(2, size // 24))

        radius = 8 if size >= 60 else 5
        mask = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, size, size), border_radius=radius)
        rounded = pygame.Surface((size, size), pygame.SRCALPHA)
        rounded.blit(surf, (0, 0))
        rounded.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        self._cover_cache[key] = rounded
        return rounded

    def refresh_tracks(self):
        raw_tracks = []
        if hasattr(musicConfig, "get_all_sounds"):
            raw_tracks = musicConfig.get_all_sounds() or []
        elif hasattr(musicConfig, "get_playlist"):
            raw_tracks = musicConfig.get_playlist() or []

        playlist_meta = {}
        if hasattr(musicConfig, "get_playlist"):
            for item in (musicConfig.get_playlist() or []):
                title_key = str(item.get("title", "")).strip().lower()
                if title_key:
                    playlist_meta[title_key] = item

        self._tracks = []
        if raw_tracks:
            for item in raw_tracks:
                title = item.get("title", "Untitled")
                key = title.strip().lower()
                meta = {**DEFAULT_METADATA.get(key, {}), **playlist_meta.get(key, {}), **item}
                raw_bpm = str(meta.get("bpm", 120)).split()[0]
                bpm_val = int(float(raw_bpm)) if raw_bpm.replace(".", "", 1).isdigit() else 120
                self._tracks.append({
                    "id": meta.get("id", ""),
                    "title": title,
                    "path": item.get("path") or meta.get("audio_path"),
                    "duration": parse_duration(meta.get("duration"), 120.0),
                    "initial_time": parse_duration(meta.get("initial_time"), 0.0),
                    "bpm": bpm_val,
                    "genre": str(meta.get("genre", "Piano")),
                    "cover_path": meta.get("cover") or meta.get("cover_path"),
                    "accent": meta.get("accent", (85, 195, 245)),
                })
        else:
            for title_key, meta in DEFAULT_METADATA.items():
                self._tracks.append({
                    "id": title_key.replace(" ", "_"),
                    "title": title_key.title(), "path": None,
                    "duration": float(meta["duration"]), "initial_time": float(meta["initial_time"]),
                    "bpm": meta["bpm"], "genre": meta["genre"], "cover_path": None, "accent": meta["accent"],
                })

        self._active_index = min(1, len(self._tracks) - 1) if self._tracks else 0
        self._times = [t["initial_time"] for t in self._tracks]
        self._is_playing = False
        self._scroll_offset = 0.0

        stage_x, stage_w, stage_y = self._get_stage_metrics()
        self._card_anim = []
        for idx in range(len(self._tracks)):
            tx, ty, tw, th = self._target_card_geometry(idx, stage_x, stage_w, stage_y)
            self._card_anim.append({"x": tx, "y": ty, "w": tw, "h": th})

    def _start_audio_at(self, idx: int, start_sec: float):
        track = self._tracks[idx]
        start_sec = max(0.0, min(start_sec, track["duration"]))
        self._times[idx] = start_sec
        self._play_offset_sec = start_sec
        self._play_start_ticks = pygame.time.get_ticks()

        path = track.get("path")
        if path and os.path.isfile(path):
            try:
                if hasattr(musicConfig, "play_audio_file"):
                    musicConfig.play_audio_file(path, volume=0.85)
                else:
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.set_volume(0.85)
                    pygame.mixer.music.play()
                if start_sec > 0.5:
                    try:
                        pygame.mixer.music.play(start=start_sec)
                    except Exception:
                        try:
                            pygame.mixer.music.set_pos(start_sec)
                        except Exception:
                            pass
            except Exception:
                pass
        self._is_playing = True

    def select_track(self, idx: int, toggle_play: bool = False):
        if not (0 <= idx < len(self._tracks)):
            return
        if idx == self._active_index:
            if toggle_play:
                if self._is_playing:
                    self._sync_current_time()
                    try:
                        pygame.mixer.music.pause()
                    except Exception:
                        pass
                    self._is_playing = False
                else:
                    self._start_audio_at(idx, self._times[idx])
            return

        musicConfig.stop_music()
        self._active_index = idx
        self._is_playing = False
        if toggle_play:
            self._start_audio_at(idx, self._times[idx])

    def _seek_to_mouse_x(self, mouse_x: int):
        if not self._tracks or self.slider_rect.width <= 0:
            return
        ratio = max(0.0, min(1.0, (mouse_x - self.slider_rect.x) / self.slider_rect.width))
        new_sec = ratio * self._tracks[self._active_index]["duration"]
        self._times[self._active_index] = new_sec
        if self._is_playing:
            self._start_audio_at(self._active_index, new_sec)

    def _sync_current_time(self):
        if not self._is_playing or self._is_dragging_slider or not self._tracks:
            return
        elapsed = (pygame.time.get_ticks() - self._play_start_ticks) / 1000.0
        cur = self._play_offset_sec + elapsed
        duration = self._tracks[self._active_index]["duration"]
        if cur >= duration:
            self._times[self._active_index] = 0.0
            self._is_playing = False
            musicConfig.stop_music()
        else:
            self._times[self._active_index] = cur

    def _get_stage_metrics(self):
        stage_w = min(self.width - 64, 704)
        return (self.width - stage_w) // 2, stage_w, 84

    def _target_card_geometry(self, idx: int, stage_x: float, stage_w: float, stage_y: float):
        anchor_y = stage_y + max(96, int((self.height - 320) * 0.45)) + self._scroll_offset
        if idx < self._active_index:
            top = anchor_y - (self._active_index - idx) * 50
        elif idx == self._active_index:
            top = anchor_y
        else:
            top = anchor_y + 152 + (idx - self._active_index - 1) * 52

        if idx == self._active_index:
            return float(stage_x), top, float(stage_w), 140.0
        return stage_x + stage_w * 0.1307, top, stage_w * 0.7386, 42.0

    def update(self, dt: float | None = None, **kwargs):
        now = pygame.time.get_ticks()
        if dt is None:
            dt = min(0.05, (now - self._last_frame_ticks) / 1000.0)
        self._last_frame_ticks = now
        self._sync_current_time()

        stage_x, stage_w, stage_y = self._get_stage_metrics()
        lerp_t = 1.0 - math.exp(-12.0 * dt)
        for idx in range(len(self._tracks)):
            tx, ty, tw, th = self._target_card_geometry(idx, stage_x, stage_w, stage_y)
            state = self._card_anim[idx]
            state["x"] += (tx - state["x"]) * lerp_t
            state["y"] += (ty - state["y"]) * lerp_t
            state["w"] += (tw - state["w"]) * lerp_t
            state["h"] += (th - state["h"]) * lerp_t

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                musicConfig.stop_music()
                self._is_playing = False
                return "MAIN_MENU"
            elif event.key == pygame.K_UP and self._tracks:
                self.select_track(max(0, self._active_index - 1), toggle_play=False)
            elif event.key == pygame.K_DOWN and self._tracks:
                self.select_track(min(len(self._tracks) - 1, self._active_index + 1), toggle_play=False)
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN) and self._tracks:
                self.select_track(self._active_index, toggle_play=True)
            elif event.key == pygame.K_LEFT and self._tracks:
                new_t = max(0.0, self._times[self._active_index] - 5.0)
                self._times[self._active_index] = new_t
                if self._is_playing:
                    self._start_audio_at(self._active_index, new_t)
            elif event.key == pygame.K_RIGHT and self._tracks:
                dur = self._tracks[self._active_index]["duration"]
                new_t = min(dur, self._times[self._active_index] + 5.0)
                self._times[self._active_index] = new_t
                if self._is_playing:
                    self._start_audio_at(self._active_index, new_t)

        elif event.type == pygame.MOUSEWHEEL and self._tracks:
            if event.y > 0:
                self.select_track(max(0, self._active_index - 1), toggle_play=False)
            elif event.y < 0:
                self.select_track(min(len(self._tracks) - 1, self._active_index + 1), toggle_play=False)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.back_rect.collidepoint(mx, my):
                musicConfig.stop_music()
                self._is_playing = False
                return "MAIN_MENU"
            if self._tracks and self.slider_rect.inflate(14, 18).collidepoint(mx, my):
                self._is_dragging_slider = True
                self._seek_to_mouse_x(mx)
                return None
            for idx, btn_rect in self.play_btn_rects:
                if btn_rect.collidepoint(mx, my):
                    self.select_track(idx, toggle_play=True)
                    return None
            for idx, card_rect in self.card_rects:
                if card_rect.collidepoint(mx, my):
                    self.select_track(idx, toggle_play=False)
                    return None

        elif event.type == pygame.MOUSEMOTION and self._is_dragging_slider:
            self._seek_to_mouse_x(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._is_dragging_slider = False

        return None

    def _draw_glow_rect(self, surface, rect: pygame.Rect, radius: int):
        pad = 20
        glow_surf = pygame.Surface((rect.w + pad * 2, rect.h + pad * 2), pygame.SRCALPHA)
        for expand, color in [(14, (36, 217, 255, 22)), (10, (36, 217, 255, 38)), (6, (74, 242, 255, 60)), (3, (99, 240, 255, 95))]:
            r = pygame.Rect(pad - expand // 2, pad - expand // 2, rect.w + expand, rect.h + expand)
            pygame.draw.rect(glow_surf, color, r, border_radius=radius + expand // 2)
        surface.blit(glow_surf, (rect.x - pad, rect.y - pad))

    def _draw_header(self, surface, mouse_pos):
        cx, cy = self.back_center
        r = self.back_radius
        hovered = math.hypot(mouse_pos[0] - cx, mouse_pos[1] - cy) <= r

        btn_surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(btn_surf, (46, 122, 215, 200) if hovered else BACK_BTN_FILL, (r + 2, r + 2), r)
        pygame.draw.circle(btn_surf, BACK_BTN_STROKE, (r + 2, r + 2), r, width=1)
        surface.blit(btn_surf, (cx - r - 2, cy - r - 2))

        chevron = self.font_back.render("‹", True, (245, 250, 255))
        surface.blit(chevron, (cx - chevron.get_width() // 2 - 1, cy - chevron.get_height() // 2 - 2))

        text_x = cx + r + 14
        surface.blit(self.font_header.render("PLAYLIST", True, TEXT_PRIMARY), (text_x, cy - 21))

        badge_txt = self.font_badge.render("YonDTiles", True, BADGE_TEXT)
        badge_rect = pygame.Rect(text_x, cy + 5, badge_txt.get_width() + 14, 18)
        badge_bg = pygame.Surface((badge_rect.w, badge_rect.h), pygame.SRCALPHA)
        pygame.draw.rect(badge_bg, BADGE_BG, badge_bg.get_rect(), border_radius=5)
        surface.blit(badge_bg, badge_rect.topleft)
        surface.blit(badge_txt, (badge_rect.x + 7, badge_rect.y + (badge_rect.h - badge_txt.get_height()) // 2))

    def _draw_play_pause_icon(self, surface, rect: pygame.Rect, playing: bool, is_selected: bool):
        cx, cy = rect.center
        if playing:
            bar_w, bar_h, gap = 3, (14 if is_selected else 11), 4
            pygame.draw.rect(surface, TEXT_PRIMARY, (cx - gap // 2 - bar_w, cy - bar_h // 2, bar_w, bar_h), border_radius=1)
            pygame.draw.rect(surface, TEXT_PRIMARY, (cx + gap // 2, cy - bar_h // 2, bar_w, bar_h), border_radius=1)
        else:
            size = 8 if is_selected else 6
            pygame.draw.polygon(surface, TEXT_PRIMARY, [(cx - size + 2, cy - size), (cx - size + 2, cy + size), (cx + size + 1, cy)])

    def _draw_time_control(self, surface, card_rect: pygame.Rect, track: dict, current_time: float):
        rail_x, rail_y, rail_w, rail_h = card_rect.x + 132, card_rect.y + 104, max(140, card_rect.w - 156), 4
        self.slider_rect = pygame.Rect(rail_x, rail_y, rail_w, rail_h)

        duration = max(1.0, track["duration"])
        progress = max(0.0, min(1.0, current_time / duration))
        pygame.draw.rect(surface, RAIL_BG, self.slider_rect, border_radius=2)

        fill_w = int(rail_w * progress)
        if fill_w > 0:
            pygame.draw.rect(surface, CYAN_NEON, (rail_x, rail_y, fill_w, rail_h), border_radius=2)

        pygame.draw.circle(surface, CYAN_NEON, (rail_x + fill_w, rail_y + rail_h // 2), 7)
        pygame.draw.circle(surface, TEXT_PRIMARY, (rail_x + fill_w, rail_y + rail_h // 2), 7, width=1)

        cur_lbl = self.font_time.render(format_time(current_time), True, TEXT_SECONDARY)
        dur_lbl = self.font_time.render(format_time(duration), True, TEXT_SECONDARY)
        surface.blit(cur_lbl, (rail_x + 4, rail_y + 10))
        surface.blit(dur_lbl, (rail_x + rail_w - dur_lbl.get_width() - 4, rail_y + 10))

    def _draw_track_card(self, surface, idx: int, mouse_pos):
        track = self._tracks[idx]
        state = self._card_anim[idx]
        rect = pygame.Rect(int(state["x"]), int(state["y"]), int(state["w"]), int(state["h"]))
        selected = idx == self._active_index
        hovered = rect.collidepoint(mouse_pos)
        self.card_rects.append((idx, rect))

        radius = 12 if selected else 8
        if selected:
            self._draw_glow_rect(surface, rect, radius)

        card_surf = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, SEL_CARD_BG if selected else (CARD_HOVER_BG if hovered else CARD_BG), card_surf.get_rect(), border_radius=radius)
        pygame.draw.rect(card_surf, CYAN_NEON if selected else CARD_BORDER, card_surf.get_rect(), width=2 if selected else 1, border_radius=radius)
        surface.blit(card_surf, rect.topleft)

        cover_size = 94 if selected else 32
        cover_x = rect.x + (18 if selected else 11)
        cover_y = rect.y + (23 if selected else (rect.h - cover_size) // 2)
        surface.blit(self._get_cover_surface(track, cover_size), (cover_x, cover_y))
        pygame.draw.rect(surface, CYAN_NEON if selected else COVER_BORDER[:3], (cover_x, cover_y, cover_size, cover_size), width=2 if selected else 1, border_radius=8 if selected else 5)

        num_str = f"{idx + 1:02d} | {track['title']}"
        meta_str = f"{format_time(track['duration'])}  |  {track['bpm']} BPM  |  {track['genre']}"
        copy_x, copy_y = rect.x + (132 if selected else 56), rect.y + (18 if selected else 5)
        max_text_w = rect.w - (250 if selected else 160)
        title_font = self.font_title_lg if selected else self.font_title_sm
        meta_font = self.font_meta_lg if selected else self.font_meta_sm

        display_title = num_str
        while title_font.size(display_title)[0] > max_text_w and len(display_title) > 6:
            display_title = display_title[:-4] + "..."

        title_surf = title_font.render(display_title, True, TEXT_PRIMARY)
        surface.blit(title_surf, (copy_x, copy_y))
        surface.blit(meta_font.render(meta_str, True, TEXT_SECONDARY), (copy_x, copy_y + title_surf.get_height() + (4 if selected else 1)))

        btn_rect = pygame.Rect(rect.right - 102, rect.y + 23, 88, 30) if selected else pygame.Rect(rect.right - 90, rect.y + (rect.h - 24) // 2, 74, 24)
        btn_radius = 8 if selected else 6
        self.play_btn_rects.append((idx, btn_rect))

        btn_surf = pygame.Surface((btn_rect.w, btn_rect.h), pygame.SRCALPHA)
        btn_fill = (12, 82, 122, 245) if btn_rect.collidepoint(mouse_pos) else (SEL_BTN_BG if selected else BTN_BG)
        pygame.draw.rect(btn_surf, btn_fill, btn_surf.get_rect(), border_radius=btn_radius)
        pygame.draw.rect(btn_surf, CYAN_NEON if selected else BTN_BORDER, btn_surf.get_rect(), width=2 if selected else 1, border_radius=btn_radius)
        surface.blit(btn_surf, btn_rect.topleft)
        self._draw_play_pause_icon(surface, btn_rect, selected and self._is_playing, selected)

        if selected and rect.h > 110:
            self._draw_time_control(surface, rect, track, self._times[idx])

    def draw(self, surface: pygame.Surface, **kwargs):
        if self.bg_surface is not None:
            surface.blit(self.bg_surface, (0, 0))
        else:
            surface.fill(BG_BASE)

        mouse_pos = pygame.mouse.get_pos()
        self.card_rects = []
        self.play_btn_rects = []

        for idx in range(len(self._tracks)):
            if idx != self._active_index:
                self._draw_track_card(surface, idx, mouse_pos)
        if self._tracks:
            self._draw_track_card(surface, self._active_index, mouse_pos)

        # --- HEADER & TOMBOL BACK (Box selalu tampil + Badge YonDTiles) ---
        is_back_hover = self.back_rect.collidepoint(mouse_pos)
        arrow_color = (0, 210, 255) if is_back_hover else (255, 255, 255)

        # Box tombol kembali (selalu tampil tanpa harus di-hover, lebih terang saat hover)
        box_fill = (0, 210, 255, 75) if is_back_hover else (0, 210, 255, 40)
        box_border = (0, 210, 255, 220) if is_back_hover else (0, 210, 255, 160)

        box_surf = pygame.Surface((self.back_rect.width, self.back_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box_surf, box_fill, box_surf.get_rect(), border_radius=10)
        pygame.draw.rect(box_surf, box_border, box_surf.get_rect(), width=1, border_radius=10)
        surface.blit(box_surf, self.back_rect.topleft)

        # Ikon panah '<'
        cx, cy = self.back_rect.center
        arrow_points = [
            (cx + 5, cy - 10),
            (cx - 6, cy),
            (cx + 5, cy + 10),
        ]
        pygame.draw.lines(surface, arrow_color, False, arrow_points, 3)

        # Judul "PLAYLIST LAGU" sejajar di samping kanan tombol Back
        title_surf = self.font_title.render("PLAYLIST LAGU", True, (255, 255, 255))
        title_x = self.back_rect.right + 14
        title_y = self.back_rect.y - 4
        surface.blit(title_surf, (title_x, title_y))

        # Badge "YonDTiles" di bawah judul
        badge_txt = self.font_badge.render("YonDTiles", True, BADGE_TEXT)
        badge_rect = pygame.Rect(
            title_x,
            title_y + title_surf.get_height() + 4,
            badge_txt.get_width() + 14,
            18,
        )
        badge_bg = pygame.Surface((badge_rect.w, badge_rect.h), pygame.SRCALPHA)
        pygame.draw.rect(badge_bg, BADGE_BG, badge_bg.get_rect(), border_radius=5)
        surface.blit(badge_bg, badge_rect.topleft)
        surface.blit(
            badge_txt,
            (badge_rect.x + 7, badge_rect.y + (badge_rect.h - badge_txt.get_height()) // 2),
        )