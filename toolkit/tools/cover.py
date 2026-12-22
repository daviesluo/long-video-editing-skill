#!/usr/bin/env python3
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
"""The thumbnail: a cut-out person, the subject as a solid object, a few words.

  python tools/cover.py films/01-slug/thumbnail/cover.json [chrome]

Writes <name>.png (1920x1080), <name>.jpg and <name>-small.png (the sizes it is
really seen at), and measures the layout: every headline line inside the frame,
every line on a slip inside its paper, the headline clear of the face ("keep_clear") and of the bottom right corner, where the
player prints the length. templates/cover.json shows every field.
"""
import base64, html, io, json, math, mimetypes, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

W, H = 1920, 1080
STAMP = (1700, 975, 1920, 1080)   # the length of the film is printed here


def uri(p):
    p = Path(p)
    return f'data:{mimetypes.guess_type(p.name)[0] or "application/octet-stream"};base64,' + base64.b64encode(p.read_bytes()).decode()


def rays(c, a, x, y):
    pt = lambda k: (x + 3000 * math.cos(k), y + 3000 * math.sin(k))
    d = ''.join('M%d %dL%.0f %.0fL%.0f %.0fZ' % ((x, y) + pt(i * math.pi / 12 + .07) + pt(i * math.pi / 12 + .2)) for i in range(24))
    return f'<svg class=a width={W} height={H} style="opacity:{a}"><path d="{d}" fill="{c}"/></svg>'


def book(b, base):
    """A real box in perspective: cover, page block, top edge, back board."""
    w = b['w']; h = round(w * b.get('ratio', 1.5)); d = b.get('depth', w * .3); f = 'position:absolute'
    side = 'repeating-linear-gradient(90deg,#efe6d2 0 2px,#cfc3a8 2px 3px,#f8f1e1 3px 5px)'; top = 'repeating-linear-gradient(0deg,#f6eedb 0 2px,#d5c9ae 2px 3px)'
    return f'''<div class="a obj" data-name="the book" style="left:{b['x']}px;top:{b['y']}px;width:{w}px;height:{h}px;perspective:2200px;z-index:{b.get('z', 5)};filter:drop-shadow(26px 30px 22px rgba(0,0,0,.5))"><div style="{f};inset:0;transform-style:preserve-3d;transform:rotateZ({b.get('rz', -3)}deg) rotateX({b.get('rx', 6)}deg) rotateY({b.get('ry', -32)}deg)">
<div style="{f};inset:0;background:{b.get('edge', '#444')};transform:translateZ({-d/2}px);filter:brightness(.62)"></div>
<div style="{f};left:{w-d/2-7}px;top:7px;width:{d}px;height:{h-14}px;background:{side};transform:rotateY(90deg);box-shadow:inset 14px 0 18px rgba(0,0,0,.35)"></div>
<div style="{f};left:4px;top:{-d/2+7}px;width:{w-12}px;height:{d}px;background:{top};transform:rotateX(90deg)"></div>
<div style="{f};inset:0;transform:translateZ({d/2}px);background:url({uri(base / b['cover'])}) 0 0/100% 100%;border-radius:2px 5px 5px 2px"><div style="{f};inset:0;background:linear-gradient(90deg,rgba(0,0,0,.34) 0,rgba(255,255,255,.22) 2.2%,rgba(0,0,0,.2) 4.4%,transparent 8%,rgba(255,255,255,.13) 52%,transparent 74%)"></div></div></div></div>'''


def cutout(m, base):
    """A picture with a clear ground, trimmed; "edge" adds a border of cut paper
    that many pixels wide, "edge_color" its colour."""
    if not m.get('edge') and not m.get('trim'): return uri(base / m['image'])
    from PIL import Image, ImageFilter
    i = Image.open(base / m['image']).convert('RGBA'); i = i.crop(i.getchannel('A').point(lambda v: 255 * (v > 20)).getbbox())
    e = round(m.get('edge', 0) * i.height / m['h']); o = Image.new('RGBA', (i.width + 2 * e + 4, i.height + 2 * e + 4)); a = Image.new('L', o.size); a.paste(i.getchannel('A'), (e + 2, e + 2))
    if e:
        a = a.filter(ImageFilter.GaussianBlur(e / 2)).point(lambda v: min(255, max(0, (v - 6) * 24)))   # round corners, as scissors leave them
        o.paste(Image.new('RGBA', o.size, m.get('edge_color', '#FBF6E9')), (0, 0), a)
    o.alpha_composite(i, (e + 2, e + 2)); b = io.BytesIO(); o.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


