# Cek Scammer

Alat terminal (Python) untuk memeriksa tanda penipuan pada nomor, pesan, dan link.
Berjalan offline, tanpa library tambahan, tidak mengirim data ke mana pun.

## Yang dibutuhkan
Python 3.8 atau lebih baru.

## Instalasi
**Windows:** pasang Python dari python.org (centang "Add Python to PATH").

**Android (Termux):** `pkg install python git`

**Linux:** `sudo apt install python3 git`

Lalu ambil kodenya (atau unduh ZIP dari tombol Code di GitHub):

    git clone https://github.com/Heresthesia09/Check-Scammer
    cd Check-Scammer

## Menjalankan

    python cek_scammer.py

Di Linux pakai `python3`.

## Menu
| Menu | Isi | Contoh |
|---|---|---|
| 1 Cek nomor | Nomor telepon | `0812-0000-0000` |
| 2 Cek pesan | Isi chat/SMS dalam satu baris | `Selamat Anda menang, kirim OTP` |
| 3 Cek link | Alamat web | `http://bca-hadiah.example.com` |
| 4 Lapor nomor | Nomor dan kronologi singkat | disimpan di `laporan.json` |
| 0 Keluar | | |

## Membaca hasil
- **TINGGI (60-100):** jangan balas, jangan klik, jangan transfer.
- **SEDANG (25-59):** verifikasi lewat kontak resmi.
- **TIDAK TERDETEKSI (0-24):** belum tentu aman.

## Batasan
- Database nomor hanya berisi laporan yang Anda masukkan sendiri.
- Deteksi memakai aturan kata kunci sederhana, bisa salah.
- `laporan.json` berisi data pribadi: jangan diupload (sudah ada di `.gitignore`).

## Jika sudah tertipu
Segera hubungi bank Anda, lalu lapor ke iasc.ojk.go.id (Indonesia Anti-Scam Centre).
