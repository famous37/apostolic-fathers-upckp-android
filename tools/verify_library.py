import json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]/'app/src/main/assets'
def read(name,prefix):
 s=(root/name).read_text(encoding='utf-8').strip();assert s.startswith(prefix);return json.loads(s[len(prefix):].rstrip(';'))
uk=read('data.js','window.BOOKS = ');en=read('data-en-a.js','window.APOLOGISTS_EN_A = ')+read('data-en-b.js','window.APOLOGISTS_EN_B = ')
assert len(en)==16 and len({x['id'] for x in en})==16
assert all(len(x['text'])>4000 and x.get('sourceSha') for x in en)
works=[x for x in uk if x['parent']!=-1]
assert len(works)==15 and len({x['id'] for x in uk})==len(uk)
assert all(x['parent'] in {b['id'] for b in uk if b['parent']==-1} and x.get('translator') for x in works)
assert all((len(x['text'])>=500 and not x.get('url')) or (not x['text'] and x.get('url','').startswith('https://parafia.org.ua/')) for x in works)
print('Verified 16 English reading units, 15 Ukrainian works, offline Ukrainian:',sum(bool(x['text']) for x in works))
