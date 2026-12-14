"""Exercise the screening room as a local file, offline, in a muted headless player.
Also checks the Web Audio banks, camera, switching and looping in the music rooms.
Run with the production venv and the Playwright Chromium runtime.
"""
import argparse
from pathlib import Path
from urllib.parse import urlparse,unquote,urljoin

from playwright.sync_api import sync_playwright
from programme import FILE,HOUSE,ROOM,SHORTS,FEATURE
from captions import timeline


def check(condition,detail):
    if not condition:
        raise ValueError(detail)


def media_url(page,href):
    target=urljoin(page.url,href)
    original=urlparse(page.url)
    url=urlparse(target)
    check((url.scheme,url.netloc)==(original.scheme,original.netloc),('unexpected media origin',target))
    return target


def available(page,href):
    target=media_url(page,href)
    if target.startswith('file:'):
        return Path.from_uri(target).is_file()
    return page.request.head(target,max_redirects=0).ok


def notebook(page):
    layout(page)
    page.locator('#play').click()
    page.wait_for_function('voice && running && position()>.10')
    check(page.evaluate("""async()=> (await buffers).every((b,i)=>
        b.numberOfChannels===2 && Math.abs(b.duration-parts[i].seconds)<1/48000 &&
        b.getChannelData(0).some(x=>Math.abs(x)>.01))"""),'sketch tapes')
    page.evaluate('seek(parts[0].lead+19.3*parts[0].q)')
    page.wait_for_function("voice && lit && needle.style.display==='block'")
    for i in [1,2,0]:
        diff=page.evaluate("""async i=>{
            const start=(position()-parts[pick].lead)/parts[pick].q;
            rows[i].click();
            await buffers;
            await new Promise(done=>requestAnimationFrame(done));
            return [(mark-parts[pick].lead)/parts[pick].q-start,pick,voice?.buffer?.duration];
        }""",i)
        check(abs(diff[0])<.05 and diff[1]==i and diff[2]>10,('playhead drift',diff))
    page.locator('#duet').click()
    page.wait_for_function("pick===3 && voice && position()>.1 && $('words').textContent.includes('Lighthouse')")
    page.evaluate('seek(3.5)')
    page.wait_for_function("voice && $('words').textContent.includes('Purl')")
    page.locator('#cycle').click()
    page.evaluate('seek(21.84)')
    page.wait_for_function("voice && cycle && running && position()<1")
    page.locator('#play').click()
    page.wait_for_function('!voice && !running')
    page.locator('#rewind').click()
    check(page.evaluate('!voice && mark===0 && !running && !document.querySelector("#status").textContent'),
          'recording pause and rewind')
    print('Three ways to ask    four tapes, musical position, voice changes, loop and pause',flush=True)


def layout(page):
    for w,h in ((320,667),(390,844),(740,340),(1130,760),(1680,945)):
        page.set_viewport_size({'width':w,'height':h})
        page.evaluate('document.fonts.ready')
        spill=page.evaluate('document.documentElement.scrollWidth - innerWidth')
        check(spill<=1,('overflow',w,spill))
        collisions=page.evaluate("""() => {
            const keys=[...document.querySelectorAll('button,a,input')]
              .map(el=>el.getBoundingClientRect()).filter(b=>b.width>0 && b.height>0);
            const trouble=[];
            for(let i=0; i<keys.length; i++){
                const a=keys[i];
                for(let j=i+1; j<keys.length; j++){
                    const b=keys[j];
                    if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
                       Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)
                          trouble.push([i,j]);
                }
            }
            return trouble;
        }""")
        check(not collisions,('overlapping controls',w,collisions))
    page.set_viewport_size({'width':1040,'height':835})


