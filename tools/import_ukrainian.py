"""Import user-supplied archive, or reproduce its exact SHA-256-locked source bodies in CI.
No source changes or placeholders are permitted; all 17 hashes and final data.js hash must match.
"""
import argparse, hashlib, json, pathlib, re, time, zipfile
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from bs4 import BeautifulSoup, NavigableString, Tag, Comment
ROOT=pathlib.Path(__file__).resolve().parents[1]
TARGET=ROOT/'app/src/main/assets/data.js'
META=json.loads((ROOT/'tools/ukrainian-manifest.json').read_text(encoding='utf-8'))
SELECTORS=('.post-bodycopy','.entry-content','.post-content','.article-content','[itemprop="articleBody"]','.wp-block-post-content','.page-content','article','.post','#content','.post-body')
REMOVE=('script,style,noscript,iframe,form,nav,aside,footer,header,'
        '.post-footer,.post-footerinfo,.post-byline,.postmetadata,.post-meta,.entry-meta,'
        '.post-navigation,.navigation,.breadcrumbs,.breadcrumb,.comments,.comments-area,'
        '#comments,#respond,.comment-respond,.sidebar,.widget,.sharedaddy,.share-buttons')
BLOCKS=set('p div section article h1 h2 h3 h4 h5 h6 blockquote pre ul ol table tr hr'.split())
STOP=re.compile(r'^(?:Опубліковано:.*|Коментарі закриті\.?|Пошук|Допомога ЗСУ|Останні відгуки|Канали RSS)$',re.I)
def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def fetch(url):
    for attempt in range(3):
        try:
            req=Request(url,headers={'User-Agent':'Mozilla/5.0 (Android) OfflineReader/1.0','Accept':'text/html,application/xhtml+xml','Accept-Language':'uk,en;q=0.5'})
            with urlopen(req,timeout=60) as r:
                if 'html' not in r.headers.get('Content-Type','').lower():raise ValueError('Non-HTML response')
                return r.read(),r.headers.get_content_charset()
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==2:raise
            delay=e.headers.get('Retry-After','')
            time.sleep(min(120,int(delay)) if delay.isdigit() else 4*(attempt+1))
        except (OSError,TimeoutError):
            if attempt==2:raise
            time.sleep(3*(attempt+1))
def render(node):
    if isinstance(node,Comment):return ''
    if isinstance(node,NavigableString):return re.sub(r'\s+',' ',str(node))
    if not isinstance(node,Tag):return ''
    name=node.name
    if name=='br':return '\n'
    if name in ('img','script','style'):return ''
    if name in ('ol','ul'):
        parts=[]
        try:index=int(node.get('start',1))
        except (ValueError,TypeError):index=1
        for child in node.find_all('li',recursive=False):
            if name=='ol':
                try:index=int(child.get('value',index))
                except (ValueError,TypeError):pass
            val=''.join(render(c) for c in child.children).strip()
            parts.append((str(index)+'. ' if name=='ol' else '• ')+val)
            index+=1
        return '\n\n'+'\n'.join(parts)+'\n\n'
    inner=''.join(render(c) for c in node.children)
    if name in BLOCKS:return '\n\n'+inner.strip()+'\n\n'
    if name=='li':return '\n'+inner.strip()+'\n'
    if name in ('td','th'):return inner+'\t'
    return inner
def clean_text(value):
    lines=[re.sub(r'[ \t\u00a0]+',' ',s).strip() for s in value.splitlines()]
    result=[]
    for s in lines:
        if STOP.fullmatch(s):break
        if s or (result and result[-1]):result.append(s)
    return '\n'.join(result).strip()
