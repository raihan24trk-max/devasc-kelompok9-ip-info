"""
Pengujian otomatis aplikasi Info Alamat IPv4/IPv6 Kelompok 9.

Pengujian ini tidak memanggil API sungguhan. Respons API diganti
dengan data contoh (mock) supaya hasil pengujian selalu sama dan
bisa dijalankan kapan saja, termasuk di pipeline Jenkins.

Cara menjalankan:
    python3 -m unittest test_ip_info -v
"""

import csv
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests

import ip_info

# Contoh respons sukses dari API untuk alamat 8.8.8.8.
RESPONS_SUKSES = {
    "status": "success",
    "country": "United States",
    "countryCode": "US",
    "regionName": "Virginia",
    "city": "Ashburn",
    "zip": "20149",
    "lat": 39.03,
    "lon": -77.5,
    "timezone": "America/New_York",
    "isp": "Google LLC",
    "org": "Google Public DNS",
    "as": "AS15169 Google LLC",
    "query": "8.8.8.8",
}


class TestPeriksaAlamat(unittest.TestCase):
    """Pengujian validasi alamat IP."""

    def test_ipv4_publik_valid(self):
        hasil = ip_info.periksa_alamat("8.8.8.8")
        self.assertIsNotNone(hasil)
        self.assertEqual(hasil["versi"], 4)
        self.assertTrue(hasil["global"])

    def test_ipv6_publik_valid(self):
        hasil = ip_info.periksa_alamat("2001:4860:4860::8888")
        self.assertIsNotNone(hasil)
        self.assertEqual(hasil["versi"], 6)
        self.assertTrue(hasil["global"])

    def test_ipv4_privat_terdeteksi(self):
        hasil = ip_info.periksa_alamat("192.168.56.102")
        self.assertTrue(hasil["privat"])
        self.assertFalse(hasil["global"])
        self.assertEqual(ip_info.jenis_alamat(hasil), "privat")

    def test_loopback_terdeteksi(self):
        hasil = ip_info.periksa_alamat("127.0.0.1")
        self.assertTrue(hasil["loopback"])
        self.assertEqual(ip_info.jenis_alamat(hasil), "loopback")

    def test_alamat_tidak_valid_ditolak(self):
        self.assertIsNone(ip_info.periksa_alamat("999.1.1.1"))
        self.assertIsNone(ip_info.periksa_alamat("bukan alamat ip"))
        self.assertIsNone(ip_info.periksa_alamat(""))


class TestAmbilInfoDariApi(unittest.TestCase):
    """Pengujian pengambilan informasi dari REST API."""

    @patch("ip_info.requests.get")
    def test_api_sukses(self, mock_get):
        mock_get.return_value = Mock(
            json=lambda: RESPONS_SUKSES, raise_for_status=lambda: None)
        hasil = ip_info.ambil_info_dari_api("8.8.8.8")
        self.assertEqual(hasil["city"], "Ashburn")
        self.assertEqual(hasil["isp"], "Google LLC")

    @patch("ip_info.requests.get")
    def test_api_menolak_alamat(self, mock_get):
        mock_get.return_value = Mock(
            json=lambda: {"status": "fail", "message": "invalid query"},
            raise_for_status=lambda: None)
        hasil = ip_info.ambil_info_dari_api("0.0.0.0")
        self.assertIn("error", hasil)

    @patch("ip_info.requests.get")
    def test_koneksi_gagal_ditangani(self, mock_get):
        mock_get.side_effect = requests.exceptions.ConnectionError("offline")
        hasil = ip_info.ambil_info_dari_api("8.8.8.8")
        self.assertIn("error", hasil)


class TestCatatanDanEkspor(unittest.TestCase):
    """Pengujian penyusunan catatan, riwayat, dan ekspor."""

    def setUp(self):
        pemeriksaan = ip_info.periksa_alamat("8.8.8.8")
        self.catatan = ip_info.buat_catatan(pemeriksaan, RESPONS_SUKSES)

    def test_catatan_terisi_lengkap(self):
        self.assertEqual(self.catatan["ip"], "8.8.8.8")
        self.assertEqual(self.catatan["versi"], "IPv4")
        self.assertEqual(self.catatan["jenis"], "publik")
        self.assertEqual(self.catatan["kota"], "Ashburn")
        self.assertEqual(self.catatan["keterangan"], "")

    def test_catatan_privat_tanpa_lokasi(self):
        pemeriksaan = ip_info.periksa_alamat("10.0.0.5")
        catatan = ip_info.buat_catatan(pemeriksaan, None)
        self.assertEqual(catatan["jenis"], "privat")
        self.assertNotEqual(catatan["keterangan"], "")

    def test_ekspor_json_dan_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            file_json = os.path.join(folder, "hasil.json")
            file_csv = os.path.join(folder, "hasil.csv")

            ip_info.ekspor_json([self.catatan], file_json)
            with open(file_json, encoding="utf-8") as berkas:
                data = json.load(berkas)
            self.assertEqual(data[0]["ip"], "8.8.8.8")

            ip_info.ekspor_csv([self.catatan], file_csv)
            with open(file_csv, newline="", encoding="utf-8") as berkas:
                baris = list(csv.DictReader(berkas))
            self.assertEqual(len(baris), 1)
            self.assertEqual(baris[0]["kota"], "Ashburn")

    def test_riwayat_tersimpan(self):
        with tempfile.TemporaryDirectory() as folder:
            file_riwayat = os.path.join(folder, "riwayat.json")
            with patch.object(ip_info, "FILE_RIWAYAT", file_riwayat):
                ip_info.simpan_ke_riwayat(self.catatan)
                ip_info.simpan_ke_riwayat(self.catatan)
            with open(file_riwayat, encoding="utf-8") as berkas:
                riwayat = json.load(berkas)
            self.assertEqual(len(riwayat), 2)


class TestBatch(unittest.TestCase):
    """Pengujian pencarian banyak alamat sekaligus."""

    @patch("ip_info.requests.get")
    def test_batch_memproses_semua_baris(self, mock_get):
        mock_get.return_value = Mock(
            json=lambda: RESPONS_SUKSES, raise_for_status=lambda: None)
        with tempfile.TemporaryDirectory() as folder:
            file_batch = os.path.join(folder, "daftar.txt")
            file_riwayat = os.path.join(folder, "riwayat.json")
            with open(file_batch, "w", encoding="utf-8") as berkas:
                berkas.write("8.8.8.8\n192.168.1.1\n999.1.1.1\n")
            with patch.object(ip_info, "FILE_RIWAYAT", file_riwayat):
                hasil = ip_info.proses_batch(file_batch)
        # Baris yang tidak valid dilewati, dua alamat valid diproses.
        self.assertEqual(len(hasil), 2)


if __name__ == "__main__":
    unittest.main()
