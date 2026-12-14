"""Walk the bound diary and its local players with networking disabled."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright

from captions import timeline
from diary import BOOK,FOLIOS,WIPE
from exhibition import test,check


def resize(page,width,height):
    page.set_viewport_size({'width':width,'height':height})
    size=page.evaluate('[innerWidth,document.documentElement.scrollWidth]')
    check(size[1]<=width+1,('page overflow',size,page.url))


def focus(page,locator):
    target=page.locator(locator)
    target.focus()
    page.keyboard.press('Enter')


def stop(page):
    page.keyboard.press('Escape')
    page.wait_for_function("!document.querySelector('dialog[open],#stage audio,#stage video,#stage img')")


def navigate(page,tag):
    page.locator('a[href="#'+tag+'"]:visible').first.click()
    page.wait_for_function('t=>active.dataset.folio===t',arg=tag.split('/')[0])


def text(page):
    check(page.evaluate("active.dataset.folio==='diary' && !unsealed"),'first opening')
    focus(page,'#sections a[href="#after"]')
    page.wait_for_function('decision.open')
    check(page.evaluate('active.dataset.folio==="diary"'),'spoiler guard')
    stop(page)
    resize(page,360,700)
    page.locator('#menu').click()
    navigate(page,'bench')
    check(page.locator('#menu').get_attribute('aria-expanded')=='false','chapters menu')
    resize(page,1170,826)
    navigate(page,'diary')
    navigate(page,'diary/2239')
    page.wait_for_function('previous==="diary/2239"')
    page.mouse.move(680,625)
    page.evaluate('window.scrollBy(0,172)')
    y=page.evaluate('scrollY')
    navigate(page,'brief')
    page.go_back()
    page.wait_for_function('y=>Math.abs(scrollY-y)<2 && active.dataset.folio==="diary"',arg=y)
    print('Reading position and closed spoiler section passed',flush=True)
    page.locator('#sections a[href="#after"]').click()
    page.locator('#unseal').click()
    page.wait_for_function("active.dataset.folio==='after' && unsealed")
    page.evaluate("document.querySelectorAll('img').forEach(im=>im.loading='eager')")
    page.wait_for_function('Array.from(document.images).every(i=>i.complete)')
    bad=page.evaluate('Array.from(document.images).filter(i=>!i.naturalWidth).map(i=>i.src)')
    check(not bad,('missing image',bad))
    for tag in FOLIOS:
        if tag=='notes':
            navigate(page,'after')
        navigate(page,tag)
        for width,height in [(320,616),(375,660),(768,436),(888,688),(1060,730),(1390,770)]:
            resize(page,width,height)
            check(page.evaluate("""() => {
              const nav=document.querySelector('.mast');
              return nav.scrollWidth<=nav.clientWidth+1 && active.getBoundingClientRect().height>0
                && [...active.querySelectorAll('.photo')].every(n=>n.getBoundingClientRect().width>0);
            }"""),(tag,width,'layout'))
    print(len(FOLIOS),'chapters,',page.locator('article img').count(),'images and six widths passed',flush=True)


def lenses(page):
    seen=set()
    for route in ('diary','bench','after'):
        navigate(page,route)
        for item in page.locator('article:visible [data-wipe]').all():
            name=item.get_attribute('data-wipe')
            seen.add(name)
            item.click()
            page.wait_for_function("viewer.open && glass && Array.from(glass.children).every(i=>i.naturalWidth>0)")
            page.keyboard.press('End')
            check(page.evaluate("axis.value==='100' && glass.style.getPropertyValue('--split')==='100%'"),name)
            for w,h in ((390,786),(782,358),(1140,822)):
                resize(page,w,h)
                rect=page.locator('.wipe').bounding_box()
                pos=rect['x']+rect['width']*.29
                page.mouse.click(pos,rect['y']+rect['height']*.42)
                check(page.evaluate("Math.abs(Number(axis.value)-29)<=1 && axis.getBoundingClientRect().bottom<=innerHeight+1"),(name,w))
            stop(page)
            check(item.evaluate('e=>document.activeElement===e'),('comparison focus',name))
    check(seen==WIPE.keys(),seen)
    img=page.locator('article:visible .photo[data-media=png]').first
    img.click()
    page.wait_for_function("viewer.open && stage.querySelector('img')?.naturalWidth>0")
    stop(page)
    print('Five comparisons, single still, focus, keyboard and pointer passed',flush=True)


def projection(page):
    seen=set()
    tracks=timeline(journal=True)
    for tag in ('diary','bench'):
        navigate(page,tag)
        for a in page.locator('article:visible a:is([data-media=mp4],[data-media=flac])').all():
            filename=a.get_attribute('href')
            if filename in seen:
                continue
            seen.add(filename)
            name=a.get_attribute('data-label')
            a.scroll_into_view_if_needed()
            opening=page.evaluate('scrollY')
            a.click()
            page.wait_for_function("""() => {
              const m=stage.querySelector('video,audio');
              return m && (m.error || (!m.paused && m.currentTime>.04 && isFinite(m.duration)));
            }""")
            check(page.evaluate("!stage.querySelector('video,audio').error"),('bad media',filename))
            video=a.get_attribute('data-media')=='mp4'
            official=video and name in tracks
            check(page.locator('#cc').is_visible()==official,('caption controls',filename))
            if official:
                check(page.evaluate('audioTrack.cues.length')==len(tracks[name]),('caption count',filename))
                page.locator('#cc').click()
                check(page.evaluate("ccOn===(audioTrack.mode==='showing')"),'CC state')
            for width,height in ((340,648),(718,342),(1140,816)):
                resize(page,width,height)
                check(page.evaluate("""() => {
                  const m=stage.querySelector('audio,video').getBoundingClientRect();
                  const b=document.querySelector('#close').getBoundingClientRect();
                  return m.left>=0 && m.right<=innerWidth+.5 && m.bottom<=innerHeight+.5 && b.top>=0 && b.right<=innerWidth+.5;
                }"""),(name,'playback layout',width))
            page.evaluate("()=>{const m=stage.querySelector('audio,video');m.currentTime=m.duration-.18}")
            page.wait_for_function("()=>{const m=stage.querySelector('audio,video');return m.ended||m.error}")
            check(page.evaluate("!stage.querySelector('audio,video').error"),('seek',filename))
            stop(page)
            check(a.evaluate('e=>document.activeElement===e'),('media focus',filename))
            if opening>0:
                check(a.evaluate('e=>e.getBoundingClientRect().bottom>0 && e.getBoundingClientRect().top<innerHeight'),
                      ('reader returned',filename))
            print('Played',filename,flush=True)
    if not page.url.startswith('file:'):
        check(page.locator('article a[data-feature][href="/watch/"]').count()>=1,'feature ticket')
        seen.add('cinema/Fathoms%20High.mp4')
    check('journal/Screening/Three%20Notes.mp4' in seen and len(seen)==22,('media inventory',seen))


def exercise(page):
    text(page)
    lenses(page)
    projection(page)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--book',type=Path,default=BOOK)
    options=parser.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--disable-background-networking','--mute-audio','--disable-gpu'])
        try:
            test(browser,options.book,exercise)
        finally:
            browser.close()
    print('Reading copy passed',flush=True)
