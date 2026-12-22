# IoT Drive Data Visualizer

Program Python yang mengambil data dari Google Drive memakai Google Drive API, lalu menampilkannya dalam bentuk visual. Tugas lanjutan mata kuliah IoT.

Data yang diambil adalah gambar webcam yang diunggah program Tugas 14 ke folder `IoT-Webcam-Captures`. Program mengunduh gambar yang belum ada di laptop, lalu menampilkan galeri dan grafik dalam satu jendela.

## Identitas

| Data        | Isi                              |
| ----------- | -------------------------------- |
| Nama        | Eko Muchamad Haryono             |
| NIM         | 0110223079                       |
| Kelompok    | AquaSense - Automatic Rain Gauge |
| Mata kuliah | IoT, Kelas Senin                 |

## Tugas

Kode Python: gunakan API untuk fetch data dari Google Drive, dan tampilkan output visual menggunakan Python.

## Kebutuhan

- Python 3.10 atau lebih baru
- Akun Google yang dipakai di Tugas 14
- Folder `IoT-Webcam-Captures` di Google Drive yang berisi gambar dari program Tugas 14

## Pengaturan Google Drive API

Program ini memakai project Google Cloud dan OAuth client yang sama dengan Tugas 14. Salin file `credentials/credentials.json` dari project Tugas 14 ke folder `credentials/` di project ini.

Scope yang dipakai sama, yaitu `drive.file`. Dengan scope ini program hanya bisa membaca file yang dibuat oleh aplikasi yang sama, jadi gambar dari program webcam bisa dibaca, tetapi file lain di Drive tidak.

Selama aplikasi di Google Auth Platform masih berstatus **Testing**, login hanya berlaku 7 hari. Setelah itu program meminta login ulang di browser. Supaya tidak perlu login ulang setiap minggu, ubah statusnya menjadi **In production** di menu **Audience**. Scope `drive.file` tidak memerlukan verifikasi dari Google.

## Cara menjalankan

Pasang library:

```
pip install -r requirements.txt
```

Salin `.env.example` menjadi `.env`. Nilai bawaannya sudah bisa dipakai.

| Variabel            | Bawaan                | Arti                                    |
| ------------------- | --------------------- | --------------------------------------- |
| `DRIVE_FOLDER_NAME` | `IoT-Webcam-Captures` | Nama folder di Google Drive yang dibaca |
| `DOWNLOAD_DIR`      | `downloads`           | Folder lokal untuk hasil unduhan        |

Jalankan:

```
python main.py
```

Saat pertama dijalankan, browser terbuka untuk login Google. Token disimpan di `credentials/token.json`, jadi login berikutnya tidak perlu browser.

Program berjalan sekali setiap perintah dijalankan, tidak otomatis berulang. Urutannya:

1. Mencari folder `IoT-Webcam-Captures` di Google Drive.
2. Membaca daftar semua gambar di dalamnya, termasuk di subfolder tanggal.
3. Mengunduh gambar yang belum ada ke `downloads/<tanggal>/`. Gambar yang sudah pernah diunduh dilewati.
4. Menyimpan daftar gambar ke `output/daftar_gambar.csv`.
5. Membuat tampilan visual, menyimpannya ke `output/dashboard.png`, lalu membukanya di jendela baru.

Untuk menyimpan gambar tanpa membuka jendela:

```
python main.py --no-show
```

## Tampilan yang dihasilkan

| Bagian                     | Isi                                                                                                |
| -------------------------- | -------------------------------------------------------------------------------------------------- |
| Ringkasan                  | Jumlah gambar, total ukuran, jumlah hari, dan waktu data diambil                                   |
| Gambar terbaru             | 8 gambar terakhir beserta waktu pengambilannya                                                     |
| Waktu pengambilan per hari | Satu baris per tanggal, satu titik per gambar. Jarak antartitik menunjukkan jarak antargambar      |
| Ukuran file per gambar     | Ukuran tiap gambar dalam KB. Gambar yang gelap atau rusak biasanya jauh lebih kecil dari yang lain |

Waktu pengambilan dibaca dari nama file (`webcam_YYYY-MM-DD_HH-MM-SS.jpg`). Kalau nama file tidak sesuai pola itu, yang dipakai adalah waktu unggah dari Google Drive.

## Struktur project

```
iot-drive-data-visualizer-aquasense/
├── main.py                       alur utama program
├── drive_visualizer/
│   ├── config.py                 membaca .env
│   ├── logger.py                 log ke terminal dan logs/app.log
│   ├── drive_client.py           login, membaca isi folder, dan mengunduh dari Drive
│   └── visualize.py              galeri dan grafik dengan matplotlib
├── credentials/                  credentials.json dan token.json, tidak diunggah ke GitHub
├── downloads/                    gambar hasil unduhan
└── output/                       dashboard.png dan daftar_gambar.csv
```
