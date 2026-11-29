"""Check the packaged source bytes and reader data against the original APK."""
import json, pathlib, sys, zipfile
root = pathlib.Path(__file__).resolve().parents[1] / 'app/src/main/assets'
entries = json.loads((root / 'data.js').read_text('utf-8')[15:].strip().rstrip(';'))
assert len(entries) == 39
assert sum(bool(e.get('source')) for e in entries) == 26
with zipfile.ZipFile(sys.argv[1]) as apk:
    assert (root / 'library/chapters.xml').read_bytes() == apk.read('assets/chapters.xml')
    for e in entries:
        if e.get('source'):
            original = apk.read('assets/' + e['source'])
            assert original == (root / 'library' / e['source']).read_bytes()
            assert original.decode('utf-8-sig') == e['text']
print('Verified all 26 text files and the chapter index.')
