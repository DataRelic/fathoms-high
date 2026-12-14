"""Exercise the camera book on disk. No network, media server or user settings."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from exhibition import check,layout,test,available
from contactbook import HERO,ROOT


def exercise(pg,complete=True):
    layout(pg)
    count=pg.evaluate('frames.length')
    pocket=pg.evaluate('pocket')
    if pocket:
        check(pg.evaluate('frames.map(f=>f.no)')==['02','04','10','13','23'],'Sampler pages')
    elif complete:
        check(count==len(HERO),'Shot count')
    for serial in range(count):
        pg.wait_for_function("""() => document.querySelector('#print').naturalWidth===(pocket?968:1232) &&
            document.querySelector('#under').naturalWidth===(pocket?968:1232)""")
        current=pg.evaluate("""() => {
            const n=strip.querySelector('[aria-current=true]');
            const view=n.getBoundingClientRect();
            return [row.name,row.frame,row.note,view.left,view.right,innerWidth,
                    [...document.querySelectorAll('aside a[href]:not([hidden])')].filter(a=>a.getClientRects().length).map(a=>a.href)];
        }""")
        name,f,note,left,right,w,links=current
        check(HERO[name]==f and note.strip(),(name,f,note))
        check(left>=0 and right<=w+1,('current still off screen',current))
        for link in links:
            check(available(pg,link),('missing link',link))
        for i,tag in enumerate(('set','sky','print','model')):
            pg.keyboard.press('2341'[i])
            pg.wait_for_function('tag=>glass.dataset.mode===tag',arg=tag)
            if tag!='print':
                pg.evaluate("document.querySelector('#under').decode()")
                if pocket:
                    check(pg.evaluate("document.querySelector('#under').src===new URL(row.stills[base],document.baseURI).href"),(tag,name))
                else:
                    check(pg.evaluate("document.querySelector('#under').src").endswith(f'{f:06}-{tag}.webp'),(tag,name))
        pg.keyboard.press('ArrowRight')
        if serial==len([name for name in HERO if int(name[:2])<90])-1 and complete:
            pg.locator('[data-reel="1"]').click()
    print('Inspected',count,'shots with four layers, notes, source and still links',flush=True)
    pg.locator('#wipe').focus()
    pg.keyboard.press('End')
    pg.keyboard.press('ArrowLeft')
    check(pg.evaluate('wipe.valueAsNumber')==999,'slider key')
    pg.keyboard.press('Home')
    check(pg.evaluate('wipe.valueAsNumber')==0,'slider home')
    box=pg.locator('#glass').bounding_box()
    pg.mouse.move(box['x']+.16*box['width'],box['y']+.5*box['height'])
    pg.mouse.down()
    pg.mouse.move(box['x']+.714*box['width'],box['y']+.5*box['height'],steps=8)
    pg.mouse.up()
    check(abs(pg.evaluate('wipe.valueAsNumber')-714)<3,'Drag')
    pg.keyboard.press('i')
    pg.wait_for_function('index.open')
    if pocket:
        pg.locator('#contents [data-shot="02"]').click()
        for serial in range(count):
            pg.locator('#play').click()
            pg.wait_for_function("movie && !screening.hidden && movie.currentTime>.11")
            check(pg.evaluate("Math.abs(movie.duration-(row.end-row.first)/24)<.015"),'Sample duration')
            pg.evaluate("movie.currentTime=movie.duration-.14")
            pg.wait_for_function("movie&&!movie.seeking&&movie.currentTime<.46")
            pg.keyboard.press('ArrowRight')
            check(pg.evaluate('!movie && screening.hidden'),'Sampler stop')
        print('Five pages, five loops, wipe, index and mouse passed',flush=True)
        return
    pg.locator('#contents [data-shot="92"]').click()
    pg.wait_for_function("row.no==='92' && !index.open")
    pg.locator('#mute').click()
    pg.locator('#play').click()
    pg.wait_for_function("movie && movie.muted && !screening.hidden && movie.currentTime > row.start+.05")
    pg.keyboard.press('m')
    pg.wait_for_function("!movie.muted && movie.volume>.1")
    pg.evaluate("movie.currentTime=row.stop-.11")
    pg.wait_for_function("!movie.seeking && movie.currentTime<row.start+.65 && movie.currentTime>=row.start")
    pg.keyboard.press('Escape')
    check(pg.evaluate('!movie && screening.hidden'),'Escape')
    if complete:
        pg.locator('[data-reel="0"]').click()
        for n in ('34','51','01'):
            pg.locator('#browse').click()
            pg.locator('#contents [data-shot="'+n+'"]').click()
            pg.keyboard.press('p')
            pg.wait_for_function("movie && !screening.hidden && movie.currentTime>row.start+.04")
            pg.evaluate("movie.currentTime=row.stop-.115")
            pg.wait_for_function('!movie.seeking && movie.currentTime<row.start+.31 && movie.currentTime>=row.start')
            pg.keyboard.press('ArrowLeft')
            check(pg.evaluate('!movie && screening.hidden'),'changing page while playing')
    print('Image wipe, index, keyboard, volume, shot boundaries and pause passed',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--book',type=Path,default=ROOT/'scenes/Camera Book.html')
    p.add_argument('--proof',action='store_true')
    opts=p.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--disable-background-networking','--mute-audio','--disable-gpu'])
        try:
            test(browser,opts.book,lambda pg:exercise(pg,not opts.proof))
        finally:
            browser.close()
