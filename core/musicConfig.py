import json
import os
import random
import librosa
import pygame

# Naik 2 tingkat dari core/musicConfig.py menuju root ProjectPianoo/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")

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
    """Mengembalikan daftar lagu terdaftar yang file audionya ada di assets/sounds."""
    return [
        {"id": song_id, "title": info["title"], "audio": info["audio"]}
        for song_id, info in PLAYLIST.items()
        if os.path.exists(info["audio"])
    ]


def get_all_sounds():
    """Mengambil semua file audio (.mp3, .wav, .ogg) dari folder assets/sounds untuk Playlist."""
    if not os.path.exists(SOUNDS_DIR):
        return []

    known_files = {os.path.basename(info["audio"]): info["title"] for info in PLAYLIST.values()}
    tracks = []

    for filename in sorted(os.listdir(SOUNDS_DIR)):
        if filename.lower().endswith((".mp3", ".wav", ".ogg")):
            full_path = os.path.join(SOUNDS_DIR, filename)
            title = known_files.get(filename, os.path.splitext(filename)[0].replace("_", " ").title())
            tracks.append({
                "filename": filename,
                "title": title,
                "path": full_path,
            })
    return tracks


def buat_beatmap(song_id):
    if song_id not in PLAYLIST:
        raise KeyError(f"ID lagu '{song_id}' tidak terdaftar di PLAYLIST.")

    song = PLAYLIST[song_id]
    audio_path = song["audio"]
    output_json = song["beatmap"]
    min_gap_ms = song.get("min_gap_ms", 320)

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"File audio tidak ditemukan: {audio_path}")

    y, sr = librosa.load(audio_path, sr=None)
    onset_times = librosa.onset.onset_detect(y=y, sr=sr, units="time", backtrack=True)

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
    if song_id not in PLAYLIST:
        raise KeyError(f"ID lagu '{song_id}' tidak terdaftar di PLAYLIST.")

    audio_path = PLAYLIST[song_id]["audio"]
    play_audio_file(audio_path, volume)


def play_audio_file(audio_path, volume=0.8):
    """Memutar file audio langsung berdasarkan path (digunakan di Playlist)."""
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"File audio tidak ditemukan: {audio_path}")

    pygame.mixer.music.load(audio_path)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play()


def stop_music():
    pygame.mixer.music.stop()


def get_music_pos_ms():
    return pygame.mixer.music.get_pos()