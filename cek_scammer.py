#!/usr/bin/env python3
"""Cek Scammer: periksa nomor telepon, isi pesan, dan link. Tanpa library tambahan."""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

DB = Path(__file__).with_name("laporan.json")

# (pola, poin, alasan)
POLA_PESAN = [
    (r"\botp\b|kode (verifikasi|rahasia)|\bpin\b|\bcvv\b|password|kata sandi", 40, "Menyinggung OTP/PIN/password"),
    (r"\.apk\b|(install|instal|unduh|download) aplikasi", 40, "Mengajak memasang aplikasi/APK"),
    (r"selamat.{0,40}(menang|terpilih)|\b(hadiah|undian|giveaway)\b", 30, "Iming-iming hadiah"),
    (r"transfer|kirim (uang|dana)|biaya (admin|pencairan|pendaftaran)|deposit|top ?up", 25, "Meminta uang"),
    (r"segera|sekarang juga|hari ini juga|diblokir|dibekukan|hangus", 15, "Mendesak atau mengancam"),
    (r"(kerja|kerjaan|tugas).{0,40}(komisi|like|follow|paruh waktu)|part ?time", 25, "Tawaran kerja komisi mudah"),
    (r"(profit|untung|cuan).{0,30}(pasti|dijamin|\d+ ?%)|dijamin (profit|untung|cuan)", 30, "Janji untung pasti"),
]
PEMENDEK = {"bit.ly", "s.id", "tinyurl.com", "cutt.ly", "t.co", "is.gd", "rebrand.ly"}
# merek -> domain resmi
MEREK = {
    "bca": ("bca.co.id", "klikbca.com"),
    "bri": ("bri.co.id",),
    "bni": ("bni.co.id",),
    "mandiri": ("bankmandiri.co.id",),
    "dana": ("dana.id",),
    "shopee": ("shopee.co.id", "shopee.com"),
    "tokopedia": ("tokopedia.com",),
}


def normal_nomor(teks):
    angka = re.sub(r"\D", "", teks)
    if angka.startswith("0"):
        angka = "62" + angka[1:]
    elif angka.startswith("8"):
        angka = "62" + angka
    return angka if 8 <= len(angka) <= 15 else None


