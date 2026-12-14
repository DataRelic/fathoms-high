"""Build the site from the checked-in edition. Requires Python 3.11+ and FFmpeg."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import file_digest
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
from urllib.parse import quote, unquote, urlsplit

from media import Media, once
from routes import BOOK, FILM, PAGES, ROOT, THEATRE, YOUTUBE, site_origin

HERE = Path(__file__).resolve().parent
REPO = 'https://github.com/DataRelic/fathoms-high'
COVER = 'cinema/Artwork/Fathoms High.png'
DESCRIPTION = ('At sunset, a puffin plays three notes from a lighthouse above the clouds. '
               'Tonight, someone plays them back. An animated musical short by Astra.')
JOURNAL = ('journal/stills', 'journal/pages', 'journal/Blender', 'journal/dailies', 'journal/tapes',
           'journal/Screening')
FOLDERS = {'cinema':'/screening-room/', 'cinema/Captions':'/screening-room/#captions',
           'journal':'/#bench'}
ASSETS = ('assets/icon.svg', 'journal/Record.csv', 'audio/Fathoms High.mid',
          'audio/The Watch Call/The Watch Call.mei', 'audio/cues.json', 'audio/performance.csv',
          'audio/foley/mix.json', 'audio/Special Delivery/foley/mix.json')
FORMATS = {'.png', '.jpg', '.webp', '.svg', '.pdf', '.flac', '.vtt', '.mid', '.mp4', '.blend'}


def valid(name):
    path = ROOT / name
    if not path.resolve().is_relative_to(ROOT) or path.is_symlink() or not path.is_file():
        raise ValueError('Missing or invalid archive member ' + name)
    return path


def inventory():
    """Use the screening checksums and only the published journal directories."""
    checks = {}
    for row in valid('cinema/SHA256SUMS').read_text(encoding='utf8').splitlines():
        digest, name = row.split('  ', 1)
        checks['cinema/' + name] = digest
    with valid('journal/Record.csv').open(encoding='utf8', newline='') as f:
        for row in csv.DictReader(f):
            checks['journal/' + row['File']] = row['SHA-256']
    for name, digest in checks.items():
        with valid(name).open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError('Digest mismatch ' + name)
    print('Verified', len(checks), 'issued files and original studies', flush=True)
    yield from ASSETS
    yield 'cinema/SHA256SUMS'
    for name in checks:
        if name.startswith('cinema/') and not name.endswith('.html'):
            if Path(name).suffix not in FORMATS:
                raise ValueError('Unexpected file in the screening room ' + name)
            yield name
    for folder in JOURNAL:
        for item in sorted((ROOT / folder).iterdir()):
            if item.suffix.lower() in FORMATS:
                yield item.relative_to(ROOT).as_posix()


def previews(site, text, media):
    """Serve compact stills in the text. The loupe and downloads keep the originals."""
    images = {unquote(src) for src in re.findall(r'<img [^>]*?src="([^"]+\.png)"', text)}
    images.add(COVER)

    def compress(name):
        target = site / name
        width = 1640 if name == COVER else 1320
        quality = 94 if name == COVER else 90
        args = ['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-threads', '1', '-i', str(target),
                '-filter_threads', '1', '-vf', f"scale='min(iw,{width})':-2:flags=lanczos",
                '-frames:v', '1', '-c:v', 'libwebp', '-quality', str(quality), '-threads', '1',
                # image2pipe preserves libwebp's length. The WebP muxer on some
                # hosts needs seekable output to fill in its RIFF header.
                '-f', 'image2pipe', 'pipe:1']
        data = subprocess.check_output(args)
        if (data[:4] != b'RIFF' or data[8:12] != b'WEBP' or
                int.from_bytes(data[4:8], 'little') + 8 != len(data)):
            raise ValueError('WebP failed ' + name)
        return name, media.store(data, 'webp')

    with ThreadPoolExecutor(max_workers=3) as pool:
        sources = dict(pool.map(compress, sorted(images)))
    pattern = r'(<img [^>]*?src=")([^"]+\.png)"'
    return re.sub(pattern, lambda m: m[1] + sources[unquote(m[2])] + '"', text), sources


def root_links(text, member, site):
    """Resolve the file edition's references before moving the page to its permalink."""
    def link(match):
        start, attr, raw = match.groups()
        url = urlsplit(unescape(raw))
        if url.scheme or not url.path or url.path.startswith('/'):
            return match[0]
        name = posixpath.normpath(posixpath.join(posixpath.dirname(member), unquote(url.path)))
        if name == 'README.md':
            dest = '/'
        elif name in FOLDERS:
            dest = FOLDERS[name]
        elif name == FILM and attr == 'href' and member in (BOOK, THEATRE):
            return start + 'data-feature href="' + PAGES[FILM] + '"'
        elif name in PAGES and name != FILM:
            dest = PAGES[name]
        elif (site / name).is_file():
            # The diary recognises recordings with an album sleeve by this prefix.
            dest = ('' if member == BOOK else '/') + quote(name)
        elif name.startswith('source/') or name in ('source', 'assets', 'audio', 'assets/light',
                                                     'requirements.lock', 'assets/music/manifest.json'):
            path = ROOT / name
            if not path.exists() or not path.resolve().is_relative_to(ROOT):
                raise ValueError(name)
            view = 'tree' if path.is_dir() else 'blob'
            dest = f'{REPO}/{view}/master/{quote(name)}'
        else:
            raise ValueError(f'Unbound link {name} from {member}')
        if url.fragment:
            dest += '#' + url.fragment
        return start + attr + '="' + escape(dest, quote=True) + '"'

    text = re.sub(r'(<(?:a|img|link|video|audio|source)\b[^<>]*?\s)(href|src|poster)="([^"]*)"', link, text)
    # A video has both a source and a poster.
    text = re.sub(r'(<video\b[^<>]*?\s)(poster)="([^"]*)"', link, text)
    text = re.sub(r'(<video\b[^<>]*?\s)(src)="([^"]*)"', link, text)
    text = re.sub(r'(<a\b[^<>]*?) download="[^"]+"(?=[^<>]*href="https://github.com/)', r'\1', text)
    # The two offline players continue to own the other films and all audio.
    text = re.sub(r'<a\b[^<>]* data-feature [^<>]*>',
                  lambda m: m[0].replace(' data-media="mp4"', '').replace(' data-screen="Fathoms High"', ''), text)
    return text


