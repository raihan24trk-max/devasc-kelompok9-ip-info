"""
Pengujian payload otomasi NETCONF Kelompok 9.

Pengujian ini tidak menghubungi router. Yang diperiksa adalah
pesan XML yang akan dikirim program, supaya kesalahan isi pesan
ketahuan sebelum program dijalankan ke router sungguhan.

Cara menjalankan:
    python3 -m unittest test_netconf_automation -v
"""

import unittest
import xml.etree.ElementTree as ET

import netconf_automation as otomasi


class TestPayload(unittest.TestCase):
    """Pengujian isi pesan XML untuk tiga perubahan."""

    def test_payload_hostname(self):
        payload = otomasi.payload_hostname()
        akar = ET.fromstring(payload)
        self.assertIn("NEWHOSTNAME", payload)
        self.assertEqual(akar.tag, "config")

    def test_payload_loopback1(self):
        payload = otomasi.payload_loopback(1, "10.1.1.1", "Loopback pertama")
        ET.fromstring(payload)
        self.assertIn("<name>1</name>", payload)
        self.assertIn("10.1.1.1", payload)
        self.assertIn("255.255.255.0", payload)

    def test_payload_loopback2(self):
        payload = otomasi.payload_loopback(2, "10.2.1.1", "Loopback kedua")
        ET.fromstring(payload)
        self.assertIn("<name>2</name>", payload)
        self.assertIn("10.2.1.1", payload)

    def test_alamat_loopback_tidak_bentrok(self):
        alamat = [ip for _, ip, _ in otomasi.LOOPBACK]
        self.assertEqual(len(alamat), len(set(alamat)))

    def test_filter_konfigurasi(self):
        saringan = otomasi.filter_konfigurasi()
        ET.fromstring(saringan)
        self.assertIn("hostname", saringan)
        self.assertIn("interface", saringan)

    def test_teks_pesan_webex(self):
        pesan = otomasi.teks_pesan_webex()
        self.assertIn("NEWHOSTNAME", pesan)
        self.assertIn("10.1.1.1", pesan)
        self.assertIn("10.2.1.1", pesan)


if __name__ == "__main__":
    unittest.main()
