"""Renderiza os carrosséis (1080x1350) no estilo editorial aprovado do Paulo.
Uso: python3 render.py [slug-filter]
"""
import os, sys, html
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import CAROUSELS

BASE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.abspath(os.path.join(BASE, '..', 'fonts'))
OUT = os.path.join(BASE, 'out')

TAN = '#C9AF8A'
BLACK = '#0D1314'
GOLD = '#D6B985'
INK = '#15110C'
CREAM = '#F1ECE6'

CSS = f"""
@font-face {{ font-family: 'Corm'; src: url('file://{FONTS}/CormorantGaramond[wght].ttf'); font-weight: 300 700; font-style: normal; }}
@font-face {{ font-family: 'Corm'; src: url('file://{FONTS}/CormorantGaramond-Italic[wght].ttf'); font-weight: 300 700; font-style: italic; }}
@font-face {{ font-family: 'Mont'; src: url('file://{FONTS}/Montserrat[wght].ttf'); font-weight: 100 900; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{ width: 1080px; height: 1350px; overflow: hidden; font-family: 'Mont'; -webkit-font-smoothing: antialiased; }}
.slide {{ position: relative; width: 1080px; height: 1350px; overflow: hidden; }}
.dark {{ background: {BLACK}; color: {CREAM}; }}
.tan {{ background: {TAN}; color: {INK}; }}
.bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.shade {{ position: absolute; inset: 0; }}
.label {{ position: absolute; left: 96px; top: 98px; font: 500 22px 'Mont'; letter-spacing: .38em; text-transform: uppercase; z-index: 5; }}
.pill {{ position: absolute; right: 96px; top: 84px; height: 50px; padding: 0 26px; border: 1.5px solid currentColor; border-radius: 26px;
        font: 500 20px 'Mont'; letter-spacing: .16em; display: flex; align-items: center; z-index: 5; }}
.sig {{ position: absolute; left: 96px; bottom: 88px; font: italic 500 46px 'Corm'; z-index: 5; }}
.foot {{ position: absolute; right: 96px; bottom: 101px; font: 500 16px 'Mont'; letter-spacing: .3em; text-transform: uppercase; z-index: 5; opacity: .85; }}
h1 {{ font-family: 'Corm'; font-weight: 500; margin: 0; line-height: 1.0; letter-spacing: -0.003em; }}
h1 em {{ font-style: italic; font-weight: 500; }}
.dark h1 em, .cover h1 em {{ color: {GOLD}; }}
.rule {{ width: 120px; height: 2px; background: currentColor; margin: 46px 0 42px; }}
.cover .rule {{ background: {GOLD}; }}
.body p {{ font: 500 22px/1.72 'Mont'; letter-spacing: .2em; text-transform: uppercase; margin: 0 0 30px; }}
.body p:last-child {{ margin-bottom: 0; }}
.kicker {{ font: 500 20px 'Mont'; letter-spacing: .34em; text-transform: uppercase; margin-bottom: 34px; opacity: .9; }}
.block {{ position: absolute; left: 96px; right: 96px; }}
.rows {{ margin-top: 6px; }}
.row {{ display: flex; justify-content: space-between; align-items: baseline; gap: 30px; padding: 20px 0 18px; border-top: 1.5px solid rgba(21,17,12,.28); }}
.dark .row {{ border-top-color: rgba(241,236,230,.22); }}
.row:last-child {{ border-bottom: 1.5px solid rgba(21,17,12,.28); }}
.dark .row:last-child {{ border-bottom-color: rgba(241,236,230,.22); }}
.row .k {{ font: 500 18px 'Mont'; letter-spacing: .3em; text-transform: uppercase; white-space: nowrap; padding-top: 6px; }}
.row .v {{ font: 500 40px/1.12 'Corm'; text-align: right; }}
.dark .row .k {{ color: {GOLD}; }}
.items .it {{ display: flex; gap: 34px; margin-bottom: 30px; }}
.items .n {{ font: italic 500 40px/1 'Corm'; min-width: 40px; color: {GOLD}; padding-top: 2px; }}
.tan .items .n {{ color: {INK}; }}
.items .tx {{ font: 500 22px/1.72 'Mont'; letter-spacing: .2em; text-transform: uppercase; }}
.cmp {{ display: flex; gap: 0; margin: 8px 0 54px; }}
.cmp .c {{ flex: 1; padding: 0 0 0 0; }}
.cmp .c + .c {{ border-left: 1.5px solid rgba(241,236,230,.25); padding-left: 48px; }}
.cmp .k {{ font: 500 18px 'Mont'; letter-spacing: .32em; text-transform: uppercase; opacity: .8; }}
.cmp .v {{ font: 500 82px/1.05 'Corm'; margin: 14px 0 16px; white-space: nowrap; }}
.cmp .hl .v {{ color: {GOLD}; font-style: italic; }}
.cmp .s {{ font: 500 17px/1.75 'Mont'; letter-spacing: .26em; text-transform: uppercase; opacity: .85; }}
.num {{ font: italic 500 230px/0.9 'Corm'; color: {GOLD}; margin: 0 0 34px -6px; white-space: nowrap; }}
.tan .num {{ color: {INK}; }}
.num .unit {{ font: 500 96px 'Corm'; font-style: normal; margin-left: 22px; }}
.vwrap {{ position: absolute; left: 96px; right: 96px; top: 190px; bottom: 200px; display: flex; flex-direction: column; justify-content: center; }}
.ctabox {{ display: inline-block; border: 1.5px solid {GOLD}; color: {GOLD}; padding: 24px 34px; font: 500 21px/1.6 'Mont'; letter-spacing: .26em; text-transform: uppercase; }}
.ctabox b {{ font-weight: 700; color: {CREAM}; }}
.endsig {{ font: italic 500 84px/1 'Corm'; }}
.endsub {{ font: 500 18px 'Mont'; letter-spacing: .4em; text-transform: uppercase; margin-top: 22px; color: {GOLD}; }}
.disc {{ font: 500 14px/1.7 'Mont'; letter-spacing: .24em; text-transform: uppercase; opacity: .6; margin-top: 40px; }}
.handle {{ position: absolute; right: 96px; bottom: 101px; font: 500 16px 'Mont'; letter-spacing: .3em; text-transform: uppercase; opacity: .85; }}
"""