def navigation(text, route):
    if route == '/screening-room/':
        top = '<div class="fh-return"><a href="/"><img src="/assets/icon.svg" alt="">Production journal</a><span>Whistler’s Reach</span></div>'
        text = once(text, '<main class="wrap">', '<main class="wrap">' + top)
        downloads = ' '.join(
            f'<a download href="/cinema/Captions/{quote(name)}.en.vtt">{name}</a>'
            for name in ('Fathoms High', 'Special Delivery', 'Wingbeat', 'Pavilion'))
        text = once(text, '<footer>', '<section id="captions"><h2>Sound captions</h2><p>Download English WebVTT files</p>'
                    '<div>' + downloads + '</div></section><footer>')
        text = once(text, '</style>', '''
.fh-return,.fh-return a,#captions div{display:flex;align-items:center;gap:10px}
.fh-return{justify-content:space-between;padding:8px clamp(15px,4vw,38px);font-size:.92rem;color:var(--gold)}
.fh-return a{min-height:44px}.fh-return img{width:34px}.fh-return span{font:italic 1.15rem Georgia,serif;color:var(--paper)}
#captions{padding-top:1.75rem;scroll-margin-top:1rem}#captions p{margin-top:.6rem;color:var(--soft);font-size:.9rem}
#captions div{flex-wrap:wrap;gap:0 1.65rem}#captions a{display:flex;align-items:center;min-height:44px;color:var(--gold)}
#captions a:hover,.fh-return a:hover{text-decoration:underline}
@media(max-width:458px){.fh-return span{font-size:1rem}.fh-return{font-size:.82rem}}@media(max-width:355px){.fh-return span{display:none}}
</style>''')
    elif route in ('/five-pages/', '/a-visitor/', '/listening-notebook/'):
        text = once(text, '<main>', '<main><a class="fh-back" href="/#bench">‹　Back to the workbench</a>')
        text = once(text, '</style>', '''
.fh-back{display:inline-flex;align-items:center;min-height:42px;color:inherit;text-decoration:none;font:600 .88rem system-ui,sans-serif}
.fh-back:hover{text-decoration:underline}.fh-back:focus-visible{outline:2px solid currentColor}
</style>''')
    return text


