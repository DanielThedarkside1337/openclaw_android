# Manual Book MONARCH CREATOR

Panduan memasang dan memakai OpenClaw, agen AI bergaya terminal yang bisa membaca dan menulis file, membuka web, serta menyimpan memori, langsung dari HP Android.

Versi 1.0Penulis: Daniel KristianXII TKJ 2

**Daftar isi**

1. [Tentang aplikasi](#tentang)
2. [Yang perlu disiapkan](#syarat)
3. [Instalasi di Android](#install)
4. [Konfigurasi awal](#konfigurasi)
5. [Mengenal antarmuka](#antarmuka)
6. [Cara memakai](#pakai)
7. [Alat bantu agen](#tools)
8. [Sistem memori](#memory)
9. [Contoh instruksi](#contoh)
10. [Keamanan](#aman)
11. [Pemecahan masalah](#masalah)

## Tentang aplikasi

LEMED CREATOR adalah antarmuka (dibuat dengan Kivy) untuk agen AI bernama OpenClaw. Kamu memilih sebuah folder proyek, menulis tugas dalam bahasa biasa, lalu OpenClaw bekerja sendiri: ia menjelaskan rencananya, memanggil alat yang dibutuhkan, membaca hasilnya, dan mengulang sampai tugas selesai atau batas 20 iterasi tercapai.

Agen ini tersambung ke model AI lewat layanan OpenRouter, sehingga kamu butuh internet dan API key.

## Yang perlu disiapkan

- HP Android dengan RAM minimal 2 GB.
- Koneksi internet yang stabil.
- Akun OpenRouter dan API key (tersedia model gratis).
- File `openclaw.py`.

## Instalasi di Android

### Langkah 1 — Pasang Pydroid 3

1. Buka **Play Store**, cari **Pydroid 3**, lalu pasang.
2. Pasang juga **Pydroid repository plugin**. Plugin ini wajib agar library bisa diunduh.

### Langkah 2 — Pasang library

1. Buka Pydroid 3, ketuk menu **☰** di kiri atas, lalu pilih **Pip**.
2. Pasang tiga library berikut satu per satu, ketuk **INSTALL** setiap kali:

```
kivy
requests
beautifulsoup4
```

Library `requests` dipakai untuk memanggil API dan membuka web. `beautifulsoup4` dipakai untuk mengambil teks dari halaman web.

### Langkah 3 — Simpan dan buka file

1. Salin `openclaw.py` ke penyimpanan HP.
2. Di Pydroid 3, buka file itu lewat menu **Open**.
3. Izinkan akses penyimpanan jika diminta, karena aplikasi perlu membaca folder proyekmu.

**Tips**Jika instalasi Kivy gagal, pastikan plugin repository sudah terpasang dan koneksi internet tidak terputus, lalu ulangi.

## Konfigurasi awal

Di bagian atas `openclaw.py` ada tiga variabel yang masih kosong. Isi sebelum menjalankan:

```
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = ""   # boleh kosong, bisa diisi lewat aplikasi
DEFAULT_MODEL      = "openai/gpt-4o-mini"
```

1. Daftar di **openrouter.ai**, buat API key di menu Keys.
2. Pilih model di halaman Models. Salin ID modelnya, misalnya `openai/gpt-4o-mini`.
3. Pilih model yang mendukung **tool calling**. Tanpa itu, agen tidak bisa memanggil alat.

**Jangan simpan API key di file jika kodenya akan dibagikan**Lebih aman mengosongkan `OPENROUTER_API_KEY` dan mengetik key lewat kolom API KEY di aplikasi setiap kali dipakai. Jangan unggah key ke GitHub.

## Mengenal antarmuka

### Panel kiri: pengaturan

| Elemen | Fungsi |
| --- | --- |
| API KEY | Tempat mengetik key OpenRouter. Tampil sebagai bintang (\*). |
| MODEL | ID model AI yang dipakai. |
| WORKSPACE FOLDER | Folder proyek yang dikerjakan agen. Isi lewat tombol **BROWSE**. |
| INSTRUCTION PROMPT | Kolom untuk menulis tugas bagi OpenClaw. |
| STATUS | Menunjukkan IDLE (siap) atau RUNNING (sedang bekerja). |
| EXECUTE OpenClaw | Tombol hijau untuk memulai tugas. |
| CLEAR TERMINAL | Membersihkan log dan menampilkan banner awal. |

### Panel kanan: terminal

- **Log** menampilkan pikiran agen (ungu), pemanggilan alat (kuning), hasil alat (hijau), dan error (merah).
- **ITER x/20** di pojok kanan atas menunjukkan iterasi yang sedang berjalan.
- **Baris perintah** di bawah dipakai untuk perintah cepat (lihat Bab 6).

## Cara memakai

1. Ketik API key dan ID model di panel kiri.
2. Ketuk **📁 BROWSE**, pilih folder proyek, lalu ketuk **Pilih Folder**.
3. Tulis tugas di **INSTRUCTION PROMPT**. Makin jelas, makin baik hasilnya.
4. Ketuk **▶ EXECUTE OpenClaw**. Status berubah menjadi RUNNING.
5. Pantau terminal. Agen akan menjelaskan rencananya sebelum setiap langkah.
6. Saat muncul **Tugas selesai!**, status kembali ke IDLE.

Selama RUNNING, tombol Execute tidak bisa dipakai lagi sampai proses selesai.

### Perintah di baris terminal

| Perintah | Hasil |
| --- | --- |
| `help` | Menampilkan daftar perintah. |
| `clear` | Membersihkan terminal. |
| `memory` | Menampilkan isi memori tersimpan. |
| `status` | Menampilkan apakah agen sedang berjalan. |

## Alat bantu agen

OpenClaw memiliki enam alat yang ia pilih sendiri sesuai kebutuhan tugas.

| Alat | Fungsi |
| --- | --- |
| `list_files` | Melihat isi sebuah folder. |
| `read_file` | Membaca isi file. |
| `write_file` | Menulis atau menimpa file. Dipakai untuk memperbaiki kode. |
| `browse_web` | Membuka URL dan mengambil teksnya (maksimal 3000 karakter). |
| `save_to_memory` | Menyimpan fakta atau tugas penting. |
| `read_memory` | Membaca semua memori tersimpan. |

Setiap kali alat dipanggil, terminal menampilkan nama alat beserta argumennya, lalu 300 karakter pertama dari hasilnya.

## Sistem memori

Memori disimpan di file `openclaw_memory.json` pada folder tempat aplikasi dijalankan. Isinya berupa daftar `facts` (fakta) dan `tasks` (tugas). Setiap kali tugas baru dimulai, isi memori dikirim ke agen sehingga ia ingat konteks sebelumnya.

Untuk mereset memori, hapus file `openclaw_memory.json`.

## Contoh instruksi

Instruksi yang baik menyebut file, tujuan, dan batasan.

```
Baca semua file .py di folder ini, cari penyebab error
"IndexError" di main.py, lalu perbaiki. Jelaskan perubahanmu.
```

```
Buat file README.md yang menjelaskan fungsi setiap file
di proyek ini dalam bahasa Indonesia.
```

```
Cari di web cara memakai library requests dengan timeout,
lalu tambahkan timeout 15 detik ke semua pemanggilan di app.py.
Simpan ringkasannya ke memori.
```

## Keamanan

**Agen menulis file tanpa meminta konfirmasi**Alat `write_file` menimpa file langsung. Salin proyekmu sebagai cadangan sebelum menjalankan tugas yang mengubah kode.

**Akses file tidak dibatasi ke folder workspace**Folder yang dipilih hanya diberitahukan ke agen sebagai konteks. Alat file sebenarnya bisa membaca atau menulis path mana pun yang diizinkan Android. Jangan beri tugas yang menyentuh file penting di luar proyek.

- Rahasiakan API key dan jangan masukkan ke repositori publik.
- Isi halaman web yang dibuka agen bisa memengaruhi keputusannya. Periksa log terminal untuk memastikan langkahnya masuk akal.
- Pantau log selama agen bekerja, dan tutup aplikasi jika ada yang janggal.

## Pemecahan masalah

| Gejala | Penyebab dan solusi |
| --- | --- |
| Muncul "Harap pilih folder workspace" | Pilih folder lewat BROWSE sebelum menekan Execute. |
| Muncul "Harap masukkan instruksi prompt" | Kolom Instruction Prompt masih kosong. |
| API Error 401 | API key salah atau kosong. Periksa lagi key di OpenRouter. |
| API Error 404 atau model tidak ditemukan | ID model salah ketik, atau model tidak mendukung tool calling. |
| URL API kosong / error koneksi | `OPENROUTER_API_URL` belum diisi. Lihat Bab 4. |
| Agen berhenti di "Batas iterasi (20x)" | Tugas terlalu besar. Pecah menjadi tugas yang lebih kecil. |
| Terminal tidak merespons lama | Panggilan API belum diberi batas waktu. Periksa sinyal internet, lalu mulai ulang aplikasi. |
| Folder tidak terbaca | Berikan izin penyimpanan untuk Pydroid 3 di pengaturan Android. |
| Tampilan terlalu besar atau kecil | Ukuran jendela diatur 1280×720 untuk layar lebar. Di HP, putar layar ke mode lanskap. |
| Gagal memasang Kivy | Pastikan Pydroid repository plugin terpasang, lalu ulangi instalasi. |

LEMED CREATOR · OpenClaw v1.0 · Daniel Kristian, XII TKJ 2
