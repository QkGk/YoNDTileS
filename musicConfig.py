import json
import os
import random
import librosa
import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")

# ==========================================
# DAFTAR PLAYLIST LAGU
# Tambahkan lagu baru cukup dengan menambah entri baru di dictionary ini
# ==========================================
PLAYLIST = {
    "twinkle": {
        "title": "Twinkle Twinkle Little Star",
        "audio": os.path.join(SOUNDS_DIR, "twinkle_star.mp3"),
        "beatmap": os.path.join(SOUNDS_DIR, "beatmap_twinkle.json"),
        "min_gap_ms": 320,
    },
    "happy_birthday": {
        "title": "Happy Birthday",
        "audio": os.path.join(SOUNDS_DIR, "happy_birthday.mp3"),
        "beatmap": os.path.join(SOUNDS_DIR, "beatmap_happy_birthday.json"),
        "min_gap_ms": 280,
    },
    "river_flows": {
        "title": "River Flows in You",
        "audio": os.path.join(SOUNDS_DIR, "river_flows.mp3"),
        "beatmap": os.path.join(SOUNDS_DIR, "beatmap_river_flows.json"),
        "min_gap_ms": 300,
    },
}


def get_playlist():
    """Mengembalikan daftar lagu yang file audionya tersedia di folder assets/sounds."""
    return [
        {"id": song_id, "title": info["title"]}
        for song_id, info in PLAYLIST.items()
        if os.path.exists(info["audio"])
    ]


def buat_beatmap(song_id):
    """Membuat file beatmap.json khusus untuk song_id tertentu."""
    if song_id not in PLAYLIST:
        raise KeyError(f"ID lagu '{song_id}' tidak terdaftar di PLAYLIST.")

    song = PLAYLIST[song_id]
    audio_path = song["audio"]
    output_json = song["beatmap"]
    min_gap_ms = song.get("min_gap_ms", 320)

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

    os.makedirs(os.path.dirname(output_json), exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(beatmap, f, indent=2)

    return beatmap


def load_beatmap(song_id):
    """Memuat beatmap sesuai lagu yang dipilih pemain."""
    if song_id not in PLAYLIST:
        raise KeyError(f"ID lagu '{song_id}' tidak terdaftar di PLAYLIST.")

    beatmap_path = PLAYLIST[song_id]["beatmap"]
    if not os.path.exists(beatmap_path):
        return buat_beatmap(song_id)

    with open(beatmap_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for note in data:
        note["spawned"] = False
        note["hit"] = False

    return data


def start_music(song_id, volume=0.8):
    """Memutar file MP3 sesuai lagu yang dipilih."""
    if song_id not in PLAYLIST:
        raise KeyError(f"ID lagu '{song_id}' tidak terdaftar di PLAYLIST.")

    audio_path = PLAYLIST[song_id]["audio"]
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"File audio tidak ditemukan: {audio_path}")

    pygame.mixer.music.load(audio_path)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play()


def stop_music():
    pygame.mixer.music.stop()


def get_music_pos_ms():
    return pygame.mixer.music.get_pos()


if __name__ == "__main__":
    # Jalankan file ini sekali di terminal untuk men-generate semua beatmap di PLAYLIST
    for song_id, info in PLAYLIST.items():
        if os.path.exists(info["audio"]):
            data = buat_beatmap(song_id)
            print(f"[{info['title']}] Selesai! Total tile: {len(data)} -> {info['beatmap']}")
        else:
            print(f"[{info['title']}] Dilewati (file tidak ada: {info['audio']})")