def slip(s):
    """A torn slip of paper with somebody's own words, marked by hand."""
    fs = s['size']; mark = s.get('mark')
    rows = ''.join(f'<div class=row style="width:max-content;padding:0 16px 6px;margin:0 0 6px -10px;' + (f'background:linear-gradient({mark},{mark}) 0 62%/100% 74% no-repeat' if mark else '') + f'">{html.escape(l)}</div>' for l in s['lines'])
    return f'''<div class="a obj" data-name="the slip" style="left:{s['x']}px;top:{s['y']}px;width:{s['w']}px;z-index:{s.get('z', 12)};transform:rotate({s.get('rotate', -2.5)}deg);filter:drop-shadow(10px 14px 0 rgba(0,0,0,.36))"><div style="background:{s.get('paper', '#FBF9F3')};padding:30px 44px;clip-path:polygon(0 3%,14% 0,38% 2.5%,66% 0,100% 2%,99.3% 40%,100% 100%,72% 97.5%,45% 100%,20% 97.6%,0 100%,.6% 52%);font:400 {fs}px/1.08 {'F_text' if s.get('own_font', True) else 'F_head'},Georgia,serif;color:{s.get('ink', '#1D1B18')}">{rows}</div></div>'''


def page(c, base):
    css = ''.join(f"@font-face{{font-family:F_{k};src:url({uri(base / p)})}}" for k, p in c.get('fonts', {}).items())
    out = [rays(**{'c': '#ffffff', 'a': .12, 'x': 1350, 'y': 520, **c['rays']})] if c.get('rays') else []
    y = c.get('headline_y', 40); x = c.get('headline_x', 64)
    for l in c['headline']:
        out.append(f'<div class="a line" style="left:{l.get("x", x)}px;top:{l.get("y", y)}px;font:400 {l["size"]}px/.95 F_head,Georgia,serif;letter-spacing:-.012em;color:{l.get("color", "#F4ECDD")};z-index:9;white-space:nowrap;' + (f'text-shadow:8px 9px 0 rgba(0,0,0,.4)' if l.get('shadow') else '') + f'">{html.escape(l["text"])}</div>')
        y = l.get('y', y) + l['size'] * l.get('step', .95)
    if c.get('floor'): out.append(f'<svg class=a width={W} height={H} style="z-index:3"><path d="M0 {c["floor"]["y"]}L640 {c["floor"]["y"]-22}L1300 {c["floor"]["y"]-6}L1920 {c["floor"]["y"]-30}V{H}H0Z" fill="{c["floor"]["color"]}"/></svg>')
    for m in c.get('cutouts', []): out.append(f'<img class="a{" obj" if m.get("name") else ""}" data-name="{html.escape(m.get("name", ""))}" src="{cutout(m, base)}" style="left:{m["x"]}px;top:{m["y"]}px;height:{m["h"]}px;z-index:{m.get("z", 2)};filter:drop-shadow(14px 14px 0 rgba(0,0,0,.28))">')
    out += [book(b, base) for b in c.get('books', [])] + [slip(s) for s in c.get('slips', [])]
    js = "addEventListener('load',()=>{const r=e=>{const b=e.getBoundingClientRect();return[b.left,b.top,b.right,b.bottom].map(Math.round)};const p=document.createElement('pre');p.id='m';p.textContent=JSON.stringify([...document.querySelectorAll('.line,.obj')].map(e=>({n:e.dataset.name||e.textContent,b:(()=>{if(!e.classList.contains('line'))return r(e);const g=document.createRange();g.selectNodeContents(e);const b=g.getBoundingClientRect();return[b.left,b.top,b.right,b.bottom].map(Math.round)})(),t:e.classList.contains('line'),s:[...e.querySelectorAll('.row')].map(q=>[q.textContent,q.offsetLeft+q.offsetWidth,e.offsetWidth]),c:e.classList.contains('line')?[...e.textContent].map((x,i)=>{const g=document.createRange();g.setStart(e.firstChild,i);g.setEnd(e.firstChild,i+1);const b=g.getBoundingClientRect();return[x,b.left,b.top,b.right,b.bottom]}):[]})));p.style.display='none';document.body.append(p)})"
    return f'<!doctype html><meta charset=utf8><style>{css}*{{box-sizing:border-box}}body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;background:{c["ground"]}}}.a{{position:absolute}}</style>{"".join(out)}<script>{js}</script>'


