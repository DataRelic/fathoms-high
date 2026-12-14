"""Print a local reading copy of the same Markdown folios that GitHub shows.

The captions are bound into the book. Every film, tape and photograph is
read directly from its repository path. No network or local server is needed.
"""
from pathlib import Path
import argparse
import csv
from hashlib import file_digest
from html import escape
import json
import re
from urllib.parse import quote,unquote,urlsplit

from bs4 import BeautifulSoup
import cv2
from markdown_it import MarkdownIt
import numpy as np
from PIL import Image

from captions import timeline
from screen import ROOT
from web.routes import FILM, YOUTUBE, book_member


BOOK=ROOT/'Fathoms High.html'
FOLIOS={
    'diary':('README.md','Journal'),
    'brief':('journal/The brief.md','The brief'),
    'bench':('journal/README.md','Workbench'),
    'references':('journal/Reference shelf.md','References'),
    'after':('journal/After the film.md','After the film'),
    'notes':('source/direction.md','Shooting notes'),
    'studio':('PRODUCTION.md','Production'),
}
SLUGS={path:route for route,(path,_) in FOLIOS.items()}
WIPE={
    'purl_ma':('purl_a','The first whale','Purl'),
    'tower_b':('beam_tower_b','The lamp','Light in the air'),
    'town_e':('beam_town_e','Harbour study','The sweep'),
    'bank-before':('bank-after','First exposure','Retake'),
    '004855-print':('pin','Frame 4,855','Frame 4,856'),
}
MD=MarkdownIt('commonmark',{'html':True}).enable('table')


def contact_prints(check):
    """One small frame from each of the nine historical, sound-on screenings."""
    folder=ROOT/'journal/dailies'
    for path,f in zip(sorted(folder.glob('*.mp4')),(165,169,165,194,23,73,75,126,243),strict=True):
        movie=cv2.VideoCapture(str(path))
        try:
            if movie.get(cv2.CAP_PROP_FPS)!=24 or not movie.set(cv2.CAP_PROP_POS_FRAMES,f):
                raise ValueError('Bad screening format in '+path.name)
            ok,frame=movie.read()
            if not ok or frame.shape!=(330,726,3) or movie.get(cv2.CAP_PROP_POS_FRAMES)!=f+1:
                raise ValueError('Missing exposure in '+path.name)
        finally:
            movie.release()
        picture=cv2.resize(frame,(418,190),interpolation=cv2.INTER_AREA)
        dest=path.with_suffix('.png')
        if check:
            if not np.array_equal(picture,cv2.imread(str(dest))):
                raise ValueError('Check contact print '+path.name)
        elif not cv2.imwrite(str(dest),picture):
            raise OSError(dest)


def member(label):
    p=ROOT/label
    if not p.resolve().is_relative_to(ROOT) or not p.exists():
        raise ValueError('Missing or outside the book '+label)
    for part in p.relative_to(ROOT).parts[::-1]:
        if all(s.name!=part for s in p.parent.iterdir()):
            raise ValueError('Incorrect capitalisation '+label)
        p=p.parent
    return ROOT/label


def verify():
    album=ROOT/'cinema'
    checks=[('cinema/'+name,sha) for sha,name in
            (row.split('  ',1) for row in (album/'SHA256SUMS').read_text(encoding='utf8').splitlines())]
    expected={album/'SHA256SUMS',*(ROOT/n for n,_ in checks)}
    if expected!={i for i in album.rglob('*') if i.is_file()}:
        raise ValueError('The theatre inventory has changed')
    with (ROOT/'journal/Record.csv').open(encoding='utf8',newline='') as f:
        checks.extend(('journal/'+r['File'],r['SHA-256']) for r in csv.DictReader(f))
    for name,sha in checks:
        with member(name).open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=sha:
                raise ValueError('Digest mismatch '+name)
    print('Verified',len(checks),'issued files and historic items')


def slug(title):
    return re.sub(r'[^\w -]','',title.lower()).strip().replace(' ','-')


def route_links(doc,path,targets):
    for tag in doc.select('a[href],img[src]'):
        key='src' if tag.name=='img' else 'href'
        url=urlsplit(tag[key])
        hosted=book_member(url)
        if not hosted and url.scheme in ('http','https') and key=='href':
            tag['target']='_blank'
            tag['rel']='noopener noreferrer'
            tag['class']=['external']
            continue
        if not hosted and (url.scheme or url.netloc or url.query):
            raise ValueError(tag[key])
        original=ROOT/hosted if hosted else (path.parent/unquote(url.path)).resolve() if url.path else path
        name=original.relative_to(ROOT).as_posix()
        frag=unquote(url.fragment)
        if name in SLUGS:
            dest=SLUGS[name]+('/'+frag if frag else '')
            tag[key]='#'+dest
            targets.add(dest)
            continue
        if name==BOOK.name:
            tag[key]='#diary'
            continue
        member(name)
        tag[key]=quote(name,safe='/')+('#'+quote(frag) if frag else '')
        if key=='src':
            if not tag.get('alt'):
                raise ValueError('Describe '+name)
            with Image.open(original) as im:
                tag['width'],tag['height']=map(str,im.size)
            tag['loading']='lazy'
            tag['decoding']='async'
        elif original.suffix in ('.mp4','.flac','.png','.webp'):
            tag['data-media']=original.suffix[1:]
            tag['data-label']=original.stem
            if name.startswith('journal/dailies/'):
                entry=tag.find_parent('tr')
                link=entry.find('strong') if entry else None
                tag['data-label']=link.get_text(strip=True) if link else tag.get_text(strip=True)
            tag['aria-haspopup']='dialog'
        elif original.suffix=='.html':
            tag['class']=['interactive']
            tag['target']='_blank'
            tag['rel']='noopener'
        elif original.suffix in ('.mid','.blend','.csv','.mei','.py','.glsl','.lock','.json','.vtt'):
            tag['download']=original.name