def step(page):
    layout(page)
    page.locator('#toggle').click()
    page.wait_for_function('voice!==null && movie.currentTime>.075')
    check(page.evaluate("""bank.numberOfChannels===6 &&
        Math.abs(bank.duration-movie.duration)<1/48 &&
        sound.state==='running' && faders.length===3 &&
        marks.length===cue.hits.length && marks.length>0"""),'footstep player audio')
    for mode in (2,1,0):
        page.keyboard.press(str(mode+1))
        page.wait_for_function("""i=>active===i &&
            faders.every((f,j)=>Math.abs(f.gain.value-(i===j?1:0))<.02) &&
            modes.every((b,j)=>b.getAttribute('aria-pressed')===String(i===j))""",arg=mode)
    page.locator('#toggle').click()
    page.wait_for_function('movie.paused && !voice')
    page.locator('#seek').focus()
    page.keyboard.press('End')
    page.keyboard.press('ArrowLeft')
    page.wait_for_function('!movie.seeking && movie.currentTime > .95*movie.duration')
    page.locator('#repeat').click()
    page.locator('#toggle').click()
    page.wait_for_function('voice && !movie.paused && movie.currentTime < movie.duration/2')
    page.locator('#toggle').click()
    page.wait_for_function('movie.paused && !voice')
    check(not page.locator('#warning').text_content(),'Small Steps playback warning')
    print('Small Steps   6 channels, 3 faders, keyboard, seek, repeat and pause',flush=True)


def play_keys(page):
    layout(page)
    check(page.locator('#console button').count()==16,'keys')
    check(page.locator('#phrase button').count()==24,'pins')
    letters=page.locator('#console button').evaluate_all(
        "keys=>keys.map(k=>k.getAttribute('aria-keyshortcuts'))")
    page.locator('#console button').first.click()
    for letter in letters:
        page.keyboard.press(letter.lower())
    page.locator('#phrase button').last.click()
    page.wait_for_function("buffers.size===16 && context.state==='running'")
    check(page.evaluate("""[...buffers.values()].every(b=>
       b.numberOfChannels===2 && b.duration>.1 &&
       b.getChannelData(0).some(x=>Math.abs(x)>.01) &&
       b.getChannelData(1).some(x=>Math.abs(x)>.01))"""),'wind chest bank')
    page.evaluate("video.play()")
    page.wait_for_function("video.currentTime>.125 && !video.paused && anim")
    page.evaluate("video.pause()")
    check(not page.locator('#warning').text_content(),'The Wind Chest playback warning')
    print('Wind Chest    24 pins, 16 stereo keys and playing picture',flush=True)


def orbit(page):
    layout(page)
    page.wait_for_function('Number(viewport.dataset.view)===index')
    page.keyboard.press('Home')
    page.wait_for_function("viewport.dataset.view==='0'")
    page.keyboard.press('ArrowRight')
    page.wait_for_function("viewport.dataset.view==='1'")
    page.keyboard.press('End')
    page.wait_for_function("Number(viewport.dataset.view)===max")
    box=page.locator('canvas').bounding_box()
    x,y=box['x']+box['width']*.918,box['y']+box['height']*.46
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(box['x']+box['width']*.04,y,steps=24)
    page.mouse.up()
    page.wait_for_function("!pointer && index===0 && mixer.state==='running'")
    page.locator('#sound').click()
    page.wait_for_function('!enabled && output.gain.value<.01')
    page.locator('#sound').click()
    page.wait_for_function('enabled && output.gain.value>.99')
    page.locator('#play').click()
    page.wait_for_function('index===max && tones.size===17')
    page.wait_for_function('motion===null && index===0 && viewport.dataset.view==="0"')
    check(page.evaluate('bitmap.size<=15 && [...tones.values()].every(b=>b.numberOfChannels===2)'),
          'camera cache or harp bank')
    check(not page.locator('#warning').text_content(),'camera warning')
    print('Bless You!   ',page.evaluate('max+1'),'views, 17 notes, drag, keyboard, audio and orbit',flush=True)


