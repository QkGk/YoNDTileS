import json
import os
import random
import librosa

AUDIO_PATH = "assets/sounds/twinkle_star.mp3"
OUTPUT_JSON = "assets/sounds/beatmap.json"
MIN_GAP_MS = 320


def buat_beatmap(audio_path, min_gap_ms=320):
    y, sr = librosa.load(audio_path, sr=None)
    onset_times = librosa.onset.onset_detect(y=y, sr=sr, units="time")

    beatmap = []
    last_time_ms = -min_gap_ms

    for t in onset_times:
        time_ms = int(t * 1000)
        if time_ms - last_time_ms >= min_gap_ms:
            beatmap.append({
                "time_ms": time_ms,
                "column": random.randint(0, 3),
                "spawned": False,
                "hit": False,
            })
            last_time_ms = time_ms

    return beatmap


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    data = buat_beatmap(AUDIO_PATH, MIN_GAP_MS)

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"Selesai! Total tile: {len(data)} -> tersimpan di {OUTPUT_JSON}")