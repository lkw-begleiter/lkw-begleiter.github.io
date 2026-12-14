#!/usr/bin/env python3
"""Build the standalone website (PWA) from the artifact files into /home/claude/site."""
import json, os, re, shutil, hashlib
SRC='/home/claude/trucker'; ME='/home/claude/site_src'; OUT='/home/claude/site'
cfg=json.load(open(f'{ME}/site.json'))
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
HEAD_ADD=('<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n'
          '<link rel="apple-touch-icon" href="icon-180.png">\n<script>window.LKW_SITE=1</script>\n')
ROBOTS='<meta name="robots" content="noindex, nofollow">\n' if cfg.get('noindex') else ''
SW_REG=("<script>if('serviceWorker' in navigator){const had=!!navigator.serviceWorker.controller;let done=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!done){done=true;location.reload()}});window.addEventListener('load',()=>{navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>r.update()).catch(()=>{})})}</script>\n")
for f in ['index.html','de.html','en.html']:
    s=open(f'{SRC}/{f}',encoding='utf-8').read()
    # no fonts from Google (privacy): use the phone's own fonts
    s=re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">\n?','',s)
    s=re.sub(r'<link href="https://fonts.googleapis.com/[^"]*" rel="stylesheet">\n?','',s)
    assert 'fonts.googleapis' not in s
    s=s.replace('<title>LKW Begleiter</title>','<title>LKW Begleiter</title>\n'+ROBOTS+HEAD_ADD,1)
    assert 'window.LKW_SITE=1' in s
    i=s.rindex('</body>'); s=s[:i]+SW_REG+s[i:]
    open(f'{OUT}/{f}','w',encoding='utf-8').write(s)
base=open(f'{ME}/legal_base.html',encoding='utf-8').read()
def fill(t):
    return (t.replace('__OWNER_NAME__',cfg['owner_name']).replace('__OWNER_ADDRESS__',cfg['owner_address'].replace('\n','<br>'))
             .replace('__OWNER_EMAIL__',cfg['owner_email']).replace('__HOSTING_TEXT__',cfg['hosting_text']).replace('__DATE__',cfg['date']))
for name,title in [('impressum','Impressum'),('datenschutz','Datenschutzerklärung')]:
    body=fill(open(f'{ME}/{name}_body.html',encoding='utf-8').read())
    page=base.replace('__TITLE__',title).replace('__BODY__',body)
    if ROBOTS: page=page.replace('<meta charset="utf-8">','<meta charset="utf-8">'+ROBOTS.strip(),1)
    open(f'{OUT}/{name}.html','w',encoding='utf-8').write(page)
for f in ['manifest.webmanifest','icon-192.png','icon-512.png','icon-180.png']:
    shutil.copy(f'{ME}/{f}',OUT)
h=hashlib.sha256()
for f in sorted(os.listdir(OUT)): h.update(open(f'{OUT}/{f}','rb').read())
sw=open(f'{ME}/sw.js').read().replace('__VERSION__',h.hexdigest()[:10])
open(f'{OUT}/sw.js','w').write(sw)
missing=[k for k in ('owner_name','owner_address') if 'FEHLT' in cfg[k]]+(['hosting'] if 'FEHLT' in cfg['hosting_text'] else [])
print('site built:',sorted(os.listdir(OUT)),'| still missing:',missing or 'nothing')
