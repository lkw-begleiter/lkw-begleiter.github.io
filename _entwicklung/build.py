import re, json, sys
raw = open('index.html').read()
KEEP = []
def _keep(m):
    KEEP.append(m.group(0)); return f'@@KEEP{len(KEEP)-1}@@'
src = re.sub(r'/\*PH-START\*/.*?/\*PH-END\*/|/\*KEEP\*/.*?/\*/KEEP\*/', _keep, raw, flags=re.S)
src = src.replace('lang="ar">ع</button>', 'lang="ar">@@AR@@</button>')
AR = '؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿'
pat = re.compile('[' + AR + r'](?:[^<>`$\'"{}\[\]\n\\]*[' + AR + r'0-9\.\)؟?!…:%،])?')
T = json.load(open('tr.json'))
segs = []
for m in pat.finditer(src):
    if m.group(0) not in segs: segs.append(m.group(0))
missing = [s for s in segs if s not in T]
if missing:
    json.dump(missing, open('missing.json', 'w'), ensure_ascii=False, indent=0)
    print('MISSING', len(missing)); [print(' ', s) for s in missing]; sys.exit(1)
M = {'de': {s: T[s][0] for s in segs}, 'en': {s: T[s][1] for s in segs}}
esc_js = lambda s: s.replace('\\', '\\\\').replace("'", "\\'")
translate = lambda text, mp: pat.sub(lambda m: esc_js(mp[m.group(0)]), text)
for lang, fname in [('de', 'de.html'), ('en', 'en.html')]:
    h = src
    i = h.index('const GLOSS=['); j = h.index('\n', i)
    h = h[:i] + translate(h[i:j], M['en']) + h[j:]
    h = translate(h, M[lang])
    left = re.findall('[' + AR + ']+', re.sub(r'@@KEEP\d+@@', '', h))
    if left: print(lang, 'ARABIC LEFT:', left[:20]); sys.exit(1)
    h = h.replace('@@AR@@', 'ع')
    for i, k in enumerate(KEEP): h = h.replace(f'@@KEEP{i}@@', k)
    h = h.replace('<html lang="ar" dir="rtl">', f'<html lang="{lang}" dir="ltr">')
    h = h.replace("const LANG='ar'", f"const LANG='{lang}'")
    h = h.replace('>→</a><div class="sign">', '>←</a><div class="sign">')
    h = h.replace(' ←</a>', ' →</a>')
    h = h.replace('direction:ltr;text-align:right', 'direction:ltr;text-align:left')
    open(fname, 'w').write(h)
    open(f'/tmp/{lang}.js', 'w').write(re.findall(r'<script>(.*?)</script>', h, re.S)[-1])
print('ok', len(segs))
