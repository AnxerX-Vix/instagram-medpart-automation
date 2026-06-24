# 🤖 Instagram Media Partner Automation

Script otomatisasi berbasis Python & Playwright untuk melakukan tugas Follow akun & Like postingan sesuai dengan target yang ada di file.

> 🔒 **Aman & Privat:** Script ini berjalan langsung di laptopmu menggunakan browser Google Chrome aslimu. Sesi login (cookies) disimpan lokal di laptopmu, jadi kamu tidak perlu membagikan password akunmu ke orang lain atau takut akun disalahgunakan.

---

## 🛠️ Persiapan Awal (Sebelum Memulai)

Sebelum menjalankan script, pastikan laptopmu sudah terinstal dua perangkat lunak berikut:
1. **Python 3.10+** (Saat menginstal di Windows, pastikan kamu mencentang opsi **"Add Python to PATH"**).
2. **Google Chrome** resmi versi terbaru.

---

## 🚀 Langkah Penggunaan

### 1. Download & Install Dependencies
1. Download seluruh *source code* dari repository ini (bisa via `git clone` atau download file ZIP lalu ekstrak ke sebuah folder).
2. Buka Terminal / Command Prompt (CMD) / PowerShell di laptopmu, lalu masuk ke direktori folder tersebut.
3. Install framework **Playwright** dengan mengetikkan perintah berikut:
   ```bash
   pip install playwright
   ```
4. Selesaikan instalasi browser pendukung milik Playwright dengan mengetik:
   ```bash
   playwright install
   ```

### 2. Setup Konfigurasi Akun
1. Cari file bernama `daftar_akun.example.json` di folder utama.
2. Ubah nama (rename) file tersebut menjadi `daftar_akun.json`.
3. Buka file tersebut menggunakan Notepad atau VS Code, lalu ganti teks `masukkan_username_disini` dengan username Instagram-mu sendiri.

### 3. Amankan Sesi Login (Cuma Dilakukan Sekali)
Langkah ini berguna agar script bisa login secara otomatis di kemudian hari tanpa perlu mengetik password atau melewati verifikasi keamanan berulang kali.

1. Di terminal, jalankan perintah berikut:
   ```bash
   python generate_session.py
   ```
2. Tekan **Enter** di terminal untuk menggunakan username yang sudah kamu atur di Langkah 2.
3. Jendela Google Chrome asli akan terbuka secara otomatis dan mengarah langsung ke halaman Instagram.
4. Silakan lakukan **Login manual** seperti biasa di browser tersebut (masukkan password & selesaikan verifikasi OTP/2FA jika akunmu mengaktifkannya).
5. Setelah kamu berhasil masuk ke halaman Beranda/Feed Instagram-mu, kembali ke jendela terminal tadi, lalu tekan tombol **ENTER**.
6. Jendela browser akan tertutup sendiri secara otomatis, dan status sesi loginmu sudah aman tersimpan di dalam folder `sessions/`.

### 4. Jalankan Bot Otomatisasi!
Sekarang kamu tinggal melepas bot untuk menyelesaikan seluruh daftar syarat media partner secara otomatis tanpa perlu ribet klik satu-satu.

1. Jalankan perintah utama ini di terminal:
   ```bash
   python main_bot.py
   ```
2. Bot akan otomatis membuka browser Chrome, mengunjungi profil target media partner secara bergantian, mengeklik **Follow** (jika belum diikuti), mengeklik **Like** pada postingan teratas lewat sistem pop-up modal, dan mengambil jepretan layar (screenshot).

---

## ⚠️ Catatan Penting
* **Anti-Spam:** Script sengaja dikonfigurasi memiliki jeda acak (*random delay*) antara 10-30 detik di setiap aksi klik agar polanya terlihat natural seperti manusia asli dan aman dari deteksi sistem keamanan Instagram.