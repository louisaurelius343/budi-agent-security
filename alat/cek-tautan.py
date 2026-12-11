"""Periksa apakah tautan benar-benar hidup sebelum dicantumkan sebagai sumber.

Pakai: python cek-tautan.py <url> [<url> ...]
HIDUP = boleh dicantumkan; MATI = jangan; TAK PASTI = situs menolak pemeriksa
otomatis atau gagal dihubungi, hanya boleh bila isinya sudah benar-benar terbaca.
"""
import html
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HILANG = re.compile(r"not found|\b404\b|tidak ditemukan|page (?:doesn.t|does not) exist", re.I)
TANTANGAN = re.compile(r"just a moment|attention required|access denied|are you a robot|not a bot", re.I)


def judul(isi):
    m = re.search(r"<title[^>]*>(.*?)</title>", isi, re.I | re.S)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", m[1])).split())[:80] if m else ""


def periksa(url):
    if not re.match(r"https?://", url, re.I):
        return "MATI", "bukan http(s)"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,*/*;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            j = judul(r.read(200_000).decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return ("MATI" if e.code in (404, 410) else "TAK PASTI"), f"HTTP {e.code}"
    except Exception as e:
        return "TAK PASTI", type(e).__name__
    if HILANG.search(j):
        return "MATI", f"judul: {j}"
    if TANTANGAN.search(j):
        return "TAK PASTI", f"judul: {j}"
    return "HIDUP", f"judul: {j}" if j else "tanpa judul"


def main():
    urls = sys.argv[1:]
    if not urls:
        print("Pakai: python cek-tautan.py <url> [<url> ...]")
        return 2
    with ThreadPoolExecutor(8) as ex:
        hasil = list(zip(urls, ex.map(periksa, urls)))
    for u, (status, ket) in hasil:
        print(f"{status} | {u} | {ket}")
    if any(status == "MATI" for _, (status, _) in hasil):
        print("PERINGATAN: URL bertanda MATI tidak boleh muncul di jawaban, juga tidak sebagai "
              "'sumber pengganti'. URL lain harus diperiksa dulu. Kalau tidak ada yang HIDUP, "
              "jawab tanpa tautan.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
