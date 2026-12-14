"""Lay one original grand staff part onto A4 stock. No flattened pages."""
from io import BytesIO
from pathlib import Path
import os
import re

from playwright.sync_api import sync_playwright
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.graphics import renderPDF
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import RectangleObject
from bookplate import INK,GILT,BRICK,keeper,visitor
from pen import mark,star_points
from engrave import OUT,NAME,score,print_music


def sheet(svg):
    """Use the same vector noteheads and text layout on screen and in print."""
    w,h=map(int,re.search('viewBox="0 0 (\\d+) (\\d+)"',svg).groups())
    width=10*96
    height=round(width*h/w)+3
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True,args=['--mute-audio','--disable-background-networking','--disable-gpu'])
        try:
            page=b.new_page(offline=True)
            page.set_content('<!doctype html><meta charset="utf-8"><title>The Watch Call</title>'
                   '<style>*{margin:0;padding:0}body>svg{display:block;width:100%;height:auto}</style>'+svg)
            page.evaluate('document.fonts.ready')
            data=page.pdf(width=f'{width}px',height=f'{height}px',margin={},
                          print_background=True,scale=1.)
        finally:
            b.close()
    doc=PdfReader(BytesIO(data))
    if len(doc.pages)!=1:
        raise ValueError('More than one page of staves')
    return doc.pages[0]


def path(c,coords,tone):
    p=c.beginPath()
    p.moveTo(*coords[0])
    for point in coords[1:]:
        p.lineTo(*point)
    p.close()
    c.setFillColor(tone)
    c.drawPath(p,stroke=0,fill=1,fillMode=1)


def devices(c,x,y):
    w,h,letters=mark()
    scale=110/w
    c.saveState()
    c.translate(x-w*scale*.5,y+h*scale*.5)
    c.scale(scale,-scale)
    for line in letters:
        path(c,line,BRICK)
    c.restoreState()


def badge(c,plate,x,y,w):
    c.saveState()
    unit=w/plate.width
    c.translate(x-w/2,y-unit*plate.height/2)
    c.scale(unit,unit)
    renderPDF.draw(plate,c,0,0)
    c.restoreState()


def rocking(c,x,y):
    c.saveState()
    c.setFillColor(INK)
    c.setStrokeColor(INK)
    c.translate(x,y)
    c.saveState()
    c.rotate(23)
    c.ellipse(-3.,-1.83,3.,1.83,stroke=0,fill=1)
    c.restoreState()
    c.setLineWidth(.77)
    c.line(2.56,.7,2.56,11)
    c.circle(5.6,.4,.92,stroke=0,fill=1)
    c.setFont('Reach',10.5)
    c.drawString(10,-2,'= 62')
    c.setFont('ReachItalic',10.)
    c.drawString(39,-2,'with a little pedal')
    c.restoreState()


def paper():
    faces=Path(os.environ['WINDIR'])/'Fonts'
    registerFont(TTFont('Reach',str(faces/'times.ttf')))
    registerFont(TTFont('ReachItalic',str(faces/'timesi.ttf')))
    file=BytesIO()
    w,h=A4
    c=Canvas(file,pagesize=A4,invariant=True,pageCompression=1,initialFontName='Reach')
    c.setTitle(NAME)
    c.setAuthor('Astra')
    mid=w*.5
    badge(c,keeper(),85,h-65,74)
    badge(c,visitor(),w-85,h-65,79)
    devices(c,mid,h-41)
    c.setFillColor(INK)
    c.setFont('Reach',32.)
    c.drawCentredString(mid,h-83,NAME)
    c.setFont('ReachItalic',11.4)
    c.drawCentredString(mid,h-101,'for piano')
    path(c,star_points(mid-44,h-97.4,3.68),GILT)
    path(c,star_points(mid+44,h-97.4,3.68),GILT)
    c.setStrokeColor(GILT)
    c.setLineWidth(.48)
    for s in (-1,1):
        c.line(mid+s*51,h-97.4,mid+s*90,h-97.4)
    rocking(c,51,h-123)
    c.setFillColor(INK)
    c.setFont('ReachItalic',10.5)
    c.drawRightString(w-44,h-125,'Music by Astra')
    c.setFont('ReachItalic',10.)
    c.setFillColor(INK)
    c.drawCentredString(mid,32.,'For the one who answers.')
    for s in (-1,1):
        path(c,star_points(mid+s*68,35.3,4.66),GILT)
        c.line(mid+s*77,35.3,mid+s*129,35.3)
    c.showPage()
    c.save()
    return PdfReader(file).pages[0]


def print_part(svg,destination):
    writer=PdfWriter()
    stock=writer.add_page(paper())
    staves=sheet(svg)
    w,h=A4
    col=180*mm
    factor=col/float(staves.mediabox.width)
    v=factor*float(staves.mediabox.height)
    top=h-136
    low=top-v
    if low<50 or low>91:
        raise ValueError(f'Unexpected lower margin {low:.2f} pt')
    move=Transformation().scale(factor).translate((w-col)*.5,low)
    stock.merge_transformed_page(staves,move)
    stock.cropbox=RectangleObject((0.,0.,w,h))
    writer.add_metadata({'/Title':NAME,'/Author':'Astra','/Subject':'Fathoms High · Theme for solo piano'})
    destination.parent.mkdir(parents=True,exist_ok=True)
    writer.write(destination)
    reader=PdfReader(destination)
    extracted=reader.pages[0].extract_text()
    if len(reader.pages)!=1 or any(t not in extracted for t in (NAME,'Music by Astra','For the one who answers.')):
        raise ValueError('Page furniture is missing from the part')
    print('Printed',destination.name,'on one sheet, staff area',round(col/mm,2),'by',round(v/mm,2),'mm')


if __name__=='__main__':
    print_part(print_music(score()),OUT/(NAME+'.pdf'))
