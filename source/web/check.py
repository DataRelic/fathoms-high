"""Exercise the HTTPS edition, including native media seeking and all the music rooms."""
import argparse
import sys
from urllib.parse import parse_qs, urlsplit, urljoin

from playwright.sync_api import sync_playwright

from routes import FILM, PAGES, ROOT, YOUTUBE, site_origin
sys.path.insert(0, str(ROOT / 'source/tools'))
import camera_check
import exhibition
import pit_check
import reading_check
from exhibition import check, layout


class Live:
    """Apply the same player tests to HTTPS without permitting eval in site scripts.

    Playwright's string predicate evaluator needs eval in the document. Supply
    the test predicate directly as a function to its browser evaluation API.
    """
    def __init__(self, page):
        self.page = page

    def __getattr__(self, name):
        return getattr(self.page, name)

    def wait_for_function(self, expression, *, arg=None, timeout=20000):
        self.page.evaluate("""async ([arg,timeout,label])=>{
            const until=performance.now()+timeout;
            const condition=()=>(""" + expression + """);
            for(;;){
                const result=condition();
                if(await (typeof result==='function'?result(arg):result))return;
                if(performance.now()>=until)throw Error("Timed out waiting for "+label);
                await new Promise(requestAnimationFrame);
            }
        }""", [arg, timeout, expression])


EMBED='https://www.youtube-nocookie.com/embed/'+parse_qs(urlsplit(YOUTUBE).query)['v'][0]+'?autoplay=1&playsinline=1&rel=0'


def screening(page,route,requests):
    """Exercise the real links even when the third party is unavailable."""
    watch=route=='/watch/'
    ticket=page.locator({'/':'.poster a','/watch/':'#fh-ticket','/screening-room/':'.play'}[route])
    check(ticket.get_attribute('href')==(YOUTUBE if watch else '/watch/'),'ticket address')
    check(page.locator('#fh-youtube').get_attribute('href')==YOUTUBE,'direct link')
    # Hosting services may add their own frames. Check the film stage here and
    # keep observing every outgoing request, including embeds elsewhere on the page.
    players='#fh-stage :is(iframe,video)'
    closed=f"!document.querySelector('dialog[open],{players}')"
    check(not requests and not page.locator(players).count(),'unrequested playback')
    with page.expect_request(EMBED):
        ticket.click()
    frame=page.locator('#fh-stage iframe')
    check(frame.get_attribute('src')==EMBED and frame.is_visible() and len(requests)==1,'play gesture')
    check(requests[0].headers.get('referer')==urljoin(page.url,'/'),'frame referrer')
    for w,h in ((320,650),(390,844),(740,340),(1040,835)):
        reading_check.resize(page,w,h)
        rect=frame.bounding_box()
        check(rect['height']>=200 and rect['width']>=200 and rect['x']>=0 and
              rect['x']+rect['width']<=w+.5 and rect['y']+rect['height']<=h+.5,('frame layout',w,rect))
    if not watch:
        page.locator('#fh-close').click()
        page.wait_for_function(closed)
        check(ticket.evaluate('a=>document.activeElement===a'),'return to ticket')
        with page.expect_request(EMBED):
            ticket.press('Enter')
    page.locator('#fh-switch').click()
    page.wait_for_function("document.querySelector('#fh-stage video')?.currentTime>.1")
    movie=page.locator('#fh-stage video')
    check(not frame.count() and movie.evaluate('v=>!v.paused&&v.videoWidth===1232&&v.videoHeight===560&&Math.abs(v.duration-5104/24)<.001'),
          'Feature size or timing')
    movie.evaluate("v=>v.textTracks[0].mode='showing'")
    page.wait_for_function("document.querySelector('#fh-stage video').textTracks[0].cues?.length>0")
    check(movie.evaluate("v=>v.textTracks[0].cues.length")==len(reading_check.timeline()['Fathoms High']),'Captions')
    if not watch:
        page.keyboard.press('Escape')
        page.wait_for_function(closed)
        check(page.locator('#fh-switch').evaluate('a=>a.href')==urljoin(page.url,'/cinema/Fathoms%20High.mp4'),
              'reset playback choice')
        check(ticket.evaluate('a=>document.activeElement===a'),'return to ticket after MP4')
        if route=='/':
            page.locator('#sections a[href="#after"]').click()
            with page.expect_request(EMBED):
                page.locator('#watch').click()
            check(page.locator('dialog[open]').count()==1 and frame.is_visible(),'afterword screening')
            page.locator('#fh-close').click()
            page.wait_for_function(closed+" && !unsealed")
        print('Film ticket, embed request, captioned print and focus passed',flush=True)
        return
    for t in (169.3, 16.7, 201.1, 1.4):
        movie.evaluate('(v,t)=>v.currentTime=t', t)
        page.wait_for_function("""t=>{const v=document.querySelector('#fh-stage video');
                                return !v.seeking&&v.currentTime>t&&v.readyState>=2}""",arg=t)
        check(movie.evaluate('(v,t)=>Math.abs(v.currentTime-t)<1', t), 'Seek')
    movie.evaluate('v=>v.currentTime=v.duration-.3')
    page.wait_for_function("document.querySelector('#fh-stage video').ended")
    with page.expect_request(EMBED):
        page.locator('#fh-switch').click()
    check(frame.count()==1 and not movie.count(),'return to YouTube')
    print('Watch page, embed, captions, four random seeks and final frame passed',flush=True)


