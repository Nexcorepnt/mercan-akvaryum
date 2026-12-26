"""Sprite sayfalarını ekranda çizildikleri boyuta göre küçültür (iOS'un 10 MB HTML sınırı için).
Hedef: en keskin telefon ekranında (yaklaşık 2 cihaz pikseli / dünya pikseli) bile kayıp görünmesin.
Balıklar/misafirler: ppu = uzunluk x 2.1 ; süsler: 1 BU = 100 dünya px -> ppu 165 ; maskeler aynen kalır.
Orijinaller git geçmişinde (v9) duruyor. İkinci kez çalıştırılırsa zaten küçültülmüşleri atlar.
"""
import glob, json, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'assets', 'sprites')
src = open(os.path.join(ROOT, 'src', 'index.template.html'), encoding='utf-8').read()
LEN = {m.group(1): int(m.group(2)) for m in re.finditer(r"\{id:'([a-z]+)',name:'[^']*',lvl:\d+,cost:\d+,sell:\d+,bxp:\d+,sxp:\d+,grow:\d+,len:(\d+)", src)}
VLEN = {m.group(1): int(m.group(2)) for m in re.finditer(r"\{id:'([a-z]+)',emo:'[^']*',name:'[^']*',len:(\d+)", src)}
K = 2.1          # cihaz pikseli / dünya pikseli (iPhone 3x ekranda yatay oyun)
DECOR_PPU = 165
Q = 80

def target_ppu(name):
    if name.startswith('m_'): return None
    if name.startswith('d_'): return DECOR_PPU
    if name.startswith('v_'): return max(110, VLEN.get(name[2:], 100)*K)
    base = name[:-2] if name[-2:] in ('_r', '_l') else name
    return max(95, LEN.get(base, 80)*K)

before = after = 0
for mp in sorted(glob.glob(os.path.join(SPR, '*_meta.json'))):
    name = os.path.basename(mp)[:-10]; sp = mp.replace('_meta.json', '_sheet.webp')
    m = json.load(open(mp)); before += os.path.getsize(sp)
    tp = target_ppu(name)
    if tp is None or m.get('shrunk') or m['ppu'] <= tp*1.05:
        after += os.path.getsize(sp); continue
    s = tp/m['ppu']; fw, fh = max(8, round(m['fw']*s)), max(8, round(m['fh']*s))
    im = Image.open(sp).convert('RGBA')
    out = Image.new('RGBA', (fw*m['n'], fh))
    for i in range(m['n']):
        fr = im.crop((i*m['fw'], 0, (i+1)*m['fw'], m['fh'])).convert('RGBa').resize((fw, fh), Image.LANCZOS).convert('RGBA')
        out.paste(fr, (i*fw, 0))
    sx, sy = fw/m['fw'], fh/m['fh']
    m.update(fw=fw, fh=fh, ppu=m['ppu']*sx, ox=m['ox']*sx, oy=m['oy']*sy, shrunk=1)
    out.save(sp, 'WEBP', quality=Q, method=6, alpha_quality=90)
    json.dump(m, open(mp, 'w'))
    after += os.path.getsize(sp)
    print(f'{name:14} x{s:.2f}  {m["fw"]}x{m["fh"]}')
# kum şeridi
sp = os.path.join(ROOT, 'assets', 'ui', 'sand.webp')
if os.path.exists(sp):
    im = Image.open(sp)
    if im.width > 2048:
        b = os.path.getsize(sp); im = im.resize((2048, round(im.height*2048/im.width)), Image.LANCZOS).convert('RGB'); im.save(sp, 'WEBP', quality=78, method=6)
        print('sand', b//1024, '->', os.path.getsize(sp)//1024, 'KB')
print(f'sprites: {before/1e6:.2f} MB -> {after/1e6:.2f} MB')
