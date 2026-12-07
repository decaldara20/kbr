# Tahap 3: Backend Mesin Penalaran Hibrida KBR Akuarium Air Tawar (Team 7)

## Arsitektur Modul
1. `forward_engine.py`: Mesin **Forward Chaining** berbasis `Owlready2` + **Pellet Reasoner** yang memuat `data/aquarium_kbr_v2.owl`, mengonversi input observasi pengguna awam (dimensi tangki cm, sumber air PDAM/sumur/galon, kondisi ruangan AC/panas, observasi air) menjadi proksi kualitatif, menjalankan inferensi SWRL, serta menangkap *Reasoning Trace*.
2. `backward_engine.py`: Mesin **Goal-Driven Backward Chaining** untuk **Task 4** (diagnosa kendala akuarium awam seperti ikan tidak nafsu makan) dan **Task 5** (diagnosa luka fisik mekanis vs penyakit patogen + pemblokiran otomatis obat berbahan tembaga jika ada udang/keong).
3. `trace_formatter.py`: Standarisasi struktur JSON output lengkap dengan jejak aturan aktif (`reasoning_trace`).
4. `main.py`: Server REST API berbasis **FastAPI** dengan dokumentasi interaktif Swagger UI (`/docs`).

## Cara Menjalankan di Lokal (Windows / Linux / Mac)
1. Pastikan Java (JRE/JDK 11+) sudah terinstal agar Pellet Reasoner di `Owlready2` dapat berjalan.
2. Masuk ke folder `backend_kbr` dan instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan pengujian seluruh 5 Task:
   ```bash
   python test_kbr_engine.py
   ```
4. Jalankan server API FastAPI:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
5. Buka browser ke `http://127.0.0.1:8000/docs` untuk menguji langsung endpoint `/api/kbr/catalog` dan `/api/kbr/task-1` hingga `/api/kbr/task-5`.
