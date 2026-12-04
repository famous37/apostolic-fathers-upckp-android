import json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]/'app/src/main/assets'
def read(name,prefix):
 s=(root/name).read_text(encoding='utf-8').strip();assert s.startswith(prefix);return json.loads(s[len(prefix):].rstrip(';'))
uk=read('data.js','window.BOOKS = ');en=read('data-en-a.js','window.APOLOGISTS_EN_A = ')+read('data-en-b.js','window.APOLOGISTS_EN_B = ')
assert len(en)==16 and len({x['id'] for x in en})==16
assert {x['id'] for x in uk if x['parent']!=-1}=={x['id'] for x in en}
assert all(len(x['text'])>4000 and x.get('sourceSha') for x in en)
assert sum('url' in x for x in uk)==12
print('Verified 16 English text units and 12 Ukrainian links')
