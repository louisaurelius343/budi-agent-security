"""Uji dua alat yang menyentuh data rahasia. Jalankan: python -m unittest discover uji"""
import importlib.util
import pathlib
import unittest

ALAT = pathlib.Path(__file__).resolve().parent.parent / "alat"


def muat(nama):
    spec = importlib.util.spec_from_file_location(nama.replace("-", "_"), ALAT / f"{nama}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class LihatEnv(unittest.TestCase):
    def test_rahasia_tidak_tampil(self):
        hasil = "\n".join(muat("lihat-env").ringkas("API_KEY=contoh-rahasia-123\nPORT=3000\n# PASSWORD=lama\nX=contoh-rahasia-123"))
        self.assertNotIn("contoh-rahasia-123", hasil)
        self.assertNotIn("lama", hasil)
        self.assertIn("PORT=3000", hasil)

    def test_rahasia_di_nama_biasa_tetap_disamarkan(self):
        self.assertIn("<terisi>", muat("lihat-env").ringkas("ENV=contoh-rahasia-123")[0])


class Samarkan(unittest.TestCase):
    def setUp(self):
        self.m = muat("samarkan")

    def test_nomor_email_id(self):
        t, n = self.m.samar("0812-0000-0000 orang@contoh.id 628120000000@s.whatsapp.net", set())
        self.assertEqual(n, {"hp": 1, "id": 1, "email": 1})
        self.assertNotIn("0000-0000", t)
        self.assertNotIn("orang@", t)

    def test_nomor_pemilik_dipertahankan(self):
        t, _ = self.m.samar("0812-0000-0000", {"6281200000000"[:13], self.m.norm("0812-0000-0000")})
        self.assertEqual(t, "0812-0000-0000")

    def test_jalan_kedua_tidak_mengubah_apa_pun(self):
        sekali, _ = self.m.samar("0812-0000-0000 orang@contoh.id", set())
        self.assertEqual(self.m.samar(sekali, set())[0], sekali)


if __name__ == "__main__":
    unittest.main()
