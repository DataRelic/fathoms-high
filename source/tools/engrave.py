"""Engrave The Watch Call as editable MEI and as responsive vector systems.
The performance and both staves share one set of musical events. Import the
finished score back through Verovio before issuing parts or a recital copy.
"""
from base64 import b64decode
from collections import Counter
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
import sys

import mido
import verovio

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'score'))
from keepsake import NAME,OUT,strokes,note,RATE

MEI='http://www.music-encoding.org/ns/mei'
CUES={
    1:('mp','Gently rocking'),5:('mf',''),8:('p',''),
    9:('mp','Lightly'),15:('mf','rit.'),
    16:('p',''),17:('','Like a distant bell'),19:('pp','rall.'),
}
ARCS=(
    (1,1,0,2,0),(1,2,3,4,0),(1,4,5,6,5),(1,7,0,8,0),
    (1,9,0,10,3),(1,11,0,12,0),(1,12,5,14,5),(1,15,0,16,0),
    (2,17,0,18,0),(1,17,3,18,3),(1,19,0,20,0),
)
RIBBONS=((5,0,6,3,'dim'),(11,0,12,0,'dim'),(13,0,14,3,'cres'),(15,0,16,0,'dim'))
FIGURES={.5:(16,0),1:(8,0),1.5:(8,1),2:(4,0),3:(4,1),6:(2,1)}


def idof(h,b,u):
    return f'h{h}m{b}q{round(2*u)}'


def fig(length):
    duration,dots=FIGURES[length]
    attr={'dur':str(duration)}
    if dots:
        attr['dots']=str(dots)
    return attr


def divide(u,d):
    if d==6:
        yield u,d
        return
    while d>.001:
        r=min(d,3-u if u<3 else 6-u)
        piece=max(k for k in FIGURES if k<=r)
        yield u,piece
        d-=piece
        u+=piece


def pitch(key):
    letter,acc,octave=key[0],key[1:-1],key[-1]
    implied='b' if letter in 'BEA' else ''
    data={'pname':letter.lower(),'oct':octave}
    if implied!=acc:
        data['accid']={'':'n','b':'f','#':'s'}[acc]
    elif implied:
        data['accid.ges']='f'
    return data


def material(hand,bar,staff,ties):
    out=[]
    cursor=0
    for s in staff:
        if (s.hand,s.bar)!=(hand,bar):
            continue
        for u,len_ in divide(cursor,s.u-cursor):
            out.append((u,len_,ET.Element('rest',fig(len_))))
        last=''
        for k,(u,length) in enumerate(divide(s.u,s.span)):
            label=s.label+('-'+str(k) if k else '')
            params={'xml:id':label,**fig(length)}
            if len(s.keys)==1:
                mark=ET.Element('note',{**params,**pitch(s.keys[0])})
            else:
                mark=ET.Element('chord',params)
                for j,p in enumerate(s.keys):
                    ET.SubElement(mark,'note',{'xml:id':f'{label}n{j}',**pitch(p)})
            if last:
                ties.append(ET.Element('tie',{'startid':'#'+last,'endid':'#'+label}))
            last=label
            out.append((u,length,mark))
        cursor=s.u+s.span
    for u,len_ in divide(cursor,6-cursor):
        out.append((u,len_,ET.Element('rest',fig(len_))))
    return out


def beams(layer,sequence):
    j=0
    while j<len(sequence):
        t,d,mark=sequence[j]
        k=j
        while k<len(sequence):
            u,duration,symbol=sequence[k]
            if duration>=2 or symbol.tag=='rest' or u//3!=t//3:
                break
            k+=1
        if k-j<2:
            layer.append(mark)
            j+=1
        else:
            beam=ET.SubElement(layer,'beam')
            for _,_,item in sequence[j:k]:
                beam.append(item)
            j=k


