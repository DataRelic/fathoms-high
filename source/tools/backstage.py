"""The shared entrance to the music room. Each instrument also runs on its own."""
from pathlib import Path
from urllib.parse import quote

from programme import FILE,HOUSE


STYLE="""
:root{color-scheme:dark;--foreground:#fff3cf;--background:#081321;--border:#a9b8bb70;--secondary:#203245;
 --ring:#9ceef1;--gold:#ffd583;--font-sans:"Segoe UI",system-ui,sans-serif;--radius:5px;background:var(--background)}
*{box-sizing:border-box}
body{margin:0;color:var(--foreground);font:1rem/1.48 var(--font-sans)}
main{max-width:1120px;margin:auto}
main>header{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 1px 16px}
main>header h1{color:var(--foreground);font:normal clamp(1.15rem,3.12vw,1.62rem)/1.28 Georgia,serif;margin:0}
main>header a{display:inline-flex;align-items:center;gap:7px;text-decoration:none;color:var(--gold);font-size:1rem;min-height:44px}
main>header a:hover{text-decoration:underline}
main>header a:focus-visible{outline:2px solid var(--ring);outline-offset:4px}
main>header svg{width:19px;height:19px}
button:focus-visible{outline:2px solid var(--ring);outline-offset:3px}
button{touch-action:manipulation}
main .bar button{height:32px}
main p{font-size:.9rem;line-height:1.44}
@media(max-width:540px){main>header{padding:2px 0 8px}main>header a{font-size:.875rem}}
"""

BACK="""<svg viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" stroke-linecap="round"
stroke-linejoin="round" stroke-width="1.8" fill="none"><path d="M19 12H4M11 5l-7 7 7 7"/></svg>"""


def house_style(doc,name,path):
    link=Path(path).resolve().parent==HOUSE/'Extras'
    entrance=''
    css=STYLE
    if link:
        css+='body{padding:0 clamp(14px,3.81vw,54px) 28px}\n'
        entrance=(f'<header><a href="../{quote(FILE)}">{BACK}Fathoms High</a>'
                  f'<h1>{name}</h1></header>')
    return doc.replace('</style>',css+'</style>',1).replace('<main>','<main>'+entrance,1)