def muat():
    if not DB.exists():
        return {}
    try:
        return json.loads(DB.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        sys.exit(f"Gagal membaca {DB.name}. Perbaiki atau hapus file itu.")


def cek_link(url):
    if "://" not in url:
        url = "http://" + url
    try:
        bagian = urlsplit(url)
        host = (bagian.hostname or "").lower().rstrip(".")
    except ValueError:
        return 30, ["Link tidak bisa dibaca"]
    skor, alasan = 0, []

    def tambah(poin, teks):
        nonlocal skor
        skor += poin
        alasan.append(teks)

    if bagian.scheme != "https":
        tambah(10, "Tidak memakai https")
    if "@" in bagian.netloc:
        tambah(40, "Ada '@' yang menyamarkan tujuan link")
    if re.fullmatch(r"[\d.]+", host):
        tambah(40, "Memakai alamat IP, bukan nama domain")
    if "xn--" in host or not host.isascii():
        tambah(30, "Domain memakai karakter yang bisa menipu mata")
    if host in PEMENDEK:
        tambah(25, "Link dipendekkan, tujuan asli tersembunyi")
    if bagian.path.lower().endswith(".apk"):
        tambah(60, "Mengunduh file APK")
    kata = set(re.split(r"[.\-]", host))
    for merek, resmi in MEREK.items():
        asli = any(host == d or host.endswith("." + d) for d in resmi)
        if merek in kata and not asli:
            tambah(50, f"Menyebut '{merek}' tapi bukan domain resmi yang dikenal")
    return skor, alasan


def cek_pesan(teks):
    skor, alasan = 0, []
    for pola, poin, sebab in POLA_PESAN:
        if re.search(pola, teks, re.IGNORECASE):
            skor += poin
            alasan.append(sebab)
    for url in re.findall(r"(?:https?://|www\.)\S+|\b(?:bit\.ly|s\.id|cutt\.ly)/\S+", teks, re.IGNORECASE):
        poin, sebab = cek_link(url.rstrip(".,)!?"))
        skor += poin
        alasan += sebab
    return skor, alasan


def tampilkan(skor, alasan):
    skor = min(skor, 100)
    level = "TINGGI" if skor >= 60 else "SEDANG" if skor >= 25 else "TIDAK TERDETEKSI"
    print(f"\nRisiko: {level} (skor {skor}/100)")
    for a in alasan:
        print(f" - {a}")
    print("Catatan: ini hanya indikasi. Skor rendah belum tentu aman.")


def cek_internet(nomor):
    """Reputasi nomor dari IPQualityScore. Aktif hanya jika IPQS_API_KEY diisi."""
    kunci = os.environ.get("IPQS_API_KEY", "").strip()
    if not kunci:
        print("Cek internet nonaktif (IPQS_API_KEY belum diisi).")
        return
    url = f"https://www.ipqualityscore.com/api/json/phone/{kunci}/{nomor}"
    try:
        with urllib.request.urlopen(url, timeout=15) as respons:
            data = json.load(respons)
        if not data.get("success"):
            print(f"Layanan menolak: {data.get('message', 'tanpa keterangan')}")
            return
    except (OSError, ValueError, AttributeError):
        # Pesan error asli tidak ditampilkan karena URL-nya memuat API key
        print("Gagal menghubungi layanan. Periksa internet dan API key.")
        return
    ya_tidak = {True: "Ya", False: "Tidak"}
    print("\nTag dari IPQualityScore:")
    for label, kolom in (
        ("Nomor valid", "valid"),
        ("Penyalahgunaan baru-baru ini", "recent_abuse"),
        ("Ditandai berisiko", "risky"),
        ("Ditandai spammer", "spammer"),
        ("Nomor VOIP", "VOIP"),
    ):
        print(f" - {label}: {ya_tidak.get(data.get(kolom), 'Tidak diketahui')}")
    print(f" - Operator: {data.get('carrier') or 'Tidak diketahui'}")
    print(f" - Skor penipuan: {data.get('fraud_score', 'Tidak diketahui')}/100")


def cek_nomor(teks):
    nomor = normal_nomor(teks)
    if not nomor:
        print("Nomor tidak valid.")
        return
    catatan = muat().get(nomor, [])
    print(f"\nNomor +{nomor}: {len(catatan)} laporan di database lokal Anda")
    for c in catatan:
        print(f" - {c}")
    if not nomor.startswith("62"):
        print("Perhatian: nomor luar negeri.")
    cek_internet(nomor)
    print("Cek juga di aduannomor.id dan cekrekening.id")


def lapor(teks, keterangan):
    nomor = normal_nomor(teks)
    if not nomor or not keterangan.strip():
        print("Nomor tidak valid atau keterangan kosong.")
        return
    data = muat()
    data.setdefault(nomor, []).append(keterangan.strip())
    DB.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Laporan disimpan.")


def menu():
    while True:
        print("\n=== CEK SCAMMER ===\n1. Cek nomor\n2. Cek pesan\n3. Cek link\n4. Lapor nomor\n0. Keluar")
        pilih = input("Pilih: ").strip()
        if pilih == "0":
            break
        if pilih == "1":
            cek_nomor(input("Nomor: "))
        elif pilih == "2":
            tampilkan(*cek_pesan(input("Tempel pesan (satu baris): ")))
        elif pilih == "3":
            tampilkan(*cek_link(input("Link: ").strip()))
        elif pilih == "4":
            lapor(input("Nomor: "), input("Keterangan: "))
        else:
            print("Pilihan tidak ada.")


if __name__ == "__main__":
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print()