def visitor(page):
    layout(page)
    page.locator('#start').click()
    page.wait_for_function('!stopped&&!arming&&lastFrame>5&&!screenFilm.seeking')
    page.locator('#voices').click()
    page.wait_for_function('onlyVoices()')
    page.locator('#start').click()
    page.wait_for_function('stopped&&!sources.size')
    check(page.evaluate('nPages===1 && !screenFilm.error && byId("fault").hidden'), 'Visitor')
    print('One passage, separated voices and stop passed',flush=True)


SUITE = {
    'watch':layout,
    'journal':reading_check.exercise,
    'screening-room':exhibition.programme,
    'listening-notebook':exhibition.notebook,
    'piano':exhibition.recital,
    'small-steps':exhibition.step,
    'wind-chest':exhibition.play_keys,
    'bless-you':exhibition.orbit,
    'five-pages':lambda page:camera_check.exercise(page,False),
    'camera-book':camera_check.exercise,
    'a-visitor':visitor,
    'from-the-pit':pit_check.switches,
}


def inspect(browser,origin,route,exercise,review):
    errors=[]
    frames=[]
    pg=browser.new_page(viewport={'width':1040,'height':835})
    pg.set_default_timeout(20000)
    pg.on('pageerror',lambda e:errors.append(str(e)[:240]))
    pg.on('console',lambda msg:errors.append(msg.text[:255]) if msg.type=='error' else None)
    pg.on('response',lambda res:errors.append((res.status,res.url[:180])) if res.status>=400 else None)
    def observe(req):
        if req.url==EMBED and req.resource_type=='document':
            frames.append(req)
        elif urlsplit(req.url).scheme in ('http','https') and not req.url.startswith(origin+'/'):
            errors.append('Off site '+req.url[:120])
    pg.on('request',observe)
    # Do not send test plays to YouTube. A no-content response lets us verify
    # the film, captions and controls stay usable without that service.
    pg.route('https://www.youtube-nocookie.com/**',lambda r:r.fulfill(status=204))
    try:
        res=pg.goto(origin+route)
        check(res.status==200 and res.url==origin+route, (res.status,res.url))
        check(pg.locator('link[rel=canonical]').get_attribute('href')==res.url,'canonical URL')
        if review:
            check('noindex' in res.headers.get('x-robots-tag',''), 'Unmarked draft')
        check('unsafe-eval' not in res.headers['content-security-policy'], 'Script policy')
        if route in ('/','/watch/','/screening-room/'):
            screening(Live(pg),route,frames)
        else:
            check(not frames,'unrelated iframe')
        exercise(Live(pg))
        check(not errors, errors)
    finally:
        if errors:
            print('Browser errors',errors[:6],flush=True)
        pg.close()


def ranges(session, origin):
    for name in (FILM,'cinema/Music/Fathoms High.flac','cinema/Extras/Special Delivery.mp4',
                 'journal/Screening/Three Notes.mp4'):
        file=ROOT/name
        length=file.stat().st_size
        with file.open('rb') as f:
            for a in (0,length-2700,length//2):
                res=session.get(origin+'/'+name,headers={'Range':f'bytes={a}-{a+2047}'},max_redirects=0)
                check(res.status==206 and res.headers.get('content-range')==f'bytes {a}-{a+2047}/{length}',name)
                f.seek(a)
                check(res.body()==f.read(2048),'Delivery changed '+name)
                res.dispose()
    print('Twelve range reads matched the local files',flush=True)


def listen(page):
    pit_check.listen(page,ROOT/'cinema/From the Pit.html','/desk-meter.js')


def run(origin,selected,whole,review):
    check({('/' if k=='journal' else f'/{k}/') for k in SUITE}==set(PAGES.values()),'Unexercised routes')
    failures=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--disable-background-networking','--mute-audio','--disable-gpu'])
        try:
            if not selected or 'watch' in selected:
                api=pw.request.new_context()
                try:
                    ranges(api,origin)
                finally:
                    api.dispose()
            for key,test in SUITE.items():
                if selected and key not in selected:
                    continue
                route='/' if key=='journal' else f'/{key}/'
                print('Checking',route,flush=True)
                try:
                    inspect(browser,origin,route,test,review)
                except Exception as exc:
                    print('FAILED',key,repr(exc)[:900],flush=True)
                    failures.append((key,exc))
            if whole:
                inspect(browser,origin,'/from-the-pit/',listen,review)
        finally:
            browser.close()
    if failures:
        raise RuntimeError('Failed: '+', '.join(k for k,_ in failures)) from failures[0][1]
    print('Passed',len(selected or SUITE),'live rooms',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('origin',type=site_origin)
    p.add_argument('--review',action='store_true',help='Check the noindex header on a review build')
    p.add_argument('rooms',nargs='*')
    p.add_argument('--listen',action='store_true',help='Compare the full streamed orchestral mix with the FLAC album')
    args=p.parse_args()
    if args.listen and not args.review:
        p.error('Build and test with --review to enable the full audio capture')
    if set(args.rooms)-set(SUITE):
        p.error('Unknown rooms. Choose from '+', '.join(SUITE))
    run(args.origin,args.rooms,args.listen,args.review)
