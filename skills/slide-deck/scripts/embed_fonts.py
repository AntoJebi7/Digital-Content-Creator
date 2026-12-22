"""Put fonts inside a .pptx, so the slides look the same on a computer that does not have them. Tested in PowerPoint on Windows. Works on any system, PowerPoint is not needed."""
import io, struct, zipfile, re
from fontTools.ttLib import TTFont
SLOT = {(False, False): 'regular', (True, False): 'bold', (False, True): 'italic', (True, True): 'boldItalic'}


def plain_ttf(path, family, bold=False, italic=False):
    """A plain TrueType file with one clear family name and style, made from a woff2, otf-in-ttf or ttf file."""
    f = TTFont(path); f.flavor = None
    if 'glyf' not in f: raise SystemExit(f'{path} has no TrueType outlines, so PowerPoint cannot embed it. Use a .ttf version.')
    style = {(0, 0): 'Regular', (1, 0): 'Bold', (0, 1): 'Italic', (1, 1): 'Bold Italic'}[(int(bold), int(italic))]; full = family if style == 'Regular' else f'{family} {style}'
    name = f['name']; name.names = []
    for i, v in {1: family, 2: style, 3: f'{full} embedded', 4: full, 5: 'Version 1.0', 6: full.replace(' ', '') if style == 'Regular' else family.replace(' ', '') + '-' + style.replace(' ', '')}.items():
        name.setName(v, i, 3, 1, 0x409)
    o = f['OS/2']; o.fsType = 0; o.usWeightClass = 700 if bold else 400
    o.fsSelection = (o.fsSelection & ~0x61) | (0x20 if bold else 0) | (0x01 if italic else 0) | (0x40 if not bold and not italic else 0)
    f['head'].macStyle = int(bold) | int(italic) << 1; b = io.BytesIO(); f.save(b); return b.getvalue()


def eot(ttf):
    """Wrap a TrueType file in the EOT header that PowerPoint reads."""
    f = TTFont(io.BytesIO(ttf)); o, p = f['OS/2'], f['OS/2'].panose; get = lambda i: ((f['name'].getDebugName(i) or '') + '\0').encode('utf-16-le')
    pan = bytes(getattr(p, k) for k in ('bFamilyType', 'bSerifStyle', 'bWeight', 'bProportion', 'bContrast', 'bStrokeVariation', 'bArmStyle', 'bLetterForm', 'bMidline', 'bXHeight'))
    s = lambda v: struct.pack('<H', len(v)) + v + b'\0\0'
    rest = struct.pack('<II', 0x00020002, 0) + pan + struct.pack('<BBIHH', 0, o.fsSelection & 1, o.usWeightClass, 0, 0x504C)
    rest += struct.pack('<6I', o.ulUnicodeRange1, o.ulUnicodeRange2, o.ulUnicodeRange3, o.ulUnicodeRange4, getattr(o, 'ulCodePageRange1', 1), getattr(o, 'ulCodePageRange2', 0))
    rest += struct.pack('<I', f['head'].checkSumAdjustment) + b'\0' * 16 + b'\0\0' + s(get(1)) + s(get(2)) + s(get(5)) + s(get(4)) + struct.pack('<H', 0)
    rest += struct.pack('<IIHHII', 0x50475342, 1252, 0, 0, 0, 0) + ttf
    return struct.pack('<II', len(rest) + 8, len(ttf)) + rest


def embed(pptx, fonts):
    """fonts: [(family, bold, italic, path)]. Rewrites the file in place."""
    src = zipfile.ZipFile(pptx); files = {n: src.read(n) for n in src.namelist()}; src.close()
    pres = files['ppt/presentation.xml'].decode('utf8'); rels = files['ppt/_rels/presentation.xml.rels'].decode('utf8'); types = files['[Content_Types].xml'].decode('utf8')
    if '<p:embeddedFontLst' in pres: raise SystemExit('This file already has embedded fonts.')
    fam = {}
    for n, (family, bold, italic, path) in enumerate(fonts, 1):
        files[f'ppt/fonts/font{n}.fntdata'] = eot(plain_ttf(path, family, bold, italic)); fam.setdefault(family, []).append((SLOT[(bool(bold), bool(italic))], f'rIdFont{n}'))
        rels = rels.replace('</Relationships>', f'<Relationship Id="rIdFont{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font{n}.fntdata"/></Relationships>')
    order = list(SLOT.values())
    xml = '<p:embeddedFontLst>' + ''.join(f'<p:embeddedFont><p:font typeface="{k}"/>' + ''.join(f'<p:{s} r:id="{r}"/>' for s, r in sorted(v, key=lambda x: order.index(x[0]))) + '</p:embeddedFont>' for k, v in fam.items()) + '</p:embeddedFontLst>'
    pres = re.sub(r'(<p:notesSz[^>]*/>)', lambda m: m[1] + xml, pres, count=1)
    if 'embedTrueTypeFonts' not in pres: pres = pres.replace('<p:presentation ', '<p:presentation embedTrueTypeFonts="1" ', 1)   # without this PowerPoint ignores the list
    if 'Extension="fntdata"' not in types: types = re.sub(r'(<Types[^>]*>)', r'\1<Default Extension="fntdata" ContentType="application/x-fontdata"/>', types, count=1)
    files['ppt/presentation.xml'], files['ppt/_rels/presentation.xml.rels'], files['[Content_Types].xml'] = pres.encode('utf8'), rels.encode('utf8'), types.encode('utf8')
    with zipfile.ZipFile(pptx, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in ['[Content_Types].xml'] + [n for n in files if n != '[Content_Types].xml']: z.writestr(n, files[n])