def extract(raw,encoding=None):
    soup=BeautifulSoup(raw,'html.parser',from_encoding=encoding)
    page_title=(soup.title.get_text(' ',strip=True).split(' | ')[0] if soup.title else '')
    if not page_title or re.search(r'captcha|access denied|just a moment|помилка 404',page_title,re.I):raise ValueError('Invalid source page')
    for el in soup.select(REMOVE):
        if el.parent:el.decompose()
    options=[]
    for sel in SELECTORS:
        for el in soup.select(sel):
            txt=clean_text(render(el))
            if len(txt)<500 or sum(1 for p in el.find_all(['p','li']) if len(p.get_text(strip=True))>70)<2:continue
            if 'Останні відгуки' in txt or 'Парафія святого Архистратига Михаїла, Київ, Пирогів' in txt[:300]:continue
            if sum(1 for c in txt if '\u0400'<=c<='\u04ff')<200:continue
            options.append((sel,txt))
        if options:break
    if not options:
        for h in soup.find_all(['h1','h2']):
            ht=h.get_text(' ',strip=True).strip('.')
            if not ht or ht not in page_title:continue
            for parent in list(h.parents)[:4]:
                if parent.name in ('body','html','[document]'):break
                txt=clean_text(render(parent))
                start=txt.find(ht)
                if start<0:continue
                txt=txt[start+len(ht):].lstrip('. \n')
                if len(txt)>500 and len(parent.find_all('p'))>=2 and 'Останні відгуки' not in txt:
                    options.append(('title-parent',txt));break
            if options:break
    if not options:raise ValueError('No reliable text container')
    _,body=max(options,key=lambda item:len(item[1]))
    if body.split('\n',1)[0].strip('.')==page_title.strip('.'):
        body=body.split('\n',1)[-1].lstrip()
    if len(body)<500:raise ValueError('Too short')
    return body
def build(bodies):
    books=[]
    for gid,title in META['groups']:
        books.append(dict(id=gid,parent=-1,title=title,text=''))
        for e in META['items']:
            if e['parent']!=gid:continue
            n=e['number'];body=bodies[n]
            if sha(body)!=e['sha256']:raise ValueError(f'Archive source hash mismatch: {n}')
            parts=body.split('\n\n')
            end=next((i for i,p in enumerate(parts) if re.match(r'^Переклад\s+(?:прот\.|Андрія|Костянтина)',p) or '| Зміст |' in p),len(parts))
            if n==17:end=208
            body='\n\n'.join(parts[e['start']:end]).strip()
            assert len(body)>500 and not any(x in body for x in ('БібліотекаСвятоотцівські твориАпологети','| Зміст |'))
            b=dict(id=e['id'],parent=gid,title=e['title'],text=body)
            if e['author']:b['author']=e['author']
            if e['translator']:b['translator']=e['translator']
            books.append(b)
    assert len(books)==27 and sum(bool(b['text']) for b in books)==17
    return 'window.BOOKS = '+json.dumps(books,ensure_ascii=False,separators=(',',':'))+';\n'
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--archive',type=pathlib.Path)
    p.add_argument('--reproduce',action='store_true')
    args=p.parse_args()
    if TARGET.exists() and sha(TARGET.read_text(encoding='utf-8'))==META['expected_data_sha256']:
        print('Verified existing offline corpus');return
    bodies={}
    if args.archive:
        with zipfile.ZipFile(args.archive) as z:
            manifest=json.loads(z.read('sources.json'))
            for e in manifest['items']:
                bodies[e['number']]=z.read(e['file']).decode('utf-8-sig').split('\n\n',1)[1].rstrip('\n')
    elif args.reproduce:
        for e in META['items']:
            n=e['number']
            body=extract(*fetch(e['url']))
            if sha(body)!=e['sha256']:raise ValueError(f'Source differs from supplied archive: {n}, {e["title"]}')
            bodies[n]=body
            print(f'{n}/17 verified against uploaded archive',flush=True)
            time.sleep(1.3)
    else:raise SystemExit('Supply the authorized archive or --reproduce')
    data=build(bodies)
    if sha(data)!=META['expected_data_sha256']:raise ValueError('Final library differs from locally prepared archive output')
    TARGET.write_text(data,encoding='utf-8')
    print('All 17 offline reading units verified against the supplied archive')
if __name__=='__main__':main()