def esc(t):
    return html.escape(t, quote=False)


def h1(t, size):
    # t already contains <em>/<br> markup we wrote ourselves
    return f'<h1 style="font-size:{size}px">{t}</h1>'


def body(ps):
    return '<div class="body">' + ''.join(f'<p>{esc(p)}</p>' for p in ps) + '</div>'


def rows(rs):
    return '<div class="rows">' + ''.join(f'<div class="row"><span class="k">{esc(k)}</span><span class="v">{esc(v)}</span></div>' for k, v in rs) + '</div>'


def pill(i, n):
    return f'<div class="pill">{i:02d} / {n:02d}</div>'


def chrome(sl, i, n, theme_cls, foot=None):
    out = f'<div class="label">{esc(sl["label"])}</div>'
    if i > 1:
        out += pill(i, n)
    out += '<div class="sig">Paulo Oliva</div>'
    f = foot if foot is not None else sl.get('src')
    if f:
        out += f'<div class="foot">{esc(f)}</div>'
    return out


def img(name):
    return 'file://' + os.path.join(BASE, 'img', name)


def slide_html(sl, i, n, word, reel=False):
    t = sl['t']
    if t == 'cover':
        hsize = sl.get('hsize', 132)
        inner = f'''<img class="bg" src="{img(sl['img'])}" style="object-position:{sl.get('pos','50% 50%')}">
        <div class="shade" style="background:linear-gradient(180deg, rgba(8,10,11,.66) 0%, rgba(8,10,11,.12) 20%, rgba(8,10,11,.18) 34%, rgba(8,10,11,.80) 56%, rgba(8,10,11,.96) 100%)"></div>
        <div class="block" style="bottom:200px">{h1(sl['h'], hsize)}<div class="rule"></div>{body([sl['sub']])}</div>'''
        return f'<div class="slide dark cover" style="color:{CREAM}">{inner}{chrome(sl, i, n, "dark", foot="Arraste →")}</div>'

    theme = sl.get('theme', 'black')
    cls = 'tan' if theme == 'tan' else 'dark'

    if t == 'split':
        ph = sl.get('ph', 520)
        content = ''
        if sl.get('kicker'):
            content += f'<div class="kicker">{esc(sl["kicker"])}</div>'
        content += h1(sl['h'], sl.get('hsize', 100)) + '<div class="rule"></div>'
        if sl.get('rows'):
            content += rows(sl['rows'])
        if sl.get('body'):
            content += body(sl['body'])
        inner = f'''<div style="position:absolute;left:0;top:0;width:1080px;height:{ph}px;overflow:hidden">
          <img class="bg" src="{img(sl['img'])}" style="object-position:{sl.get('pos','50% 50%')}">
          <div class="shade" style="background:linear-gradient(180deg, rgba(8,10,11,.78) 0%, rgba(8,10,11,.35) 22%, rgba(8,10,11,0) 42%)"></div></div>
          <div class="block" style="top:{ph+68}px">{content}</div>'''
        # label/pill sit on the photo -> cream
        lab = f'<div class="label" style="color:{CREAM}">{esc(sl["label"])}</div>' + f'<div class="pill" style="color:{CREAM}">{i:02d} / {n:02d}</div>'
        rest = '<div class="sig">Paulo Oliva</div>' + (f'<div class="foot">{esc(sl["src"])}</div>' if sl.get('src') else '')
        return f'<div class="slide {cls}">{inner}{lab}{rest}</div>'

    if t == 'photo':
        inner = f'''<img class="bg" src="{img(sl['img'])}" style="object-position:{sl.get('pos','50% 50%')}">
        <div class="shade" style="background:linear-gradient(180deg, rgba(8,10,11,.60) 0%, rgba(8,10,11,.05) 22%, rgba(8,10,11,.05) 42%, rgba(8,10,11,.80) 66%, rgba(8,10,11,.95) 100%)"></div>
        <div class="block" style="bottom:210px">{h1(sl['h'], sl.get('hsize', 108))}<div class="rule" style="background:{GOLD}"></div>{body(sl['body'])}</div>'''
        return f'<div class="slide dark" style="color:{CREAM}">{inner}{chrome(sl, i, n, "dark")}</div>'

    if t in ('text', 'list', 'compare', 'bignum'):
        content = ''
        if t == 'bignum':
            content += f'<div class="num">{esc(sl["num"])}' + (f'<span class="unit">{esc(sl["unit"])}</span>' if sl.get('unit') else '') + '</div>'
        content += h1(sl['h'], sl.get('hsize', 104)) + '<div class="rule"></div>'
        if t == 'compare':
            cols = ''.join(f'''<div class="c{' hl' if c.get('hl') else ''}"><div class="k">{esc(c['k'])}</div><div class="v">{esc(c['v'])}</div>
                 <div class="s">{'<br>'.join(esc(x) for x in c['s'])}</div></div>''' for c in sl['cols'])
            content += f'<div class="cmp">{cols}</div>'
        if t == 'list':
            romans = ['i.', 'ii.', 'iii.', 'iv.', 'v.']
            content += '<div class="items">' + ''.join(f'<div class="it"><div class="n">{romans[k]}</div><div class="tx">{esc(x)}</div></div>' for k, x in enumerate(sl['items'])) + '</div>'
        if sl.get('rows'):
            content += rows(sl['rows'])
            if sl.get('body'):
                content += '<div style="height:40px"></div>'
        if sl.get('body'):
            content += body(sl['body'])
        inner = f'<div class="vwrap">{content}</div>'
        return f'<div class="slide {cls}">{inner}{chrome(sl, i, n, cls)}</div>'

    if t == 'cta':
        cta = esc(sl['cta']).replace(word, f'<b>{word}</b>')
        inner = f'''<div class="block" style="top:250px">{h1(sl['h'], sl.get('hsize', 104))}<div class="rule" style="background:{GOLD}"></div>
            <div class="ctabox">{cta}</div></div>
            <div class="block" style="bottom:170px"><div class="endsig" style="{'visibility:hidden' if reel else ''}">Paulo Oliva</div><div class="endsub">Simple Choices · Dubai</div></div>'''
        lab = f'<div class="label" style="color:{GOLD}">{esc(sl["label"])}</div>' + pill(i, n)
        return f'<div class="slide dark">{inner}{lab}<div class="handle">@pauloolivadubai</div></div>'
    raise ValueError(t)


