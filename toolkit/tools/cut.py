#!/usr/bin/env python3
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
"""The cut: the rough edit, and what follows from its times.

  python tools/cut.py rough    films/01-slug   cut.json -> out/rough.mp4, out/timeline.json
  python tools/cut.py captions films/01-slug   -> out/captions.srt   (the script's words, the takes' times)
  python tools/cut.py chapters films/01-slug   -> out/chapters.txt   (for the description)

`rough` is the performance alone, for the owner to approve before any design.
If the finished film is retimed (pauses added for the picture), put the piece's
new start into out/timeline.json ("t") and run captions and chapters again.
"""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import script as S
import takes as T


def timeline(segs, fps):
    """Where each piece lands, on whole frames, so sound and picture stay together."""
    t, out = 0, []
    for g in segs:
        n = max(1, round((g['out'] - g['in']) * fps))
        out.append({**g, 't': round(t / fps, 4), 'frames': n}); t += n
    return out


def rough(film, cfg, segs):
    fps = cfg.get('fps', 25); w, h = cfg.get('rough_size', [1280, 720]); out = film / 'out'; parts = out / 'rough'
    parts.mkdir(parents=True, exist_ok=True); tl = timeline(segs, fps); names = []
    for i, g in enumerate(tl):
        d = g['frames'] / fps; p = parts / f'{i:04d}.mov'; names.append(p)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{g["in"]:.3f}', '-i', str(film / g['src']), '-t', f'{d:.4f}',
            '-vf', f'fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1,setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={g["frames"]}',
            '-af', f'aresample=48000,apad,atrim=0:{d:.4f},afade=t=in:d=0.012,afade=t=out:st={max(0, d-0.02):.4f}:d=0.02',
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ac', '2', str(p)], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f'piece {i} (block {g["block"]}, {g["src"]}): {r.stderr[-400:]}')
    (parts / 'list.txt').write_text(''.join(f"file '{p.name}'\n" for p in names))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(parts / 'list.txt'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', str(out / 'rough.mp4')], check=True)
    (out / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    return tl


def timed_words(tl):
    """The script's own spelling and punctuation, each word at the time it was said."""
    out = []
    for g in tl:
        show = g['text'].split(); toks = [(t, i) for i, w in enumerate(show) for t in T.norm(w)]
        said = T.tokens(g['words']); _, _, pairs = T.align([t for t, _ in toks], [t for t, _ in said])
        at = {}
        for a, b in pairs:
            w = g['words'][said[b][1]]; i = toks[a][1]; s, e = at.get(i, (w['s'], w['e'])); at[i] = (min(s, w['s']), max(e, w['e']))
        off = g['t'] - g['in']; a0, z0 = g['words'][0]['s'], g['words'][-1]['e']; known = sorted(at)
        for i, w in enumerate(show):
            if i not in at:   # a word nobody recognised: share the gap between its neighbours
                l = max((k for k in known if k < i), default=None); r = min((k for k in known if k > i), default=None)
                s = at[l][1] if l is not None else a0; e = at[r][0] if r is not None else z0
                k0 = l if l is not None else -1; k1 = r if r is not None else len(show); step = max(0, e - s) / max(1, k1 - k0 - 1)
                at_i = (s + step * (i - k0 - 1), s + step * (i - k0))
            else: at_i = at[i]
            out.append({'w': w, 's': at_i[0] + off, 'e': at_i[1] + off, 'block': g['block']})
    return out


def lines(ws, width=42):
    """Two lines, balanced, never one word alone under a full line."""
    s = ' '.join(ws)
    if len(s) <= width: return [s]
    best = min(range(1, len(ws)), key=lambda k: (max(len(' '.join(ws[:k])), len(' '.join(ws[k:]))) > width, abs(len(' '.join(ws[:k])) - len(' '.join(ws[k:])))))
    return [' '.join(ws[:best]), ' '.join(ws[best:])]


def cues(ws, width=42, longest=6.5, shortest=1.0, gap=0.7):
    out, cur = [], []
    def fits(x):
        l = lines([w['w'] for w in x], width); return len(l) <= 2 and max(map(len, l)) <= width and x[-1]['e'] - x[0]['s'] <= longest
    def flush():
        if cur: out.append(list(cur)); cur.clear()
    for k, w in enumerate(ws):
        if cur and (w['s'] - cur[-1]['e'] > gap or not fits(cur + [w])):
            # a page that is full breaks back at its last comma, if that leaves something on both sides
            cut = max((i for i, x in enumerate(cur[:-1]) if re.search(r'[,;:]["”’]?$', x['w'])), default=None)
            if w['s'] - cur[-1]['e'] <= gap and cut is not None and cut >= 2:
                rest = cur[cut + 1:]; del cur[cut + 1:]; flush(); cur.extend(rest)
                if not fits(cur + [w]): flush()
            else: flush()
        cur.append(w)
        if re.search(r'[.?!]["”’]?$', w['w']) and len(' '.join(x['w'] for x in cur)) > 16: flush()
    flush(); res = []
    for i, c in enumerate(out):
        end = max(c[-1]['e'] + 0.15, c[0]['s'] + shortest)
        if i + 1 < len(out): end = min(end, out[i + 1][0]['s'] - 0.04)
        res.append({'s': c[0]['s'], 'e': max(end, c[-1]['e'] if i + 1 == len(out) else min(c[-1]['e'], out[i + 1][0]['s'] - 0.04)), 'lines': lines([x['w'] for x in c], width)})
    return res


def stamp(t, sep=','):
    ms = round(t * 1000); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}{sep}{ms%1000:03d}'


def srt(cs):
    return ''.join(f'{i}\n{stamp(c["s"])} --> {stamp(c["e"])}\n' + '\n'.join(c['lines']) + '\n\n' for i, c in enumerate(cs, 1))


def chapters(ch, tl, names=None):
    first = {}
    for g in tl: first.setdefault(g['block'], g['t'])
    out = []
    for i, c in enumerate(ch):
        t = min((first[b['n']] for b in c['blocks'] if b['n'] in first), default=None)
        if t is None: continue
        t = 0 if not out else int(t); title = (names or {}).get(c['title'], c['title'])
        out.append((t, title))
    f = lambda t: f'{t//3600}:{t//60%60:02d}:{t%60:02d}' if t >= 3600 else f'{t//60:02d}:{t%60:02d}'
    return [f'{f(int(t))} {n}' for t, n in out]


def main(argv):
    if len(argv) != 2 or argv[0] not in ('rough', 'captions', 'chapters'): raise SystemExit(__doc__)
    film, cfg, ch, _ = S.load(argv[1]); out = film / 'out'; out.mkdir(exist_ok=True)
    if argv[0] == 'rough':
        tl = rough(film, cfg, json.loads((film / 'cut.json').read_text())); print(f'{out/"rough.mp4"}: {len(tl)} pieces, {sum(g["frames"] for g in tl)/cfg.get("fps", 25)/60:.1f} min')
        return 0
    tl = json.loads((out / 'timeline.json').read_text())
    if argv[0] == 'captions':
        cs = cues(timed_words(tl)); (out / 'captions.srt').write_text(srt(cs), encoding='utf-8'); print(f'{out/"captions.srt"}: {len(cs)} cues')
    else:
        L = chapters(ch, tl, cfg.get('chapter_names')); (out / 'chapters.txt').write_text('\n'.join(L) + '\n', encoding='utf-8'); print('\n'.join(L))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
