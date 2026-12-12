# Aplikasi Info Alamat IPv4/IPv6

Kelompok 9, Workshop Jaringan Komputer 4 (DEVASC), Politeknik Caltex Riau.

Anggota kelompok:

- Raihan Pratama (2456301047), Facilitator dan Scrum Leader
- M. Ilham Kamal (2456301029), Recorder
- Iqbal Maulana Putra (2456301025), Team Member

## Tentang aplikasi

Aplikasi ini dibuat untuk Project Activity 3 (Social Coding) dengan
memilih Opsi 2, yaitu aplikasi baru untuk informasi alamat IPv4/IPv6.
Pengguna memasukkan alamat IP, aplikasi memeriksa apakah alamat
tersebut valid dan termasuk jenis apa, lalu untuk alamat publik
aplikasi mengambil informasi lokasinya dari REST API ip-api.com.

Informasi yang ditampilkan meliputi negara, wilayah, kota, kode pos,
koordinat, zona waktu, ISP, organisasi, dan nomor AS.

## Fitur

- Menerima alamat IPv4 dan IPv6.
- Memeriksa validitas alamat dengan modul `ipaddress` bawaan Python.
- Mengenali alamat privat, loopback, multicast, dan reserved, lalu
  menjelaskan jenisnya tanpa memanggil API.
- Mengambil informasi lokasi alamat publik dari REST API.
- Menangani kesalahan input dan kegagalan koneksi dengan pesan yang
  mudah dipahami.
- Bisa dijalankan dengan argumen langsung atau mode interaktif.

## Cara menjalankan

Kebutuhan: Python 3 dan pustaka `requests`.

```bash
pip install requests
python3 ip_info.py 8.8.8.8
python3 ip_info.py 2001:4860:4860::8888
python3 ip_info.py
```

Contoh hasil untuk alamat 8.8.8.8:

```text
Alamat IP   : 8.8.8.8
Versi       : IPv4
Jenis       : publik (global)
Negara      : United States (US)
Wilayah     : Virginia
Kota        : Ashburn
Kode pos    : 20149
Koordinat   : 39.03, -77.5
Zona waktu  : America/New_York
ISP         : Google LLC
Organisasi  : Google Public DNS
AS          : AS15169 Google LLC
```

## Pengembangan Activity 4

Dari backlog yang disusun pada Activity 3, tiga fitur pertama sudah
diimplementasikan pada Activity 4:

1. Riwayat pencarian tersimpan otomatis di `riwayat.json` dan bisa
   ditampilkan dengan `python3 ip_info.py --riwayat`.
2. Ekspor hasil ke JSON dan CSV dengan pilihan `--json` dan `--csv`.
3. Pencarian banyak alamat sekaligus dari file dengan
   `--batch contoh_daftar_ip.txt`.

Pengujian otomatis ada di `test_ip_info.py` dan dijalankan dengan
`python3 -m unittest test_ip_info -v`. Seluruh 13 pengujian lulus.
Pipeline CI/CD untuk Jenkins ada di `Jenkinsfile`, tahapannya
checkout dari GitHub, pasang dependensi, jalankan pengujian, lalu
periksa aplikasi siap dijalankan.

Backlog yang masih tersisa:

4. Deteksi alamat IP publik perangkat sendiri.
5. Tautan peta dari koordinat hasil pencarian.