def measure(bar,staff):
    attr={'n':str(bar),'xml:id':f'measure{bar}'}
    if bar==len(RATE):
        attr['right']='end'
    m=ET.Element('measure',attr)
    ties=[]
    for i in (1,2):
        stave=ET.SubElement(m,'staff',n=str(i))
        layer=ET.SubElement(stave,'layer',n='1')
        beams(layer,material(i,bar,staff,ties))
    m.extend(ties)
    def anchor(key):
        return '#'+idof(1,bar,key)
    for hand,b1,t1,b2,t2 in ARCS:
        if b1==bar:
            ET.SubElement(m,'slur',startid='#'+idof(hand,b1,t1),endid='#'+idof(hand,b2,t2),
                          curvedir='above' if hand==1 else 'below')
    for b1,t1,b2,t2,form in RIBBONS:
        if b1==bar:
            ET.SubElement(m,'hairpin',place='below',staff='1',startid=anchor(t1),form=form,vgrp='1',
                          endid='#'+idof(1,b2,t2))
    dy,remark=CUES.get(bar,('',''))
    if dy:
        ET.SubElement(m,'dynam',place='below',staff='1',vgrp='1',startid=anchor(0)).text=dy
    if remark:
        msg=ET.SubElement(m,'dir',place='above',staff='1',tstamp='1')
        ET.SubElement(msg,'rend',fontstyle='italic').text=remark
    if bar==20:
        ET.SubElement(m,'fermata',place='above',staff='1',startid=anchor(0))
    return m


def score(bars_per_line=4):
    doc=ET.Element('mei',xmlns=MEI,meiversion='5.0')
    desc=ET.SubElement(ET.SubElement(doc,'meiHead'),'fileDesc')
    title=ET.SubElement(desc,'titleStmt')
    ET.SubElement(title,'title').text=NAME
    ET.SubElement(ET.SubElement(title,'respStmt'),'persName',role='composer').text='Astra'
    ET.SubElement(desc,'pubStmt')
    root=doc
    for tag in ('music','body','mdiv','score'):
        root=ET.SubElement(root,tag)
    conf=ET.SubElement(root,'scoreDef',{'keysig':'3f','meter.count':'6','meter.unit':'8','midi.bpm':'93'})
    pair=ET.SubElement(conf,'staffGrp',symbol='brace',**{'bar.thru':'true'})
    for k,clef in enumerate([('G','2'),('F','4')],1):
        ET.SubElement(pair,'staffDef',{'n':str(k),'lines':'5','clef.shape':clef[0],'clef.line':clef[1]})
    section=ET.SubElement(root,'section')
    staff=strokes()
    for n in range(1,len(RATE)+1):
        if n>1 and (n-1)%bars_per_line==0:
            ET.SubElement(section,'sb')
        section.append(measure(n,staff))
    ET.indent(doc,space='  ')
    return ET.tostring(doc,encoding='utf-8',xml_declaration=True).decode('utf8')


def check(tk):
    mid=mido.MidiFile(file=BytesIO(b64decode(tk.renderToMIDI())))
    events=[]
    for track in mid.tracks:
        stamp=0
        live={}
        for msg in track:
            stamp+=msg.time
            if msg.type not in ('note_on','note_off'):
                continue
            if msg.type=='note_on' and msg.velocity:
                live[msg.note]=stamp
            else:
                start=live.pop(msg.note)
                events.append((msg.note,round(4*start/mid.ticks_per_beat),round(4*(stamp-start)/mid.ticks_per_beat)))
    desired=[(note(n),round(2*(s.u+(s.bar-1)*6)),round(2*s.span)) for s in strokes() for n in s.keys]
    if Counter(events)!=Counter(desired):
        raise ValueError((Counter(events)-Counter(desired),Counter(desired)-Counter(events)))
    return len(events)


def print_music(doc,width=1940,gap=9):
    tk=verovio.toolkit()
    options={'pageWidth':width,'pageHeight':6800,'scale':40,'svgViewBox':True,
             'breaks':'encoded','adjustPageHeight':True,'header':'none','footer':'none',
             'spacingBraceGroup':14,'spacingStaff':14,'spacingSystem':gap,
             'minLastJustification':0.,'dynamDist':8.36,
             'pageMarginLeft':38,'pageMarginRight':11,'pageMarginTop':18,'pageMarginBottom':18,
             'xmlIdChecksum':True,'justifyVertically':False,'systemMaxPerPage':0}
    if not tk.setOptions(options) or not tk.loadData(doc) or tk.getPageCount()!=1:
        raise ValueError(tk.getLog())
    svg=tk.renderToSVG(1)
    n=check(tk)
    print('Read back',n,'notes, including ties and the closing chord.',flush=True)
    return svg


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    xml=score()
    (OUT/(NAME+'.mei')).write_text(xml,encoding='utf-8')
    text=print_music(xml)
    (OUT/(NAME+'.svg')).write_text(text,encoding='utf-8')
    print(text[:340])