def recital(page):
    import numpy as np
    from io import BytesIO
    import mido
    from pypdf import PdfReader
    from base64 import b64decode
    layout(page)
    for width,count in ((375,10),(812,5)):
        page.set_viewport_size({'width':width,'height':673})
        page.wait_for_function('n=>verse.querySelectorAll(".system").length===n',arg=count)
        check(page.evaluate("""measures.length===20 && notes.length===167 &&
            notes.every(k=>k.glyphs.length && k.glyphs.every(g=>g.getBoundingClientRect().height>0))"""),
            'missing note in a staff')
    page.locator('#start').click()
    page.wait_for_function('pair.length===2 && !music.paused && sound.state==="running"')
    page.evaluate("""() => {
        window.meters=pair.map(p=>{
            const a=sound.createAnalyser();a.fftSize=8192;p.connect(a);return a;
        });
        window.windowed=()=>meters.map(a=>{
            const buffer=new Float32Array(a.fftSize);a.getFloatTimeDomainData(buffer);
            return [...buffer];
        });
    }""")
    pitches=[]
    for rate in ('1','0.6'):
        page.locator('#rate').select_option(rate)
        page.evaluate('music.currentTime=.58')
        page.wait_for_function('!music.paused && !music.seeking && now===1 && music.currentTime>=.985')
        check(page.evaluate('music.preservesPitch && document.querySelectorAll("g.live").length>=2'),
              'keyboard or playback sync')
        u,v=np.array(page.evaluate('windowed()'))
        check(min(np.std(u),np.std(v))>.002 and np.corrcoef(u,v)[0,1]<.86,'hand separation')
        size=48000
        peak=np.abs(np.fft.rfft(u*np.hanning(len(u)),size))
        measured=370+int(peak[370:417].argmax())
        check(387<=measured<=397 and peak[measured]>.22*peak.max(),('G4',rate,measured))
        pitches.append(measured)
    for chosen in ('right','left','both'):
        page.locator('#hand').select_option(chosen)
        page.wait_for_function("""() => gain.every((a,i)=>
             Math.abs(a.gain.value-(hand.value==='both'||hand.value===(i?'left':'right')?1:0))<.01)""")
        check(page.evaluate('verse.querySelectorAll(".staff.resting").length')==(0 if chosen=='both' else 20),
              ('isolated hand',chosen))
    page.locator('#start').click()
    page.wait_for_function('music.paused')
    bar=page.locator('#measure17')
    bar.focus()
    page.keyboard.press('Enter')
    page.wait_for_function('now===17 && !music.paused && !music.seeking && music.currentTime>tune.bars[16]+.2')
    page.locator('#home').click()
    page.wait_for_function('now===1 && !music.seeking && music.currentTime<1')
    page.evaluate('music.currentTime=music.duration-.21')
    page.wait_for_function('music.ended && now===20')
    def attachment(link):
        value=link.get_attribute('href')
        if value.startswith('data:'):
            return b64decode(value.partition(',')[2])
        return page.request.get(media_url(page,value),max_redirects=0,fail_on_status_code=True).body()
    pdf,midi=map(attachment,page.locator('.links a').all())
    check(len(PdfReader(BytesIO(pdf)).pages)==1,'missing piano sheet')
    check(sum(m.type=='note_on' and m.velocity>0 for t in mido.MidiFile(file=BytesIO(midi)).tracks for m in t)
          ==168,'missing piano notes')
    print('The Watch Call  20 bars, 168 attacks, pitches at full and 60%',pitches,'Hz, PDF, MIDI',flush=True)


