"""Print the widescreen video thumbnail from the clean playbill plate and pen paths."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'masters/Launch/Fathoms High - Thumbnail.png'


def print_thumbnail():
    plate = ROOT / 'work/picture/frames/007000.png'
    title = ROOT / 'cinema/Artwork/Playbill.svg'
    for path in (plate, title):
        if not path.is_file():
            raise FileNotFoundError(path)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=['--disable-gpu', '--mute-audio'])
        try:
            page = browser.new_page(offline=True, viewport={'width':1280, 'height':720}, device_scale_factor=1)
            page.goto(Path(__file__).with_suffix('.html').as_uri())
            page.evaluate('Promise.all(Array.from(document.images,i=>i.decode()))')
            page.screenshot(path=OUT)
        finally:
            browser.close()
    print(OUT, OUT.stat().st_size, 'bytes')


if __name__=='__main__':
    print_thumbnail()