def photographs(doc):
    for img in doc.select('img'):
        if img.parent.name!='a':
            a=doc.new_tag('a',href=img['src'])
            a['data-media']=Path(img['src']).suffix[1:]
            a['data-label']=img['alt']
            a['aria-haspopup']='dialog'
            img.wrap(a)
        img.parent['class']=[*img.parent.get('class',[]),'photo']
    for p in doc.select('p'):
        pics=p.select('img')
        if not pics:
            continue
        p['class']=['spread','paired' if len(pics)>1 else 'single']
        if any('piano.png' in im['src'] for im in pics):
            p['class'].append('souvenirs')
        lookup={Path(im['src']).stem:im for im in pics}
        for k,(other,left,right) in WIPE.items():
            if k not in lookup:
                continue
            a,b=lookup[k],lookup[other]
            if (a['width'],a['height'])!=(b['width'],b['height']):
                raise ValueError('Mismatched angles in '+k)
            btn=doc.new_tag('button',type='button')
            btn['data-wipe']=k
            btn['data-first']=a['src']
            btn['data-next']=b['src']
            btn['data-left']=left
            btn['data-right']=right
            btn['aria-haspopup']='dialog'
            btn.string='Compare  ·  '+left+'  /  '+right
            p.insert_after(btn)


def folio(route,targets,heads):
    name,label=FOLIOS[route]
    path=member(name)
    doc=BeautifulSoup(MD.render(path.read_text(encoding='utf8')),'html.parser')
    if route=='diary':
        # GitHub opens the upload. A downloaded book must work offline.
        poster=doc.find('h1').find_previous_sibling('p').a
        if poster['href']==YOUTUBE:
            poster['href']=quote(FILM)
    route_links(doc,path,targets)
    h=doc.find('h1')
    if not h:
        raise ValueError('No folio heading '+name)
    cover=''
    if route=='diary':
        poster=h.find_previous_sibling('p')
        poster['class']=['poster']
        poster.img['loading']='eager'
        poster.img['fetchpriority']='high'
        play=doc.new_tag('span')
        play.string='Play film   ·   3:33'
        poster.a.append(play)
        cover=str(poster.extract())
        h['class']=['sr']
        credits=h.find_next_sibling('p')
        credits['class']=['credits']
        intro=credits.find_next_sibling('p')
        intro['class']=['intro']
        # The book is already open locally. Its masthead holds the main links.
        for sib in list(intro.next_siblings):
            if getattr(sib,'name','')=='h2':
                break
            sib.extract()
    else:
        for sib in list(h.previous_siblings):
            sib.extract()
        cap=doc.new_tag('p')
        cap['class']=['kicker']
        cap.string='Fathoms High   /   '+label
        h.insert_before(cap)
    photographs(doc)
    contents=[]
    heads.add(route)
    for header in doc.select('h2,h3'):
        title=header.get_text(strip=True)
        when,split,text=title.partition('　')
        if split and re.fullmatch(r'\d\d:\d\d',when):
            header.clear()
            stamp=doc.new_tag('time',datetime=when)
            stamp.string=when
            header.append(stamp)
            header.append(text)
            key=when.replace(':','')
            nav='<time>'+when+'</time>'+escape(text)
        else:
            key=slug(title)
            nav=escape(title)
        uid=route+'/'+key
        if uid in heads:
            raise ValueError('Repeated heading '+uid)
        heads.add(uid)
        header['id']=uid
        header['tabindex']='-1'
        if not (route=='studio' and header.name=='h3'):
            contents.append('<a href="#'+uid+'">'+nav+'</a>')
    for table in doc.select('table'):
        wrapper=doc.new_tag('div',tabindex='0')
        wrapper['class']=['paper-table']
        wrapper['role']='region'
        header=table.find_previous(['h1','h2','h3'])
        wrapper['aria-label']=header.get_text(' ',strip=True)
        if route=='bench' and header.get_text(strip=True)=='Dailies':
            wrapper['class'].append('dailies')
        table.wrap(wrapper)
    for pre in doc.select('pre'):
        pre['tabindex']='0'
    menu='<nav aria-label="On this page">'+''.join(contents)+'</nav>'
    art=('<article hidden data-folio="'+route+'" aria-label="'+label+'" tabindex="-1">'+cover+
         '<div class="paper"><aside><div class="rail"><p>On this page</p>'+menu+
         '<a class="back" href="#'+route+'">Back to top ↑</a></div></aside>'+
         '<div class="copy">'+str(doc)+'</div></div></article>')
    return art


def bind():
    targets,heads=set(),set()
    text='\n'.join(folio(route,targets,heads) for route in FOLIOS)
    if targets-heads:
        raise ValueError('Broken headings '+str(targets-heads))
    links=''.join(f'<a href="#{tag}">{label}</a>' for tag,(_,label) in FOLIOS.items() if tag!='notes')
    data=Path(__file__).with_name('diary.html').read_text(encoding='utf8')
    captions=json.dumps(timeline(journal=True),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    data=data.replace('@@LINKS@@',links).replace('@@PAGES@@',text).replace('@@CAPTIONS@@',captions)
    if '@@' in data:
        raise ValueError('Unbound signature')
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Audit the existing book without replacing it')
    opt=parser.parse_args()
    verify()
    contact_prints(opt.check)
    data=bind()
    if opt.check:
        if BOOK.read_text(encoding='utf8')!=data:
            raise ValueError('The reading copy needs to be printed again.')
    else:
        BOOK.write_text(data,encoding='utf8',newline='\n')
    print(BOOK,len(FOLIOS),'folios',len(data),'characters')
