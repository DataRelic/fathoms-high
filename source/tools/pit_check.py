"""Verify the desk at file: URLs with the network and monitor audio disabled.

With --listen the real-time playback travels the whole length of the picture.
An AudioWorklet taps the actual stereo sum in the offline browser. Compare it
against the album, with the constant master trim removed, including every join.
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
import json

import numpy as np
import soundfile as sf
from playwright.sync_api import sync_playwright
from exhibition import HOUSE,FEATURE,check,test,layout


def switches(pg):
    layout(pg)
    pg.wait_for_function('screenFilm.readyState>=2')
    check(pg.evaluate('nPages===15 && nParts===11 && strips.length===11 && unused() && !screenFilm.error'),'session')
    check(pg.evaluate('events.flat().length===3072 && session.fps===24 && session.frames===5104'),'conductor')
    for width in (320,390,750,1060,1630):
        pg.set_viewport_size({'width':width,'height':816})
        check(pg.evaluate("""[...document.querySelectorAll('.channel')].every(s=>s.offsetWidth>=s.scrollWidth) &&
               innerWidth>=document.body.scrollWidth"""),('labels',width))
    pg.set_viewport_size({'width':1196,'height':945})
    pg.locator('#jump').select_option('2')
    pg.locator('#start').click()
    pg.wait_for_function('!arming && !stopped && shown===2 && lastFrame>pages[2].start+5')
    pg.locator('#voices').click()
    pg.wait_for_function('onlyVoices() && mixer.slice(3).every(g=>g.gain.value===0)')
    pg.locator('.mute').nth(0).click()
    pg.wait_for_function("!audible(0) && !solo.has(0) && mute.has(0) && audible(1)")
    pg.locator('.solo').nth(3).click()
    pg.wait_for_function("audible(1) && audible(3) && mixer[3].gain.value>0")
    pg.locator('#all').click()
    pg.wait_for_function("unused() && mixer.every(g=>g.gain.value>0)")
    pg.locator('#loop').click()
    pg.evaluate("seek(pages[2].end-10,true)")
    pg.wait_for_function("clock && repeat && !arming && shown===2 && lastFrame>=pages[2].start && lastFrame<pages[2].start+32")
    pg.locator('#loop').click()
    pg.evaluate("seek(pages[2].end-10,true)")
    pg.wait_for_function("clock && !repeat && !arming && shown===3 && lastFrame>=pages[3].start+7 && !screenFilm.seeking")
    check(pg.evaluate("Math.abs(screenFilm.currentTime*fps-playhead()/spf)<3"),'film clock')
    pg.locator('#start').click()
    pg.wait_for_function('stopped && screenFilm.paused && !sources.size')
    pg.locator('#next').click()
    pg.wait_for_function('shown===4 && mark===pages[4].start*spf')
    pg.locator('#prev').click()
    pg.wait_for_function('shown===3 && mark===pages[3].start*spf')
    pg.locator('#detail').press('End')
    check(pg.evaluate('detail.valueAsNumber===pages[3].end-1 && stopped'),'end of passage')
    for id,frac in [('detail',.43),('song',.33)]:
        box=pg.locator('#'+id).bounding_box()
        y=box['y']+.52*box['height']
        pg.mouse.move(box['x']+.66*box['width'],y)
        pg.mouse.down()
        pg.mouse.move(box['x']+frac*box['width'],y,steps=6)
        pg.mouse.up()
        check(pg.evaluate('(id)=>Math.abs((byId(id).valueAsNumber-byId(id).min)/(byId(id).max-byId(id).min)-'+str(frac)+')<.01',id),('drag',id))
    pg.locator('#top').click()
    check(pg.evaluate('mark===0 && shown===0 && stopped'),'rewind')
    pg.evaluate('seek(frames-13,true)')
    pg.wait_for_function('stopped && mark>=length-128 && lastFrame>=frames-1 && !sources.size')
    pg.locator('#start').click()
    pg.wait_for_function('!stopped && lastFrame<30 && lastFrame>3 && shown===0')
    pg.locator('#start').click()
    pg.wait_for_function('stopped && screenFilm.paused && !sources.size')
    check(pg.evaluate('byId("lost").hidden && byId("fault").hidden'),'media status')
    print('Desk layout, 22 switches, seek, loop, join, picture clock, pause and replay passed',flush=True)


TAP=r"""
async () => {
  await prepare();
  await context.audioWorklet.addModule(@@METER@@);
  window.record=new Float32Array(length*2);
  window.take={frames:0,end:0,jumps:[],pages:new Set(),deviation:[],nodes:0};
  window.mic=new AudioWorkletNode(context,'pit',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2]});
  window.mic.port.onmessage=event=>{
    const [stamp,l,r]=event.data;
    if(!window.originSample&&clock)window.originSample=Math.round(clock.zero*sr);
    if(window.originSample===undefined)return;
    const f=stamp-originSample;
    if(f+l.length<=0||f>=length)return;
    const a=Math.max(-f,0),b=Math.min(l.length,length-f);
    if(f+a!==take.end)take.jumps.push([take.end,f+a]);
    for(let k=a;k<b;k++){record[(f+k)*2]=l[k];record[(f+k)*2+1]=r[k]}
    take.frames+=b-a;
    take.end=f+b;
  };
  master.connect(mic);mic.connect(context.destination);
  function readClock(){
    if(clock){
      take.pages.add(shown);
      const f=playhead()/spf;
      if(f>10&&f<frames-3)take.deviation.push(Math.abs(f-screenFilm.currentTime*fps));
      take.nodes=Math.max(take.nodes,buffers.size);
    }
    if(!stopped)requestAnimationFrame(readClock);
  }
  await start();readClock();
}"""


def listen(pg,path,meter=None):
    pg.set_default_timeout(15000)
    pg.wait_for_function("screenFilm.readyState>=2 && !screenFilm.error")
    # The desk itself stays muted by the surrounding test browser.
    pg.locator('#voices').click()
    pg.locator('#all').click()
    if meter is None:
        source=Path(__file__).with_name('desk-meter.js').read_text(encoding='utf8')
        meter='data:text/javascript,'+quote(source)
    pg.evaluate(TAP.replace('@@METER@@',json.dumps(meter)))
    pg.wait_for_function('!!clock && !arming && !stopped')
    for j in range(pg.evaluate('nPages')):
        pg.wait_for_function('j=>take.pages.has(j) || stopped',arg=j,timeout=32000)
        check(pg.evaluate('byId("fault").hidden && !stopped'),('playback',j))
        print('Listening',j+1,pg.evaluate('segment().name'),flush=True)
    pg.wait_for_function('stopped && take.frames>=length-256',timeout=35000)
    samples,joins,rows,stamps,trim,vis=pg.evaluate(
        '[take.frames,take.jumps,take.nodes,take.deviation,session.trim,Array.from(take.pages)]')
    d=np.percentile(stamps,[50,95,99,100])
    print('Sample frames',samples,'jumps',len(joins),joins[:6],'resident passages',rows,'picture error in frames',d,flush=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        dest=Path(tmp)/'desk.f32'
        with pg.expect_download() as capture:
            pg.evaluate("""()=>{
              const a=document.createElement('a');
              a.href=URL.createObjectURL(new Blob([record.buffer],{type:'application/octet-stream'}));
              a.download='desk.f32';a.click()
            }""")
        capture.value.save_as(dest)
        tape=np.fromfile(dest,dtype='<f4').reshape(-1,2)
    master,sr=sf.read(path.parent/'Music'/(FEATURE+'.flac'),dtype='float32')
    check(sr==48000 and tape.shape==master.shape and samples==len(tape),'capture length')
    tape*=10**(-trim/20.)
    residue=tape-master
    snr=10*np.log10(np.sum(master**2,dtype=np.float64)/np.sum(residue**2,dtype=np.float64))
    print('Desk versus album',round(snr,2),'dB, max error',np.abs(residue).max(),flush=True)
    check(not joins and rows<=2 and vis==list(range(15)) and d[1]<1.8,'continuity')
    check(snr>73. and np.abs(residue).max()<.0003,'realtime mix')


def run(root,whole):
    path=root/'From the Pit.html'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--disable-background-networking','--mute-audio','--disable-gpu'])
        try:
            test(browser,path,switches)
            if whole:
                test(browser,path,lambda pg:listen(pg,path))
        finally:
            browser.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=HOUSE)
    p.add_argument('--listen',action='store_true')
    opt=p.parse_args()
    run(opt.root.resolve(),opt.listen)
