"""Samarkan nomor HP, ID grup/lid, dan email di berkas teks memori Budi.
Pakai: samarkan.py AKAR [--tulis]   (tanpa --tulis hanya menghitung)
Nomor pada channels.whatsapp.allowFrom (pemilik) dipertahankan.
Berkas asli tidak dicadangkan di sini: cadangan berisi data yang sama."""
import json, os, re, sys
CONFIG = os.environ.get('BUDI_CONFIG', 'D:/budi/.openclaw/openclaw.json')
HP = re.compile(r'(?<![\w.])(?:\+?62|0)[ -]?8\d{1,2}[ -]?\d{3,4}[ -]?\d{3,5}(?![\w])')
ID = re.compile(r'\d{10,20}(?:-\d+)?@(?:g\.us|lid|s\.whatsapp\.net)')
EM = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}')
def norm(x):
    x = re.sub(r'\D', '', x); return '62' + x[1:] if x.startswith('0') else x
def samar(t, pemilik):
    n = {'hp': 0, 'id': 0, 'email': 0}
    def fi(m):
        if norm(m[0].split('@')[0]) in pemilik: return m[0]
        n['id'] += 1; a, b = m[0].split('@'); return a[:2] + '*' * 8 + '@' + b
    def fe(m):
        if m[0].endswith(('@g.us', '@lid', '@s.whatsapp.net')) or '*' in m[0]: return m[0]
        n['email'] += 1; a, b = m[0].split('@'); return a[0] + '***@' + b
    def fh(m):
        if norm(m[0]) in pemilik: return m[0]
        n['hp'] += 1; return m[0][:4] + '*' * 6
    t = ID.sub(fi, t); t = EM.sub(fe, t); t = HP.sub(fh, t)
    return t, n
def main():
    cfg = json.load(open(CONFIG, encoding='utf-8-sig'))['channels']['whatsapp']
    pemilik = {norm(x) for x in cfg['allowFrom']}
    akar, tulis = sys.argv[1], '--tulis' in sys.argv
    fs = [akar] if os.path.isfile(akar) else [os.path.join(d, f) for d, _, x in os.walk(akar) for f in x if f.endswith(('.md', '.json', '.txt'))]
    for p in sorted(fs):
        s = open(p, encoding='utf-8', newline='').read(); t, n = samar(s, pemilik)
        if t == s: continue
        if p.endswith('.json'): json.loads(t.lstrip('\ufeff'))
        print(os.path.basename(p), n)
        if tulis:
            with open(p + '.baru', 'w', encoding='utf-8', newline='') as f: f.write(t)
            os.replace(p + '.baru', p)
if __name__ == '__main__': main()
