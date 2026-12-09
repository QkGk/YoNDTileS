import json
import os
import random
import librosa
import numpy as np
import pygame

# Naik 2 tingkat dari core/musicConfig.py menuju root ProjectPianoo/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")

PLAYLIST = {
    "happy_birthday": {
        "title": "Happy Birthday",
        "artist": "Traditional",
        "duration": "01:56",
        "bpm": 90,
        "genre": "Traditional",
        "audio": os.path.join(SOUNDS_DIR, "happy_birthday.mp3"),
        "beatmap": os.path.join(SOUNDS_DIR, "beatmap_happy_birthday.json"),
        "min_gap_ms": 580,   # Jarak minimal antar tile (lebih renggang)
        "onset_delta": 0.12, # Ambang sensitivitas (makin besar = makin sedikit tile)
    },
    "river_flows": {
        "title": "River Flows in You",
        "artist": "Yiruma",
        "duration": "02:14",
        "bpm": 136,
        "genre": "Classical",
        "audio": os.path.join(SOUNDS_DIR, "river_flows.mp3"),
        "beatmap": os.path.join(SOUNDS_DIR, "beatmap_river_flows.json"),
        "min_gap_ms": 680,   # Menyaring arpeggio cepat agar ambil melodi utama saja
        "onset_delta": 0.20,
    },
    "twinkle_star": {
        "title": "Twinkle Twinkle Little Star",
        "artist": "Traditional",
        "duration": "01:40",
        "bpm": 100,
        "genre": "Lullaby",
        "audio": os.path.join(SOUNDS_DIR, "twinkle_star.mp3"),
        "beatmap": os.path.join(SOUNDS_DIR, "beatmap_twinkle.json"),
        "min_gap_ms": 580,
        "onset_delta": 0.12,
    },
}


def _format_duration(seconds):
    """Mengubah detik menjadi format MM:SS."""
    total_sec = max(0, int(round(seconds)))
    minutes, secs = divmod(total_sec, 60)
    return f"{minutes:02d}:{secs:02d}"


def get_audio_metadata(audio_path):
    """Membaca durasi asli (MM:SS) dan estimasi BPM dari file audio menggunakan librosa."""
    try:
        duration_sec = librosa.get_duration(path=audio_path)
        y, sr = librosa.load(audio_path, sr=22050, duration=30.0)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        bpm_val = int(round(float(np.atleast_1d(tempo)[0])))
        return _format_duration(duration_sec), bpm_val
    except Exception:
        return "02:30", 120


def get_playlist():
    """Mengembalikan daftar lagu terdaftar beserta durasi, BPM, dan genre."""
    playlist_items = []
    for song_id, info in PLAYLIST.items():
        if os.path.exists(info["audio"]):
            duration = info.get("duration")
            bpm = info.get("bpm")

            # Jika duration atau bpm belum diisi di PLAYLIST, baca otomatis dari file audio
            if not duration or not bpm:
                auto_dur, auto_bpm = get_audio_metadata(info["audio"])
                duration = duration or auto_dur
                bpm = bpm or auto_bpm

            playlist_items.append({
                "id": song_id,
                "title": info["title"],
                "artist": info.get("artist", ""),
                "audio": info["audio"],
                "duration": duration,
                "bpm": bpm,
                "genre": info.get("genre", "Piano"),
            })
    return playlist_items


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
    min_gap_ms = song.get("min_gap_ms", 600)
    onset_delta = song.get("onset_delta", 0.18)

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"File audio tidak ditemukan: {audio_path}")

    y, sr = librosa.load(audio_path, sr=None)

    # Hitung amplop energi ketukan (onset strength) untuk memfilter not lemah
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    onset_frames = librosa.onset.onset_detect(
        onset_envelope=onset_env,
        sr=sr,
        units="frames",
        backtrack=True,
        delta=onset_delta,  # Hanya mendeteksi ketukan piano yang cukup tegas
        wait=int(sr / 512 * (min_gap_ms / 1000.0)),
    )
    onset_times = librosa.frames_to_time(onset_frames, sr=sr)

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


if __name__ == "__main__":
    for sid in PLAYLIST:
        if os.path.exists(PLAYLIST[sid]["audio"]):
            bm = buat_beatmap(sid)
            print(f"[{sid}] Berhasil dibuat -> Total tile: {len(bm)}")
        else:
            print(f"[{sid}] File audio tidak ditemukan: {PLAYLIST[sid]['audio']}")