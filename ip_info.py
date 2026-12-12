"""
Aplikasi Info Alamat IPv4/IPv6
Kelompok 9 - Workshop Jaringan Komputer 4 (DEVASC)
Anggota: Raihan Pratama, M. Ilham Kamal, Iqbal Maulana Putra

Aplikasi ini menerima alamat IPv4 atau IPv6, memeriksa apakah alamat
tersebut valid, lalu mengambil informasi lokasinya dari REST API
ip-api.com. Informasi yang ditampilkan antara lain negara, kota,
penyedia layanan internet (ISP), koordinat, dan zona waktu.

Fitur dasar dibuat pada Activity 3. Pada Activity 4 aplikasi
dikembangkan dari backlog dengan tambahan riwayat pencarian, ekspor
hasil ke JSON dan CSV, serta pencarian banyak alamat sekaligus
(batch) dari file.

Cara menjalankan:
    python3 ip_info.py 8.8.8.8
    python3 ip_info.py 2001:4860:4860::8888
    python3 ip_info.py --batch daftar_ip.txt --csv hasil.csv
    python3 ip_info.py --riwayat
    python3 ip_info.py            (mode interaktif)
"""

import argparse
import csv
import ipaddress
import json
import os
from datetime import datetime

import requests

# Endpoint REST API yang dipakai. Layanan ini gratis dan tidak
# membutuhkan API key, jadi aplikasi bisa langsung dijalankan.
API_URL = "http://ip-api.com/json/{ip}"

# File tempat riwayat pencarian disimpan.
FILE_RIWAYAT = "riwayat.json"


def periksa_alamat(teks):
    """Memeriksa alamat IP yang dimasukkan pengguna.

    Mengembalikan dictionary berisi hasil pemeriksaan, atau None
    kalau teks yang dimasukkan bukan alamat IP yang valid.
    """
    teks = teks.strip()
    try:
        alamat = ipaddress.ip_address(teks)
    except ValueError:
        return None

    return {
        "ip": str(alamat),
        "versi": alamat.version,
        "privat": alamat.is_private,
        "loopback": alamat.is_loopback,
        "multicast": alamat.is_multicast,
        "reserved": alamat.is_reserved,
        "global": alamat.is_global,
    }


def jenis_alamat(pemeriksaan):
    """Menentukan sebutan jenis alamat dari hasil pemeriksaan."""
    if pemeriksaan["global"]:
        return "publik"
    if pemeriksaan["loopback"]:
        return "loopback"
    if pemeriksaan["multicast"]:
        return "multicast"
    if pemeriksaan["privat"]:
        return "privat"
    return "reserved"


def ambil_info_dari_api(ip):
    """Mengambil informasi lokasi alamat IP dari REST API.

    Mengembalikan dictionary hasil dari API. Kalau permintaan gagal,
    misalnya tidak ada koneksi internet, fungsi ini mengembalikan
    dictionary dengan kunci "error" berisi pesan kegagalannya.
    """
    try:
        respons = requests.get(API_URL.format(ip=ip), timeout=10)
        respons.raise_for_status()
    except requests.exceptions.RequestException as err:
        return {"error": f"Gagal menghubungi API: {err}"}

    data = respons.json()
    if data.get("status") != "success":
        pesan = data.get("message", "Alamat tidak ditemukan di database API")
        return {"error": pesan}

    return data


def buat_catatan(pemeriksaan, info):
    """Menyusun satu catatan hasil pencarian.

    Catatan ini dipakai untuk ditampilkan, disimpan ke riwayat,
    dan diekspor ke JSON atau CSV, jadi bentuknya dibuat rata.
    """
    catatan = {
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ip": pemeriksaan["ip"],
        "versi": f"IPv{pemeriksaan['versi']}",
        "jenis": jenis_alamat(pemeriksaan),
        "negara": "",
        "wilayah": "",
        "kota": "",
        "kode_pos": "",
        "koordinat": "",
        "zona_waktu": "",
        "isp": "",
        "organisasi": "",
        "as": "",
        "keterangan": "",
    }

    if info is None:
        catatan["keterangan"] = "Alamat ini tidak memiliki informasi lokasi publik."
    elif "error" in info:
        catatan["keterangan"] = info["error"]
    else:
        catatan["negara"] = f"{info.get('country', '')} ({info.get('countryCode', '')})"
        catatan["wilayah"] = info.get("regionName", "")
        catatan["kota"] = info.get("city", "")
        catatan["kode_pos"] = info.get("zip", "")
        catatan["koordinat"] = f"{info.get('lat', '')}, {info.get('lon', '')}"
        catatan["zona_waktu"] = info.get("timezone", "")
        catatan["isp"] = info.get("isp", "")
        catatan["organisasi"] = info.get("org", "")
        catatan["as"] = info.get("as", "")

    return catatan


def tampilkan_catatan(catatan):
    """Menampilkan satu catatan hasil pencarian ke layar."""
    print()
    print(f"Alamat IP   : {catatan['ip']}")
    print(f"Versi       : {catatan['versi']}")
    print(f"Jenis       : {catatan['jenis']}")

    if catatan["keterangan"]:
        print(f"Keterangan  : {catatan['keterangan']}")
        return

    print(f"Negara      : {catatan['negara']}")
    print(f"Wilayah     : {catatan['wilayah']}")
    print(f"Kota        : {catatan['kota']}")
    print(f"Kode pos    : {catatan['kode_pos'] or '-'}")
    print(f"Koordinat   : {catatan['koordinat']}")
    print(f"Zona waktu  : {catatan['zona_waktu']}")
    print(f"ISP         : {catatan['isp']}")
    print(f"Organisasi  : {catatan['organisasi'] or '-'}")
    print(f"AS          : {catatan['as']}")


