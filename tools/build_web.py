#!/usr/bin/env python3
"""Build the website from the Android reader; never modify Android assets."""
import hashlib,json,os,shutil,sys,zipfile,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
apk=Path(sys.argv[1])
expected=sys.argv[2]
assert re.fullmatch(r'[0-9a-f]{64}',expected) and hashlib.sha256(apk.read_bytes()).hexdigest()==expected, 'Unexpected APK digest'
out=root/'web-dist'
if out.exists(): shutil.rmtree(out)
out.mkdir()
names=['index.html','style.css','app.js','data.js','data-en.js','ichthys.svg']
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    for name in names:
        (out/name).write_bytes(z.read('assets/'+name))
    uk=json.loads(re.sub(r'^window\.BOOKS\s*=\s*','',(out/'data.js').read_text(encoding='utf-8').strip()).rstrip(';'))
    en=json.loads(re.sub(r'^window\.BOOKS_EN\s*=\s*','',(out/'data-en.js').read_text(encoding='utf-8').strip()).rstrip(';'))
    assert len(uk)==39 and sum(bool(e.get('source')) for e in uk)==26
    assert sum(bool(e.get('text')) for e in en)==14
    for e in uk:
        if e.get('source'):
            assert z.read('assets/library/'+e['source']).decode('utf-8-sig')==e['text']
    assert len({e['id'] for e in uk})==len(uk) and len({e['id'] for e in en})==len(en)
    print('Verified published APK: 26 Ukrainian texts, 14 English works')
html=(out/'index.html').read_text(encoding='utf-8')
html=html.replace('</head>','<meta name="theme-color" content="#493223"><meta name="description" content="Апостольські мужі — ранньохристиянські писання українською та англійською. Apostolic Fathers in Ukrainian and English."><link rel="icon" href="ichthys.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon-192.png"><link rel="manifest" href="site.webmanifest"><link rel="stylesheet" href="web.css"></head>')
html=html.replace('</body>','<script src="web.js"></script></body>')
(out/'index.html').write_text(html,encoding='utf-8')
app=(out/'app.js').read_text(encoding='utf-8')
old="toast(t('Поширення доступне в Android-застосунку'))"
assert old in app
app=app.replace(old,'await copyParagraph(text)')
# Browser privacy differs from Android: retain the real policy link and use web-specific disclosure.
start=app.index('function privacyPanel(){')
end=app.index('\nfunction ',start+1)
privacy="""function privacyPanel(){const panel=el('section','panel privacy-panel');append(panel,el('h2','',english?'Privacy policy':'Політика конфіденційності'),el('p','',english?'No accounts, advertising, analytics or tracking by the developer. Bookmarks, reading position and preferences are stored in this browser on your device. Offline files are cached locally. GitHub Pages hosts the site and may process technical request data. Sharing uses your browser or chosen app. Clear site data in your browser to delete local data. The developer maintains no reader database.':'Без облікових записів, реклами, аналітики та відстеження з боку розробника. Закладки, місце читання та налаштування зберігаються локально в браузері. Файли для читання офлайн кешуються на пристрої. GitHub Pages розміщує сайт і може обробляти технічні дані запитів. Поширення використовує браузер або обраний застосунок. Для видалення локальних даних очистьте дані сайту в браузері. Розробник не має бази даних читачів.'),button(english?'Full privacy policy and contact':'Повна політика та контакти','chip',()=>window.open('privacy.html','_blank','noopener,noreferrer')));return panel}"""
app=app[:start]+privacy+app[end:]
(out/'app.js').write_text(app,encoding='utf-8')
for name in ['web.css','web.js','privacy.html','site.webmanifest']: shutil.copy2(root/'web'/name,out/name)
import cairosvg
for size in (192,512): cairosvg.svg2png(url=str(out/'ichthys.svg'),write_to=str(out/f'icon-{size}.png'),output_width=size,output_height=size)
files=sorted(p.name for p in out.iterdir() if p.is_file())
h=hashlib.sha256()
for name in files:
    h.update(name.encode()); h.update((out/name).read_bytes())
h.update((root/'web/sw.js').read_bytes())
checksums={'./'+name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in files}
sw=(root/'web/sw.js').read_text(encoding='utf-8').replace('__CACHE_REVISION__',h.hexdigest()[:16]).replace('__PRECACHE__',json.dumps(['./'+x for x in files])).replace('__CHECKSUMS__',json.dumps(checksums))
(out/'sw.js').write_text(sw,encoding='utf-8')
(out/'.nojekyll').touch()
assert len(files)>=12
print('Built web reader from Android assets:',len(files),'files, revision',h.hexdigest()[:16])