def page(sl, i, n, word, reel=False):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{slide_html(sl, i, n, word, reel)}</body></html>'


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ''
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        for c in CAROUSELS:
            if flt and flt not in c['slug']:
                continue
            d = os.path.join(OUT, c['slug']); os.makedirs(d, exist_ok=True)
            n = len(c['slides'])
            for i, sl in enumerate(c['slides'], 1):
                hp = os.path.join(d, f'slide{i}.html')
                open(hp, 'w').write(page(sl, i, n, c['word']))
                pg.goto('file://' + hp)
                pg.evaluate('document.fonts.ready')
                pg.wait_for_timeout(250)
                # overflow check: content block must not collide with signature area
                info = pg.evaluate('''() => { const bs=[...document.querySelectorAll('.block')]; return bs.map(b=>{const r=b.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]}) }''')
                pg.screenshot(path=os.path.join(d, f'slide{i}.jpg'), type='jpeg', quality=93)
                print(c['slug'], i, sl['t'], info)
                if sl['t'] == 'cta':
                    hp2 = os.path.join(d, f'slide{i}_reel.html')
                    open(hp2, 'w').write(page(sl, i, n, c['word'], reel=True))
                    pg.goto('file://' + hp2); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
                    pg.screenshot(path=os.path.join(d, f'slide{i}_reel.jpg'), type='jpeg', quality=93)
                    sig = pg.evaluate('''() => { const e=document.querySelector('.endsig'); const r=e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }''')
                    open(os.path.join(d, 'sigbox.txt'), 'w').write(' '.join(str(round(x)) for x in sig))
        b.close()


if __name__ == '__main__':
    main()
