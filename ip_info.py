"""
Aplikasi Info Alamat IPv4/IPv6
Kelompok 9 - Workshop Jaringan Komputer 4 (DEVASC)
Anggota: Raihan Pratama, M. Ilham Kamal, Iqbal Maulana Putra

Aplikasi ini menerima alamat IPv4 atau IPv6, memeriksa apakah alamat
tersebut valid, lalu mengambil informasi lokasinya dari REST API
ip-api.com. Informasi yang ditampilkan antara lain negara, kota,
penyedia layanan internet (ISP), koordinat, dan zona waktu.

Cara menjalankan:
    python3 ip_info.py 8.8.8.8
    python3 ip_info.py 2001:4860:4860::8888
    python3 ip_info.py            (mode interaktif)
"""

import ipaddress
import sys

import requests

# Endpoint REST API yang dipakai. Layanan ini gratis dan tidak
# membutuhkan API key, jadi aplikasi bisa langsung dijalankan.
API_URL = "http://ip-api.com/json/{ip}"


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


def tampilkan_hasil(pemeriksaan, info):
    """Menampilkan hasil pemeriksaan dan info lokasi ke layar."""
    print()
    print(f"Alamat IP   : {pemeriksaan['ip']}")
    print(f"Versi       : IPv{pemeriksaan['versi']}")

    if info is None:
        # Alamat privat, loopback, dan sejenisnya tidak punya
        # informasi lokasi publik, jadi tidak perlu ditanyakan ke API.
        if pemeriksaan["loopback"]:
            jenis = "loopback, alamat ini menunjuk ke perangkat sendiri"
        elif pemeriksaan["multicast"]:
            jenis = "multicast, dipakai untuk mengirim data ke banyak perangkat"
        elif pemeriksaan["privat"]:
            jenis = "privat, hanya dipakai di jaringan lokal"
        else:
            jenis = "reserved, dicadangkan untuk keperluan khusus"
        print(f"Jenis       : {jenis}")
        print("Keterangan  : alamat ini tidak memiliki informasi lokasi publik.")
        return

    if "error" in info:
        print(f"Keterangan  : {info['error']}")
        return

    print("Jenis       : publik (global)")
    print(f"Negara      : {info.get('country', '-')} ({info.get('countryCode', '-')})")
    print(f"Wilayah     : {info.get('regionName', '-')}")
    print(f"Kota        : {info.get('city', '-')}")
    print(f"Kode pos    : {info.get('zip') or '-'}")
    print(f"Koordinat   : {info.get('lat', '-')}, {info.get('lon', '-')}")
    print(f"Zona waktu  : {info.get('timezone', '-')}")
    print(f"ISP         : {info.get('isp', '-')}")
    print(f"Organisasi  : {info.get('org') or '-'}")
    print(f"AS          : {info.get('as', '-')}")


def proses_satu_alamat(teks):
    """Memproses satu alamat IP dari awal sampai ditampilkan."""
    pemeriksaan = periksa_alamat(teks)
    if pemeriksaan is None:
        print(f"\n'{teks.strip()}' bukan alamat IPv4 atau IPv6 yang valid.")
        print("Contoh yang benar: 8.8.8.8 atau 2001:4860:4860::8888")
        return False

    # Hanya alamat publik yang ditanyakan ke API.
    info = ambil_info_dari_api(pemeriksaan["ip"]) if pemeriksaan["global"] else None
    tampilkan_hasil(pemeriksaan, info)
    return True


def main():
    print("=" * 56)
    print("Aplikasi Info Alamat IPv4/IPv6 - Kelompok 9")
    print("=" * 56)

    # Kalau alamat diberikan lewat argumen, langsung proses.
    if len(sys.argv) > 1:
        proses_satu_alamat(sys.argv[1])
        return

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
            proses_satu_alamat(masukan)

    print("Terima kasih sudah menggunakan aplikasi Kelompok 9.")


if __name__ == "__main__":
    main()