def feature(text, member):
    """Use one click-to-load player on the watch page and both book covers."""
    if member == BOOK:
        text = once(text, 'function openMedia(a){',
                    "document.addEventListener('fh:watched',()=>{unsealed=true});\nfunction openMedia(a){")
    if member != FILM:
        if ' data-feature ' not in text:
            raise ValueError('Missing film ticket in ' + member)
        modal = '''<dialog id="fh-theatre" aria-label="Fathoms High">
<div class="fh-bar"><strong>Fathoms High</strong>@@PLAYERS@@
<button id="fh-close" type="button" aria-label="Close film" autofocus>×</button></div>
<div id="fh-stage"></div>
</dialog>'''
        text = once(text, '</body>', modal + '\n</body>')
    players = f'''<a id="fh-youtube" target="_blank" rel="noopener noreferrer" href="{YOUTUBE}">YouTube ↗</a>
<a id="fh-switch" href="/{quote(FILM)}">Play MP4</a>'''
    text = once(text, '@@PLAYERS@@', players)
    css = (HERE / 'feature.css').read_text(encoding='utf8')
    js = (HERE / 'feature.js').read_text(encoding='utf8')
    text = once(text, '</style>', css + '\n</style>')
    return once(text, '</body>', f'''<template id="fh-print">
<video aria-label="Fathoms High by Astra" width="1232" height="560" playsinline controls preload="none" src="/{quote(FILM)}">
  <track kind="captions" label="English · sound captions" srclang="en" src="/cinema/Captions/Fathoms%20High.en.vtt">
</video>
</template>
<script>{js}</script>
</body>''')


def publish(site, route, text, origin, media):
    title = re.search(r'<title>([^<]+)</title>', text)[1]
    headers = f'''<meta name="description" content="{DESCRIPTION}">
<meta name="theme-color" content="#061825">
<meta property="og:type" content="video.movie">
<meta property="og:title" content="{escape(unescape(title))}">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:image" content="{origin}/cinema/Artwork/Fathoms%20High.png">
<meta property="og:image:alt" content="Pip watches a tiny blue whale in a bubble above the clouds.">
<meta property="og:url" content="{origin}{route}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{origin}{route}">'''
    if 'rel="icon"' not in text:
        headers += '\n<link rel="icon" type="image/svg+xml" href="/assets/icon.svg">'
    text = once(text, '</title>', '</title>\n' + headers)
    text = media.code(text)
    path = site / route.lstrip('/') / 'index.html'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf8', newline='\n')
    print(f'{route:<24}{path.stat().st_size:9,} bytes', flush=True)


class Links(HTMLParser):
    def __init__(self, root, page):
        super().__init__()
        self.root, self.page = root, page

    def handle_starttag(self, tag, pairs):
        for name, value in pairs:
            if name not in ('href', 'src', 'poster', 'data-first', 'data-next') or not value:
                continue
            url = urlsplit(value)
            if not url.path or url.scheme or url.netloc:
                continue
            full = self.root if url.path.startswith('/') else self.page.parent
            target = (full / unquote(url.path.lstrip('/'))).resolve()
            if target.is_dir():
                target = target / 'index.html'
            if not target.is_relative_to(self.root) or not target.is_file():
                raise ValueError(f'{self.page.name} points to {value}')


def build(site, origin, *, review=False):
    if site.exists() and any(site.iterdir()):
        raise ValueError('Choose an empty output directory')
    site.mkdir(parents=True, exist_ok=True)
    for name in inventory():
        out = site / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(valid(name), out)
    media = Media(site)
    home, images = previews(site, valid(BOOK).read_text(encoding='utf8'), media)
    for member, route in PAGES.items():
        if member == FILM:
            text = (HERE / 'watch.html').read_text(encoding='utf8')
            text = once(text, '@@COVER@@', images[COVER])
            text = once(text, '@@YOUTUBE@@', YOUTUBE)
            text = once(text, '@@PIP@@', images['journal/stills/pip_c.png'])
            text = once(text, '@@SKETCHES@@', images['journal/pages/notebook.png'])
            text = once(text, '@@PIANO@@', images['journal/pages/piano.png'])
        else:
            text = home if member == BOOK else valid(member).read_text(encoding='utf8')
            text = media.player(text, route)
            text = navigation(root_links(text, member, site), route)
        if member in (BOOK, THEATRE, FILM):
            text = feature(text, member)
        publish(site, route, text, origin, media)
    if review:
        # Only the optional real-time audio check loads this module.
        shutil.copyfile(valid('source/tools/desk-meter.js'), site / 'desk-meter.js')
    (site / 'robots.txt').write_text('User-agent: *\nDisallow: ' + ('/' if review else '') + '\n', encoding='ascii')
    for page in site.rglob('*.html'):
        parser = Links(site, page)
        parser.feed(page.read_text(encoding='utf8'))
        parser.close()
    print('Verified links across', len(PAGES), 'pages', flush=True)


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('output', type=Path)
    arg.add_argument('--origin', required=True, type=site_origin, help='Base URL for canonical and social links')
    arg.add_argument('--review', action='store_true', help='Exclude indexing and include the optional audio check')
    args = arg.parse_args()
    build(args.output.resolve(), args.origin, review=args.review)
