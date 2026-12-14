# Activity 5: Otomasi Konfigurasi Router dengan NETCONF

Kelompok 9, Workshop Jaringan Komputer 4 (DEVASC), Politeknik Caltex Riau.

Anggota kelompok:

- Raihan Pratama (2456301047), Facilitator dan Scrum Leader
- M. Ilham Kamal (2456301029), Recorder
- Iqbal Maulana Putra (2456301025), Team Member

## Tentang program

Program `netconf_automation.py` mengatur router Cisco CSR1000v
lewat NETCONF. NETCONF adalah cara mengatur perangkat jaringan
dengan program, jadi konfigurasi tidak perlu diketik satu per satu
di terminal. Program terhubung ke router lewat SSH port 830 dan
mengirim pesan XML berdasarkan model data Cisco-IOS-XE-native,
yaitu model bawaan Cisco yang mengikuti struktur konfigurasi router.

Tiga perubahan yang dilakukan ke running-config:

1. Mengubah nama router (hostname) menjadi NEWHOSTNAME.
2. Membuat interface Loopback1 dengan alamat 10.1.1.1/24.
3. Membuat interface Loopback2 dengan alamat 10.2.1.1/24.

Program menampilkan konfigurasi sebelum dan sesudah perubahan,
lalu mengirim pesan pemberitahuan ke Webex Teams.

## Cara menjalankan

Kebutuhan: Python 3, pustaka `ncclient`, dan `requests`.
Router CSR1000v harus menyala dan bisa dihubungi, alamat bawaan
program adalah 192.168.56.102.

```bash
pip install ncclient requests
export ROUTER_USER=cisco
export ROUTER_PASS=isi_kata_sandi_router
export WEBEX_TOKEN=isi_token_webex
export WEBEX_ROOM_ID=isi_id_ruang_webex
python3 netconf_automation.py
```

Kata sandi dan token sengaja dibaca dari variabel lingkungan,
tidak ditulis di kode, supaya tidak ikut tersebar saat kode
dibagikan. Kalau token Webex belum diisi, program tetap berjalan
dan hanya menampilkan isi pesan yang akan dikirim.

## Pengujian

Pesan XML yang dikirim ke router diuji lebih dulu tanpa
menghubungi router:

```bash
python3 -m unittest test_netconf_automation -v
```

Seluruh 6 pengujian lulus.

## Catatan hasil lab

Perubahan yang sama sudah terbukti di praktikum kami pada router
CSR1000v yang sama. Nama router berubah dari CSR1kv menjadi
NEWHOSTNAME, Loopback1 10.1.1.1/24 dan Loopback2 10.2.1.1/24
terbentuk dan berstatus up/up bersama GigabitEthernet1
192.168.56.102. Kami juga pernah mencoba membuat Loopback2 dengan
alamat yang sama persis dengan Loopback1 dan router menolaknya,
jadi konfigurasi yang bentrok tidak akan diterapkan setengah jalan.
