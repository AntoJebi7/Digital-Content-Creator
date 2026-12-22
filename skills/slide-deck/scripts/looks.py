"""The looks. A look decides the type, where the title sits, the colours of each slide, the corners and the small details. The brand colour always comes from the job."""


def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def hexa(c): return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in c)
def mix(a, b, k): return hexa([x + (y - x) * k for x, y in zip(rgb(a), rgb(b))])


def lum(h):
    v = [(c / 255 / 12.92) if c / 255 <= .03928 else ((c / 255 + .055) / 1.055) ** 2.4 for c in rgb(h)]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)


def readable(c, bg, need=4.5):
    """The same colour, darkened or lightened until it can be read as text on this background."""
    to = '#000000' if lum(bg) > .18 else '#FFFFFF'
    for i in range(21):
        k = mix(c, to, i / 20)
        if contrast(k, bg) >= need: return k
    return to


def on(c): return '#FFFFFF' if contrast('#FFFFFF', c) >= 3 else '#101312'      # text on a brand block is large or bold, so 3 to 1 is enough


def tones(brand, kind, ink='#101312'):
    """All colours of one slide: bg, ink, soft text, lines, panel, accent (shapes), say (accent as text)."""
    dark = mix(brand, '#050807', .62) if lum(brand) > .02 else brand
    bg, i, panel = {
        'white': ('#FFFFFF', ink, '#F5F7F6'), 'tint': (mix('#FFFFFF', brand, .09), ink, '#FFFFFF'), 'grey': ('#F1F3F4', ink, '#FFFFFF'),
        'dark': (dark, '#FFFFFF', mix(dark, '#FFFFFF', .09)), 'night': ('#0B0D10', '#F6F7F8', '#171A1F'), 'brand': (brand, on(brand), mix(brand, on(brand), .1)),
    }[kind]
    acc = brand if kind != 'brand' else on(brand)
    if kind in ('dark', 'night') and contrast(acc, bg) < 3: acc = readable(brand, bg, 5)
    return dict(bg=bg, ink=i, soft=mix(i, bg, .14 if kind == 'brand' else .36), line=mix(i, bg, .84), panel=panel, accent=acc, on=on(acc), say=readable(acc, bg), kind=kind)


# title: top | rail (left column) | band (colour band on top) | foot (title under the content) | center | index (number and line above)
# bg: the background of each kind of slide, then the order that repeats through the middle slides
LOOKS = {
    'clear': dict(head='Hanken Grotesk', body='Hanken Grotesk', bold=True, size=62, track=-1.6, title='top', radius=22, cover='white', middle=['white'], close='brand', panel='shadow'),
    'alternate': dict(head='Schibsted Grotesk', body='Schibsted Grotesk', bold=True, size=60, track=-1.4, title='top', radius=18, cover='dark', middle=['white', 'dark'], close='dark', panel='shadow'),
    'night': dict(head='Rethink Sans', body='Rethink Sans', bold=True, size=66, track=-1.8, title='center', radius=28, cover='night', middle=['night'], close='night', panel='fill'),
    'swiss': dict(head='Archivo', body='Archivo', bold=True, size=54, track=-1.4, title='rail', radius=0, cover='brand', middle=['white'], close='white', panel='rule'),
    'editorial': dict(head='Instrument Serif', body='Libre Franklin', bold=False, size=84, track=-1.2, title='index', radius=0, cover='white', middle=['white'], close='dark', panel='rule'),
    'block': dict(head='Archivo', body='Archivo', bold=True, size=66, track=-2.2, title='band', radius=0, cover='brand', middle=['white'], close='brand', panel='fill'),
    'soft': dict(head='Onest', body='Onest', bold=True, size=58, track=-1.6, title='top', radius=40, cover='tint', middle=['tint'], close='tint', panel='card'),
    'report': dict(head='Newsreader', body='Libre Franklin', bold=True, size=48, track=-.8, title='index', radius=6, cover='white', middle=['white'], close='white', panel='rule'),
    'big-type': dict(head='Bricolage Grotesque', body='Hanken Grotesk', bold=True, size=88, track=-3, title='foot', radius=24, cover='night', middle=['white', 'brand', 'white', 'night'], close='brand', panel='fill'),
    'technical': dict(head='Hanken Grotesk', body='Hanken Grotesk', mono='JetBrains Mono', bold=True, size=56, track=-1.4, title='index', radius=4, cover='night', middle=['grey'], close='night', panel='card'),
}
