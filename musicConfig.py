import json
import os
import random
import librosa
import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_PATH = os.path.join(BASE_DIR, "assets", "sounds", "twinkle_star.mp3")
OUTPUT_JSON = os.path.join(BASE_DIR, "assets", "sounds", "beatmap.json")
MIN_GAP_MS = 320


def buat_beatmap(audio_path=AUDIO_PATH, min_gap_ms=MIN_GAP_MS):
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"File audio tidak ditemukan: {audio_path}")

    y, sr = librosa.load(audio_path, sr=None)
    onset_times = librosa.onset.onset_detect(
        y=y,
        sr=sr,
        units="time",
        backtrack=True,
    )

    beatmap = []
    last_time_ms = -min_gap_ms
    prev_col = -1

    for t in onset_times:
        time_ms = int(round(t * 1000))
        if time_ms - last_time_ms >= min_gap_ms:
            available_cols = [c for c in range(4) if c != prev_col]
            col = random.choice(available_cols)
            beatmap.append({
                "time_ms": time_ms,
                "column": col,
                "spawned": False,
                "hit": False,
            })
            last_time_ms = time_ms
            prev_col = col

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(beatmap, f, indent=2)

    return beatmap


def load_beatmap():
    if not os.path.exists(OUTPUT_JSON):
        return buat_beatmap(AUDIO_PATH, MIN_GAP_MS)

    with open(OUTPUT_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    for note in data:
        note["spawned"] = False
        note["hit"] = False

    return data


def start_music(volume=0.8):
    if not os.path.exists(AUDIO_PATH):
        raise FileNotFoundError(f"File audio tidak ditemukan: {AUDIO_PATH}")
    pygame.mixer.music.load(AUDIO_PATH)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play()


def stop_music():
    pygame.mixer.music.stop()


def get_music_pos_ms():
    return pygame.mixer.music.get_pos()


if __name__ == "__main__":
    data = buat_beatmap(AUDIO_PATH, MIN_GAP_MS)
    print(f"Selesai! Total tile: {len(data)} -> tersimpan di {OUTPUT_JSON}")