def programme(page):
    layout(page)
    expected=[FEATURE,*(s.title for s in SHORTS),*(e.title+' · Score' for e in ROOM if e.audio)]
    if not page.url.startswith('file:'):
        check(page.locator('.play[data-feature][href="/watch/"]').count()==1,'feature ticket')
        expected.remove(FEATURE)
    cables=page.locator('[data-screen]')
    names=cables.evaluate_all('list=>list.map(a=>a.dataset.screen)')
    check(sorted(names)==sorted(expected),('programme titles',names))
    for link in page.locator('a[href]').all():
        dest=urlparse(link.get_attribute('href'))
        if not dest.path:
            continue
        if page.url.startswith('file:'):
            root=Path.from_uri(page.url).resolve().parent
            p=(root/unquote(dest.path)).resolve()
            check(not dest.scheme and p.is_relative_to(root) and p.is_file(),p)
        elif link.get_attribute('id')!='fh-youtube':
            check(available(page,link.get_attribute('href')),dest.path)
    cc=False
    cues=timeline()
    for i,name in enumerate(names):
        src=cables.nth(i)
        is_video=name in cues
        target='video' if is_video else 'audio'
        src.click()
        page.wait_for_function("""() => {
          const m=document.querySelector('dialog[open] video,dialog[open] audio');
          return m && !m.paused && m.currentTime>.05 && !m.error && isFinite(m.duration);
        }""")
        check(page.locator('dialog '+target).count()==1,('media',name))
        check(page.locator('#playing').text_content()==name,('label',name))
        check(page.locator('#open').get_attribute('href') and page.evaluate(
            "current.src===document.querySelector('#open').href"),'direct link')
        check(page.locator('#cc').is_visible()==is_video,('caption control',name))
        if is_video:
            n=page.evaluate('playingTrack.cues.length')
            check(n==len(cues[name]) and n>0,('captions',name,n))
            check(page.evaluate("playingTrack.mode==='showing'")==cc,'caption preference')
            if not cc:
                page.locator('#cc').click()
                cc=True
            page.wait_for_function("playingTrack.mode==='showing'")
            page.evaluate("current.currentTime=playingTrack.cues[0].startTime+.07")
            page.wait_for_function('!current.seeking && playingTrack.activeCues.length>0')
            check(page.evaluate("current.videoWidth===1232 && current.videoHeight===560"),name)
        else:
            for fraction in (.68,.12):
                page.evaluate('fraction=>current.currentTime=current.duration*fraction',fraction)
                page.wait_for_function('!current.seeking && current.readyState>=2 || current.error')
                check(page.evaluate('f=>!current.error && Math.abs(current.currentTime-current.duration*f)<.6',fraction),
                      ('album seek',name,fraction))
        for dims in ((375,667),(740,320),(1040,835)):
            page.set_viewport_size(dict(zip(('width','height'),dims)))
            check(page.evaluate("""() => {
                const r=current.getBoundingClientRect();
                const k=document.querySelector('#close').getBoundingClientRect();
                return r.x>=-1 && r.y>=-1 && r.right<=innerWidth+1 && r.bottom<=innerHeight+1 &&
                       k.x>=0 && k.right<=innerWidth+1 && k.bottom<=innerHeight+1;
            }"""),('player layout',name,dims))
        page.evaluate('current.currentTime=current.duration-.18')
        page.wait_for_function('current.ended || current.error')
        check(page.evaluate('current.ended && !current.error'),(name,page.evaluate('current.error?.message')))
        if i%2:
            page.locator('#close').click()
        else:
            page.keyboard.press('Escape')
        page.wait_for_function("!document.querySelector('dialog[open],video,audio')")
        check(src.evaluate('a=>document.activeElement===a'),('return focus',name))
        print(name,'plays and seeks to the end',flush=True)


def test(browser,path,exercise):
    errors=[]
    pg=browser.new_page(offline=True,viewport={'width':1040,'height':835})
    pg.set_default_timeout(6500)
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.on('console',lambda e:errors.append(e.text[:265]) if e.type=='error' else None)
    pg.on('request',lambda r:errors.append(r.url[:185]) if r.url.startswith(('http:','https:')) else None)
    try:
        pg.goto(path.resolve().as_uri())
        exercise(pg)
    finally:
        pg.close()
        check(not errors,errors)


def run(parts,root=HOUSE):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--disable-background-networking','--mute-audio','--disable-gpu'])
        try:
            if 'sketches' in parts:
                test(browser,root.parent/'journal/Three ways to ask.html',notebook)
            if 'workshops' in parts:
                test(browser,root/'Extras/Small Steps.html',step)
                test(browser,root/'Extras/The Wind Chest.html',play_keys)
                test(browser,root/'Extras/Bless You!.html',orbit)
                test(browser,root/'Extras/The Watch Call.html',recital)
            if 'programme' in parts:
                test(browser,root/FILE,programme)
        finally:
            browser.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('part',nargs='?',choices=('workshops','programme','sketches'))
    p.add_argument('--root',type=Path,default=HOUSE)
    args=p.parse_args()
    run([args.part] if args.part else ['programme','workshops','sketches'],args.root)
