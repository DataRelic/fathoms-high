"""Map the portable collection to web routes and back again."""
import argparse
from functools import lru_cache
from pathlib import Path
import posixpath
import re
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
YOUTUBE = 'https://www.youtube.com/watch?v=jH0lYIGHf3w'
BOOK = 'Fathoms High.html'
FILM = 'cinema/Fathoms High.mp4'
THEATRE = "cinema/Whistler's Reach.html"
PAGES = {
    BOOK: '/',
    FILM: '/watch/',
    THEATRE: '/screening-room/',
    'cinema/Camera Book.html': '/camera-book/',
    'cinema/From the Pit.html': '/from-the-pit/',
    'cinema/Extras/The Watch Call.html': '/piano/',
    'cinema/Extras/The Wind Chest.html': '/wind-chest/',
    'cinema/Extras/Bless You!.html': '/bless-you/',
    'cinema/Extras/Small Steps.html': '/small-steps/',
    'journal/Three ways to ask.html': '/listening-notebook/',
    'journal/Five pages.html': '/five-pages/',
    'journal/A visitor.html': '/a-visitor/',
}
BY_PATH = {route: file for file, route in PAGES.items()}
if len(PAGES) != len(BY_PATH):
    raise ValueError('Duplicate web route')


def site_origin(address):
    """Accept a bare HTTP(S) origin, without credentials or a subdirectory."""
    url = urlsplit(address)
    if (url.scheme not in ('http', 'https') or not url.hostname or url.username is not None
            or url.path not in ('', '/') or url.query or url.fragment
            or not re.fullmatch(r'[a-zA-Z0-9.-]+(?::[0-9]+)?', url.netloc)):
        raise ValueError('Expected a site origin such as https://example.org')
    if url.port == 0:
        raise ValueError('Invalid port')
    return f'{url.scheme}://{url.netloc}'


@lru_cache(None)
def book_site():
    """Only convert absolute links on the host of the illustrated book."""
    text = (ROOT / 'README.md').read_text(encoding='utf8')
    links = re.findall(r'\[Open the illustrated book\]\(([^)]+)\)', text)
    if len(links) != 1:
        raise ValueError('The README should identify one illustrated book')
    return None if unquote(links[0]) == BOOK else site_origin(links[0])


def book_member(url):
    """Resolve our hosted links to the corresponding files when binding the book."""
    if not url.netloc or f'{url.scheme}://{url.netloc}' != book_site():
        return None
    if url.query:
        raise ValueError('Unexpected query in a screening link')
    member = BY_PATH.get(url.path, unquote(url.path.lstrip('/')))
    if not member or not (ROOT / member).resolve().is_relative_to(ROOT):
        raise ValueError('Outside the edition')
    return member


def rewrite(path, origin):
    def route(match):
        url = urlsplit(match['target'])
        member = book_member(url)
        if member is None:
            if url.scheme or url.netloc or not url.path:
                return match[0]
            member = posixpath.normpath(posixpath.join(path.parent.relative_to(ROOT).as_posix(),
                                                       unquote(url.path)))
            if member not in PAGES and not (member.startswith(('cinema/', 'journal/')) and
                                            member.endswith(('.flac', '.mp4', '.pdf', '.mid'))):
                return match[0]
        if not (ROOT / member).is_file():
            raise ValueError(f'No file for {member}')
        if origin:
            dest = origin + PAGES.get(member, '/' + quote(member))
        else:
            dest = quote(posixpath.relpath(member, path.parent.relative_to(ROOT).as_posix()))
        return match['prefix'] + dest + ('#' + url.fragment if url.fragment else '')

    text = path.read_text(encoding='utf8')
    return re.sub(r'(?P<prefix>\]\(|href=")(?P<target>[^\s")]+)', route, text)


def sync(origin, write=False):
    for name in ('README.md', 'PRODUCTION.md', 'journal/README.md', 'journal/After the film.md',
                 'journal/Screening/README.md', 'source/web/README.md'):
        path = ROOT / name
        result = rewrite(path, origin)
        if path.read_text(encoding='utf8') != result:
            if not write:
                raise ValueError(f'Check links in {name}. Use --write to update the collection.')
            path.write_text(result, encoding='utf8', newline='\n')
            print('Updated links in', name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--origin', type=site_origin, help='Link to an online edition. Omit for portable paths.')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    # A check follows the edition on disk. Only an explicit write changes its links.
    sync(args.origin if args.write or args.origin else book_site(), args.write)