def overlap(a, b): return min(a[2], b[2]) - max(a[0], b[0]) > 0 and min(a[3], b[3]) - max(a[1], b[1]) > 0


def ink(b):
    """Where a line's letters are: each one, below the baseline only if it goes there."""
    return [(l, t + (d - t) * .15, r, d - (d - t) * (.04 if x in 'gjpqyQ,;' else .25)) for x, l, t, r, d in b.get('c') or [('y', *b['b'])] if x.strip()]


def judge(boxes, c):
    bad = []; words = sum(len(l['text'].split()) for l in c['headline'])
    if words > 9: bad.append(f'{words} words in the headline: nobody reads more than nine at this size')
    for b in boxes:
        x0, y0, x1, y1 = b['b']
        if b['t']:
            if x0 < 30 or y0 < 0 or x1 > W - 30 or y1 > H: bad.append(f'"{b["n"]}" runs out of the frame')
            for k in c.get('keep_clear', []):
                if overlap(b['b'], k['box']): bad.append(f'"{b["n"]}" runs into {k["name"]}')
            for o in boxes:
                if not o['t'] and any(overlap(k, o['b']) for k in ink(b)): bad.append(f'"{b["n"]}" runs into {o["n"]}')
        for text, right, paper in b.get('s', []):
            if right > paper - 14: bad.append(f'"{text}" runs to the edge of its slip')
        if overlap(b['b'], STAMP) and (b['t'] or b['n'] == 'the slip'): bad.append(f'"{b["n"]}" sits under the printed length, bottom right')
    if max(l['size'] for l in c['headline']) < 200: bad.append('no word is 200 px or more: nothing to read at the size of a phone list')
    return bad


def chrome(given=None):
    for p in [given, os.environ.get('CHROME'), '/opt/pw-browsers/chromium', *map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser', 'chrome'))]:
        if p and Path(p).is_file() and os.access(p, os.X_OK): return p
    raise SystemExit('no Chrome found: pass its path, or set CHROME')


def main(argv):
    if not argv: raise SystemExit(__doc__)
    spec = Path(argv[0]); c = json.loads(spec.read_text(encoding='utf-8')); out = spec.with_suffix('.png').resolve()
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / 'c.html'; p.write_text(page(c, spec.parent), encoding='utf-8')
        run = lambda *a: subprocess.run([chrome(argv[1] if len(argv) > 1 else None), '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', f'--window-size={W},{H}', f'--user-data-dir={t}/u', '--virtual-time-budget=4000', *a, p.as_uri()], capture_output=True, text=True, timeout=90)
        run(f'--screenshot={out}'); dom = run('--dump-dom').stdout
    m = re.search(r'<pre id="m"[^>]*>(.*?)</pre>', dom, re.S)
    if not m or not out.exists(): raise SystemExit('Chrome did not draw the page')
    bad = judge(json.loads(html.unescape(m.group(1))), c)
    from PIL import Image
    i = Image.open(out).convert('RGB'); i.save(out.with_suffix('.jpg'), quality=92); s = Image.new('RGB', (620, 260), '#0f0f0f')
    s.paste(i.resize((400, 225), Image.LANCZOS), (10, 17)); s.paste(i.resize((168, 94), Image.LANCZOS), (435, 17)); s.save(out.with_name(out.stem + '-small.png'))
    for b in bad: print('FAIL  ', b)
    print(out.with_suffix('.jpg'), '-', len(bad), 'to fix. Now look at it, at 168 px first.'); return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
