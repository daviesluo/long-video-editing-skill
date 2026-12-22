#!/usr/bin/env python3
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
"""The finished film and everything that goes up with it, measured.

  python tools/qa.py films/01-slug [out/final.mp4]

Reads out/final.mp4, out/captions.srt, out/chapters.txt, description.txt,
thumbnail/*.jpg and film.json. The platform's own limits are YouTube's, read in
its help pages in December 2026: read them again before trusting them.
"""
import re, subprocess, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import script as S


def ff(*a):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *a, '-f', 'null', '-'], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-400:])
    return r.stderr


def loudness(log):
    tail = log[log.rindex('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', tail).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', tail).group(1))


def spans(log, kind):
    s = [float(x) for x in re.findall(kind + r'_start:\s*(-?[\d.]+)', log)]; d = [float(x) for x in re.findall(kind + r'_duration:\s*([\d.]+)', log)]
    return list(zip(s, d))


def seconds(t):
    p = [float(x) for x in t.replace(',', '.').split(':')]; return sum(x * 60 ** i for i, x in enumerate(reversed(p)))


def check_chapters(text, length):
    bad = []; rows = [(seconds(m.group(1)), m.group(2)) for m in re.finditer(r'^(\d+(?::\d\d)+)\s+(.+)$', text, re.M)]
    if len(rows) < 3: bad.append(f'{len(rows)} chapters (YouTube needs three)')
    if rows and rows[0][0] != 0: bad.append('the first chapter does not start at 00:00')
    for (a, n), (b, _) in zip(rows, rows[1:] + [(length, '')]):
        if b - a < 10: bad.append(f'chapter "{n}" lasts {b - a:.0f} s (YouTube needs ten)')
    return bad


def check_srt(text, length, width=42):
    bad = []; last = 0; n = 0
    for blk in re.split(r'\n\s*\n', text.strip()):
        L = blk.split('\n'); m = re.match(r'(\S+) --> (\S+)', L[1]) if len(L) > 2 else None
        if not m: bad.append(f'cue {n + 1} cannot be read'); continue
        a, b = seconds(m.group(1)), seconds(m.group(2)); n += 1; body = L[2:]
        if a < last - .001: bad.append(f'cue {n} starts before the last one ends')
        if b <= a: bad.append(f'cue {n} has no length')
        if len(body) > 2 or max(map(len, body)) > width: bad.append(f'cue {n} is too big: {" / ".join(body)}')
        last = b
    if last > length + .5: bad.append(f'the captions end {last - length:.1f} s after the film')
    if last < length - 40: bad.append(f'the captions stop {length - last:.0f} s before the end')
    return bad


def check_text(title, description, chapter_text, credits):
    bad = []
    if not title: bad.append('no title')
    if len(title) > 100: bad.append(f'the title is {len(title)} characters (YouTube allows 100)')
    if len(description) > 5000: bad.append(f'the description is {len(description)} characters (YouTube allows 5,000)')
    for c in credits:
        if c not in description: bad.append(f'credit missing from the description: {c}')
    for l in chapter_text.strip().splitlines():
        if l.strip() and l.strip() not in description: bad.append(f'chapter line missing from the description: {l.strip()}'); break
    for w in ('[', 'TODO', 'TBC', 'XX'):
        if w in description or w in title: bad.append(f'a placeholder is left in the text: {w}')
    return bad


def faststart(p):
    """moov before mdat: the file can start playing, and processing, at once."""
    with open(p, 'rb') as f:
        while True:
            h = f.read(8)
            if len(h) < 8: return False
            n, k = int.from_bytes(h[:4], 'big'), h[4:]
            if k == b'moov': return True
            if k == b'mdat': return False
            if n == 1: n = int.from_bytes(f.read(8), 'big') - 8
            f.seek(n - 8, 1)


def main(argv):
    if not argv: raise SystemExit(__doc__)
    film, cfg, _, script_title = S.load(argv[0]); v = film / (argv[1] if len(argv) > 1 else 'out/final.mp4'); bad, look = [], []
    d = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(v)], capture_output=True, text=True, check=True).stdout)
    vs = next(s for s in d['streams'] if s['codec_type'] == 'video'); au = next((s for s in d['streams'] if s['codec_type'] == 'audio'), None); length = float(d['format']['duration'])
    w, h = vs['width'], vs['height']; a, b = map(int, vs['r_frame_rate'].split('/')); fps = a / b
    if w * 9 != h * 16 or h < cfg.get('min_height', 1080): bad.append(f'{w}x{h}: not 16:9 at {cfg.get("min_height", 1080)} lines or more')
    if vs['codec_name'] not in ('h264', 'hevc', 'vp9', 'av1', 'prores') or vs.get('pix_fmt') not in ('yuv420p', 'yuv420p10le', 'yuv422p10le'): bad.append(f'picture is {vs["codec_name"]} {vs.get("pix_fmt")}')
    if abs(fps - cfg.get('fps', 25)) > .01: bad.append(f'{fps:.2f} fps, the film was shot at {cfg.get("fps", 25)}')
    if v.suffix == '.mp4' and not faststart(v): bad.append('the index is at the end of the file: remux with -movflags +faststart')
    if not au: bad.append('no sound')
    else:
        if au['sample_rate'] != '48000': bad.append(f'sound at {au["sample_rate"]} Hz')
        I, tp = loudness(ff('-i', str(v), '-vn', '-af', 'ebur128=peak=true'))
        if abs(I - cfg.get('lufs', -14)) > 1: bad.append(f'{I} LUFS (wanted {cfg.get("lufs", -14)}, one either way)')
        if tp > cfg.get('true_peak', -1): bad.append(f'true peak {tp} dBTP (at most {cfg.get("true_peak", -1)})')
        for s, n in spans(ff('-i', str(v), '-vn', '-af', 'silencedetect=n=-55dB:d=2.5'), 'silence'):
            if s + n < length - 1: look.append(f'{S_(s)}: {n:.1f} s of silence')
    small = 'fps=5,scale=320:-2,'
    log = ff('-i', str(v), '-an', '-vf', small + f'blackdetect=d=0.4:pix_th=0.06,freezedetect=n=-52dB:d={cfg.get("longest_still", 8)}')
    for s, n in [(float(x), float(y)) for x, y in re.findall(r'black_start:([\d.]+).*?black_duration:([\d.]+)', log)]: look.append(f'{S_(s)}: black for {n:.1f} s')
    for s, n in spans(log, 'freeze'): look.append(f'{S_(s)}: nothing moves for {n:.0f} s')
    def text(p): p = film / p; return p.read_text(encoding='utf-8') if p.exists() else bad.append(f'{p.name} is missing') or ''
    cap, chs, desc = text('out/captions.srt'), text('out/chapters.txt'), text('description.txt')
    if cap: bad += check_srt(cap, length)
    if chs: bad += check_chapters(chs, length)
    bad += check_text(cfg['title'] or script_title, desc, chs, cfg['credits'])
    thumbs = sorted((film / 'thumbnail').glob('*.jpg'))
    if not thumbs: bad.append('no thumbnail/*.jpg')
    for t in thumbs:
        s = next(x for x in json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(t)], capture_output=True, text=True).stdout)['streams'])
        if s['width'] < 1280 or s['width'] * 9 != s['height'] * 16: bad.append(f'{t.name} is {s["width"]}x{s["height"]}: 16:9 and at least 1280 wide')
    for x in look: print('look  ', x)
    for x in bad: print('FAIL  ', x)
    print(f'{length/60:.1f} min, {w}x{h}, {fps:g} fps; {len(bad)} to fix, {len(look)} to look at'); return 1 if bad else 0


def S_(t): return f'{int(t)//60:02d}:{int(t)%60:02d}'


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
