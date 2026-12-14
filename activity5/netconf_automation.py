"""
Otomasi Konfigurasi Router dengan NETCONF
Kelompok 9 - Project Activity 5, Workshop Jaringan Komputer 4
Anggota: Raihan Pratama, M. Ilham Kamal, Iqbal Maulana Putra

Program ini mengatur router Cisco CSR1000v lewat NETCONF, yaitu
cara mengatur perangkat jaringan dengan program, bukan mengetik
perintah satu per satu di terminal. Ada tiga perubahan yang
dilakukan ke konfigurasi berjalan (running-config) router:

1. Mengubah nama router (hostname) menjadi NEWHOSTNAME.
2. Membuat interface Loopback1 dengan alamat 10.1.1.1/24.
3. Membuat interface Loopback2 dengan alamat 10.2.1.1/24.

Model data yang dipakai adalah Cisco-IOS-XE-native, yaitu model
bawaan Cisco yang isinya mengikuti struktur konfigurasi router.
Program menampilkan konfigurasi sebelum dan sesudah perubahan,
lalu mengirim pesan pemberitahuan ke Webex Teams.

Kata sandi router dan token Webex tidak ditulis di kode. Keduanya
dibaca dari variabel lingkungan supaya tidak ikut tersebar:

    export ROUTER_USER=cisco
    export ROUTER_PASS=isi_kata_sandi_router
    export WEBEX_TOKEN=isi_token_webex
    export WEBEX_ROOM_ID=isi_id_ruang_webex
    python3 netconf_automation.py

Alamat router bisa diganti lewat ROUTER_HOST. Kalau tidak diisi,
program memakai 192.168.56.102, alamat CSR1000v di lab kami.
"""

import os
import sys

import requests

# Alamat router dan port NETCONF. NETCONF berjalan di atas SSH
# pada port 830.
ROUTER_HOST = os.environ.get("ROUTER_HOST", "192.168.56.102")
ROUTER_PORT = 830

# Tiga perubahan yang dilakukan program ini.
HOSTNAME_BARU = "NEWHOSTNAME"
LOOPBACK = [
    (1, "10.1.1.1", "Loopback pertama Kelompok 9"),
    (2, "10.2.1.1", "Loopback kedua Kelompok 9"),
]
MASK = "255.255.255.0"


def payload_hostname(nama=HOSTNAME_BARU):
    """Menyusun pesan XML untuk mengubah nama router."""
    return f"""
<config>
  <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
    <hostname>{nama}</hostname>
  </native>
</config>
"""


def payload_loopback(nomor, alamat_ip, deskripsi):
    """Menyusun pesan XML untuk membuat satu interface Loopback."""
    return f"""
<config>
  <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
    <interface>
      <Loopback>
        <name>{nomor}</name>
        <description>{deskripsi}</description>
        <ip>
          <address>
            <primary>
              <address>{alamat_ip}</address>
              <mask>{MASK}</mask>
            </primary>
          </address>
        </ip>
      </Loopback>
    </interface>
  </native>
</config>
"""


def filter_konfigurasi():
    """Filter untuk mengambil bagian penting konfigurasi router.

    Yang diambil hanya nama router dan daftar interface, supaya
    hasil sebelum dan sesudah perubahan mudah dibandingkan.
    """
    return """
<native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
  <hostname/>
  <interface/>
</native>
"""


def teks_pesan_webex():
    """Menyusun isi pesan pemberitahuan untuk Webex Teams."""
    baris = [
        "Otomasi NETCONF Kelompok 9 selesai.",
        f"Nama router diubah menjadi {HOSTNAME_BARU}.",
    ]
    for nomor, alamat_ip, _ in LOOPBACK:
        baris.append(f"Loopback{nomor} dibuat dengan alamat {alamat_ip}/24.")
    baris.append(f"Router: {ROUTER_HOST}")
    return "\n".join(baris)


def kirim_pesan_webex():
    """Mengirim pesan pemberitahuan ke ruang Webex Teams.

    Token dan ID ruang dibaca dari variabel lingkungan. Kalau
    keduanya belum diisi, program cukup menampilkan isi pesannya
    supaya tetap bisa diperiksa tanpa mengirim apa pun.
    """
    token = os.environ.get("WEBEX_TOKEN")
    room_id = os.environ.get("WEBEX_ROOM_ID")
    pesan = teks_pesan_webex()

    if not token or not room_id:
        print("\nWEBEX_TOKEN atau WEBEX_ROOM_ID belum diisi, "
              "pesan tidak dikirim. Isi pesannya:")
        print(pesan)
        return False

    respons = requests.post(
        "https://webexapis.com/v1/messages",
        headers={"Authorization": f"Bearer {token}"},
        json={"roomId": room_id, "text": pesan},
        timeout=15,
    )
    if respons.status_code in (200, 201):
        print("\nPesan pemberitahuan terkirim ke Webex Teams.")
        return True

    print(f"\nPesan Webex gagal terkirim, kode status {respons.status_code}.")
    print("Periksa lagi token dan ID ruangnya, keduanya harus dari "
          "akun Webex yang sama.")
    return False


def main():
    try:
        from ncclient import manager
    except ImportError:
        print("Pustaka ncclient belum terpasang. Pasang dulu dengan:")
        print("pip install ncclient")
        return 1

    pengguna = os.environ.get("ROUTER_USER")
    kata_sandi = os.environ.get("ROUTER_PASS")
    if not pengguna or not kata_sandi:
        print("ROUTER_USER dan ROUTER_PASS belum diisi.")
        print("Isi dulu lewat variabel lingkungan, contohnya:")
        print("export ROUTER_USER=cisco")
        print("export ROUTER_PASS=isi_kata_sandi_router")
        return 1

    print(f"Menghubungkan ke router {ROUTER_HOST} port {ROUTER_PORT}...")
    with manager.connect(
        host=ROUTER_HOST,
        port=ROUTER_PORT,
        username=pengguna,
        password=kata_sandi,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
    ) as koneksi:
        print("\n=== Running-config sebelum perubahan ===")
        sebelum = koneksi.get_config(
            source="running", filter=("subtree", filter_konfigurasi()))
        print(sebelum.xml)

        print("Mengubah nama router...")
        koneksi.edit_config(target="running", config=payload_hostname())

        for nomor, alamat_ip, deskripsi in LOOPBACK:
            print(f"Membuat Loopback{nomor} {alamat_ip}/24...")
            koneksi.edit_config(
                target="running",
                config=payload_loopback(nomor, alamat_ip, deskripsi))

        print("\n=== Running-config sesudah perubahan ===")
        sesudah = koneksi.get_config(
            source="running", filter=("subtree", filter_konfigurasi()))
        print(sesudah.xml)

    print("\nTiga perubahan selesai diterapkan.")
    kirim_pesan_webex()
    return 0


if __name__ == "__main__":
    sys.exit(main())