def simpan_ke_riwayat(catatan):
    """Menambahkan catatan ke file riwayat pencarian."""
    riwayat = []
    if os.path.exists(FILE_RIWAYAT):
        try:
            with open(FILE_RIWAYAT, encoding="utf-8") as berkas:
                riwayat = json.load(berkas)
        except (json.JSONDecodeError, OSError):
            riwayat = []

    riwayat.append(catatan)
    with open(FILE_RIWAYAT, "w", encoding="utf-8") as berkas:
        json.dump(riwayat, berkas, indent=2, ensure_ascii=False)


def tampilkan_riwayat():
    """Menampilkan isi riwayat pencarian yang pernah dilakukan."""
    if not os.path.exists(FILE_RIWAYAT):
        print("Riwayat masih kosong, belum ada pencarian yang tersimpan.")
        return

    with open(FILE_RIWAYAT, encoding="utf-8") as berkas:
        riwayat = json.load(berkas)

    if not riwayat:
        print("Riwayat masih kosong, belum ada pencarian yang tersimpan.")
        return

    print(f"Riwayat pencarian ({len(riwayat)} catatan):")
    for nomor, catatan in enumerate(riwayat, start=1):
        lokasi = catatan["kota"] or catatan["keterangan"]
        print(f"{nomor}. [{catatan['waktu']}] {catatan['ip']} "
              f"({catatan['versi']}, {catatan['jenis']}) - {lokasi}")


def ekspor_json(daftar_catatan, nama_file):
    """Menyimpan daftar catatan ke file JSON."""
    with open(nama_file, "w", encoding="utf-8") as berkas:
        json.dump(daftar_catatan, berkas, indent=2, ensure_ascii=False)
    print(f"Hasil diekspor ke {nama_file}")


def ekspor_csv(daftar_catatan, nama_file):
    """Menyimpan daftar catatan ke file CSV."""
    if not daftar_catatan:
        print("Tidak ada hasil yang bisa diekspor.")
        return

    kolom = list(daftar_catatan[0].keys())
    with open(nama_file, "w", newline="", encoding="utf-8") as berkas:
        penulis = csv.DictWriter(berkas, fieldnames=kolom)
        penulis.writeheader()
        penulis.writerows(daftar_catatan)
    print(f"Hasil diekspor ke {nama_file}")


def proses_satu_alamat(teks):
    """Memproses satu alamat IP dan mengembalikan catatannya.

    Mengembalikan None kalau alamat yang dimasukkan tidak valid.
    Setiap pencarian yang valid otomatis masuk ke riwayat.
    """
    pemeriksaan = periksa_alamat(teks)
    if pemeriksaan is None:
        print(f"\n'{teks.strip()}' bukan alamat IPv4 atau IPv6 yang valid.")
        print("Contoh yang benar: 8.8.8.8 atau 2001:4860:4860::8888")
        return None

    # Hanya alamat publik yang ditanyakan ke API.
    info = ambil_info_dari_api(pemeriksaan["ip"]) if pemeriksaan["global"] else None
    catatan = buat_catatan(pemeriksaan, info)
    tampilkan_catatan(catatan)
    simpan_ke_riwayat(catatan)
    return catatan


def proses_batch(nama_file):
    """Memproses banyak alamat IP dari file, satu alamat per baris."""
    try:
        with open(nama_file, encoding="utf-8") as berkas:
            baris = [b.strip() for b in berkas if b.strip()]
    except OSError as err:
        print(f"File batch tidak bisa dibaca: {err}")
        return []

    print(f"Memproses {len(baris)} alamat dari {nama_file}...")
    hasil = []
    for teks in baris:
        catatan = proses_satu_alamat(teks)
        if catatan is not None:
            hasil.append(catatan)
    return hasil


def main():
    parser = argparse.ArgumentParser(
        description="Aplikasi Info Alamat IPv4/IPv6 - Kelompok 9")
    parser.add_argument("ip", nargs="?", help="alamat IPv4 atau IPv6 yang dicari")
    parser.add_argument("--batch", metavar="FILE",
                        help="file berisi daftar alamat IP, satu per baris")
    parser.add_argument("--json", metavar="FILE", help="ekspor hasil ke file JSON")
    parser.add_argument("--csv", metavar="FILE", help="ekspor hasil ke file CSV")
    parser.add_argument("--riwayat", action="store_true",
                        help="tampilkan riwayat pencarian")
    argumen = parser.parse_args()

    print("=" * 56)
    print("Aplikasi Info Alamat IPv4/IPv6 - Kelompok 9")
    print("=" * 56)

    if argumen.riwayat:
        tampilkan_riwayat()
        return

    hasil = []
    if argumen.batch:
        hasil = proses_batch(argumen.batch)
    elif argumen.ip:
        catatan = proses_satu_alamat(argumen.ip)
        if catatan is not None:
            hasil = [catatan]
    else:
        # Mode interaktif: pengguna bisa memeriksa berkali-kali.
        print("Masukkan alamat IPv4 atau IPv6, ketik 'keluar' untuk berhenti.")
        while True:
            try:
                masukan = input("\nAlamat IP: ")
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if masukan.strip().lower() in ("keluar", "exit", "quit"):
                break
            if masukan.strip():
                catatan = proses_satu_alamat(masukan)
                if catatan is not None:
                    hasil.append(catatan)
        print("Terima kasih sudah menggunakan aplikasi Kelompok 9.")

    if hasil and argumen.json:
        ekspor_json(hasil, argumen.json)
    if hasil and argumen.csv:
        ekspor_csv(hasil, argumen.csv)


if __name__ == "__main__":
    main()
