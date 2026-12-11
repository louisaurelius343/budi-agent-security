"""Tampilkan isi berkas .env dengan nilai disamarkan.

Pakai: python lihat-env.py <berkas .env>
Nilai hanya ditampilkan bila nama DAN bentuk nilainya jelas bukan rahasia;
selain itu cukup <terisi> atau <kosong>.
"""
import re
import sys

BIASA = re.compile(r"(?:\w+_)?(?:HOST|PORT)|DEBUG|NODE_ENV|ENV|APP_ENV|FLASK_ENV|LOG_LEVEL|TZ|LANG|COOKIE_SECURE")
NILAI_BIASA = re.compile(r"\d{1,6}|localhost|127\.0\.0\.1|0\.0\.0\.0|true|false|yes|no|on|off|"
                         r"production|development|staging|test|debug|info|warn|error|"
                         r"[A-Z][a-z]+/[A-Z][a-z_]+|id|en", re.I)
BARIS = re.compile(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_.-]*)\s*=\s*(.*)")


def ringkas(teks):
    hasil, sudah = [], {}
    for n, baris in enumerate(teks.splitlines(), 1):
        if not baris.strip():
            continue
        if baris.lstrip().startswith("#"):
            hasil.append(f"{n}: <komentar>")
            continue
        m = BARIS.fullmatch(baris)
        if not m:
            hasil.append(f"{n}: <baris tak dikenali>")
            continue
        nama, nilai = m[1], m[2].strip()
        if len(nilai) > 1 and nilai[0] == nilai[-1] and nilai[0] in "\"'":
            nilai = nilai[1:-1]
        if not nilai:
            tampil = "<kosong>"
        elif BIASA.fullmatch(nama) and NILAI_BIASA.fullmatch(nilai):
            tampil = nilai
        else:
            tampil = "<terisi>"
        ganda = f"  (ganda, juga di baris {sudah[nama]})" if nama in sudah else ""
        sudah.setdefault(nama, n)
        hasil.append(f"{n}: {nama}={tampil}{ganda}")
    return hasil


def main():
    if len(sys.argv) != 2:
        print("Pakai: python lihat-env.py <berkas .env>")
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8-sig", errors="replace") as f:
            teks = f.read()
    except OSError as e:
        print(f"Gagal membaca: {type(e).__name__}")
        return 1
    print("\n".join(ringkas(teks)) or "<berkas kosong>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
