"""Unpack the issued, self-contained instruments for use over HTTP.

The offline players still own the animation, clocks, scoring and controls.
Only their asset locations and the two Web Audio readers change on the web.
"""
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import quote


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Expected one occurrence of ' + old[:70])
    return text.replace(old, new)


def payload(text, variable, edit):
    prefix = 'const ' + variable + '='
    i = text.index(prefix) + len(prefix)
    data, end = json.JSONDecoder().raw_decode(text, i)
    edit(data)
    return text[:i] + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + text[end:]


def unpack(encoded):
    return base64.b64decode(encoded, validate=True)


class Media:
    def __init__(self, dest):
        self.root = dest
        self.directory = dest / 'media'
        self.directory.mkdir()
        self.known = {}
        for folder in ('cinema/Music', 'journal/tapes'):
            for item in (dest / folder).iterdir():
                self.known[sha256(item.read_bytes()).digest()] = '/' + quote(item.relative_to(dest).as_posix())

    def store(self, blob, suffix):
        digest = sha256(blob)
        if digest.digest() in self.known:
            return self.known[digest.digest()]
        name = digest.hexdigest()[:32] + '.' + suffix
        target = self.directory / name
        if not target.exists():
            target.write_bytes(blob)
        return '/media/' + name

    def embedded(self, text):
        kinds = {
            'video/mp4':'mp4', 'image/jpeg':'jpg', 'image/webp':'webp', 'audio/flac':'flac',
            'audio/midi':'mid', 'application/pdf':'pdf',
        }

        def replace(match):
            return self.store(unpack(match[2]), kinds[match[1]])

        return re.sub(r'data:(' + '|'.join(kinds) + r');base64,([a-zA-Z0-9+/]{16,}={0,2})', replace, text)

    def pit(self, text, expected):
        # Each passage has one HTTP request, including only non-silent parts.
        # Offsets point to the original FLAC byte streams, without a transcode.
        index = []

        def reel(match):
            if int(match[1]) != len(index):
                raise ValueError('Out-of-order passage')
            audio = bytearray()
            ranges = []
            for track in json.loads(match[2]):
                if not track:
                    ranges.append(None)
                    continue
                data = unpack(track)
                if not data.startswith(b'fLaC'):
                    raise ValueError('Expected FLAC')
                begin = len(audio)
                audio.extend(data)
                ranges.append([begin, len(audio)])
            index.append([self.store(audio, 'bin'), ranges])
            return ''

        text = re.sub(r'<script id="reel(\d+)" type="application/json">([^<]+)</script>', reel, text)
        if len(index) != expected:
            raise ValueError('Missing recordings')
        insert = Path(__file__).with_name('passages.js').read_text(encoding='utf8')
        insert = once(insert, '@@REELS@@', json.dumps(index, separators=(',', ':')))
        begin = text.index('async function loadPage(index){')
        end = text.index('function fetchPage(index){', begin)
        text = text[:begin] + insert + '\n' + text[end:]
        text = once(text, 'preload="auto" muted', 'preload="metadata" muted')
        text = once(text, "arming?'Stop':stopped?'Play':'Pause'", "arming?'Loading…':stopped?'Play':'Pause'")
        text = once(text, 'Check the local file and audio output.', 'Check the connection and audio output, then press Play again.')
        return text

    def notebook(self, text):
        def external(parts):
            for tape in parts:
                tape['audio'] = self.store(unpack(tape['audio']), 'flac')

        text = payload(text, 'parts', external)
        # Create/resume AudioContext during the click. A failed request can
        # be retried without losing the chosen instrument or beat.
        begin = text.index('function power(){')
        end = text.index('function position(){', begin)
        return text[:begin] + Path(__file__).with_name('tapes.js').read_text(encoding='utf8') + '\n' + text[end:]

    def orbit(self, text):
        def external(stage):
            if len(stage['photos']) != 97:
                raise ValueError('Missing exposure')
            stage['photos'] = [self.store(unpack(image), 'webp') for image in stage['photos']]
        text = payload(text, 'stage', external)
        text = once(text, "im.src='data:image/webp;base64,'+stage.photos[i];", 'im.src=stage.photos[i];')
        return once(text, '    if(i+j<=max)picture(i+j);\n    if(i-j>=0)picture(i-j);',
                    '    if(i+j<=max)picture(i+j).catch(()=>bitmap.delete(i+j));\n'
                    '    if(i-j>=0)picture(i-j).catch(()=>bitmap.delete(i-j));')

    def cameras(self, text, pocket):
        def locate(rows):
            for row in rows:
                for k in ('video', 'image'):
                    row[k] = '/cinema/' + row[k]

        if not pocket:
            text = payload(text, 'frames', locate)
            text = once(text, ":'Book/'+pad(row.frame,6)", ":'/cinema/Book/'+pad(row.frame,6)")
        return text

    def player(self, text, route):
        if route in ('/from-the-pit/', '/a-visitor/'):
            text = self.pit(text, 15 if route == '/from-the-pit/' else 1)
        elif route == '/bless-you/':
            text = self.orbit(text)
        elif route == '/listening-notebook/':
            text = self.notebook(text)
        elif route in ('/camera-book/', '/five-pages/'):
            text = self.cameras(text, route == '/five-pages/')
        return self.embedded(text)

    def code(self, text):
        # No inline script permission or third-party hosts on the web origin.
        def replace(match):
            url = self.store(match[1].encode('utf8'), 'js')
            return f'<script src="{url}" defer></script>'

        return re.sub(r'<script>(.*?)</script>', replace, text, flags=re.S)
