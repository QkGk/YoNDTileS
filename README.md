# ProjectPianoo — YoNDTileS

**YoNDTileS** adalah game ritme *Piano Tiles* interaktif berbasis **Computer Vision** dan **Hand Tracking** yang dibuat menggunakan Python. Pemain menekan *tiles* yang jatuh mengikuti irama musik menggunakan gerakan jari telunjuk yang dideteksi secara *real-time* melalui webcam.

> Project Ujian Akhir Semester — Pemrograman Dasar (PEMDAS)

---

## Fitur Utama

- **Kontrol Hand Tracking Real-Time**: Mendeteksi koordinat ujung jari telunjuk pemain tanpa perlu menyentuh layar atau keyboard.
- **Webcam Terintegrasi di Semua Layar**: Tampilan kamera langsung (*live feed*) berada di pojok kanan atas pada seluruh layar dengan indikator bingkai otomatis saat tangan terdeteksi.
- **Alur Permainan Lengkap**: Navigasi terstruktur mulai dari *Main Menu*, pemilihan lagu di *Pre-Game*, *Gameplay* 4 kolom yang tersinkronisasi dengan *beatmap*, hingga layar *After-Game* (skor & akurasi).
- **Pemutar Musik (Playlist)**: Fitur pemutar lagu bawaan untuk mendengarkan koleksi audio yang tersimpan di dalam proyek.

---

## API, Library & Model yang Digunakan

Proyek ini membutuhkan beberapa pustaka dan API utama berikut:

1. **MediaPipe Tasks Vision API (`mediapipe`)**
   - Menggunakan `HandLandmarker` API untuk mendeteksi 21 titik sendi tangan (*hand landmarks*) dan mengambil posisi ujung jari telunjuk (*Index Finger Tip*).
   - Membutuhkan file model pre-trained **`hand_landmarker.task`** yang disimpan di dalam folder `assets/`.
2. **OpenCV (`opencv-python`)**
   - Mengakses perangkat kamera/webcam (`cv2.VideoCapture`), membalik tampilan secara horizontal (*mirroring*), dan mengonversi format warna frame sebelum dirender ke layar game.
3. **Pygame (`pygame`)**
   - Mengelola *window* utama, rendering antarmuka tiap layar, pergerakan *tiles*, deteksi tumbukan (*collision*), serta pemutaran efek suara dan musik melalui `pygame.mixer`.

---

## Struktur Proyek

```text
ProjectPianoo/
├── assets/
│   ├── images/                # Aset gambar dan elemen visual
│   ├── screens/               # Aset latar/komponen layar
│   ├── sounds/                # Koleksi file audio lagu (.mp3 / .wav)
│   └── hand_landmarker.task   # File model MediaPipe Hand Landmarker
├── core/
│   ├── __init__.py
│   ├── config.py              # Konfigurasi umum aplikasi & path aset
│   └── musicConfig.py         # Konfigurasi playlist, beatmap, dan pemutar audio
├── screens/
│   ├── __init__.py
│   ├── main_menu.py           # Menu utama (Start, Playlist, Settings, Credits, Exit)
│   ├── pre_game.py            # Layar pemilihan lagu sebelum mulai bermain
│   ├── gameplay.py            # Logika utama permainan & layar After-Game
│   ├── playlist.py            # Pemutar lagu dari folder assets/sounds
│   ├── settings.py            # Halaman pengaturan game
│   └── credits.py             # Halaman informasi pengembang
├── main.py                    # Entry point utama, state manager & integrasi webcam
├── requirements.txt           # Daftar dependensi Python
└── README.md                  # Dokumentasi proyek