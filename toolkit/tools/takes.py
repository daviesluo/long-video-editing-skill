#!/usr/bin/env python3
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
"""From many takes to one performance.

  python tools/takes.py transcribe films/01-slug            takes/*.mp4 -> takes/*.words.json
  python tools/takes.py match      films/01-slug            -> takes.md, cut.json

`transcribe` needs faster-whisper; any recogniser will do if it leaves
takes/<name>.words.json, a list of {"w": word, "s": start, "e": end} in seconds
(a Whisper JSON with word times is read as it is).

`match` finds every reading of every sentence of the script in every take,
scores it word by word, and picks a chain that says the script as written,
stays inside one take where it can, and prefers the later of two equal
readings. takes.md lists what it chose, what it could have chosen, and what
nobody has said yet (the pick-up list). cut.json is the edit; the editor changes
it by hand, and the performance is a person's call, not the score's.
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import script as S

VIDEO = ('.mp4', '.mov', '.mkv', '.m4v', '.mts', '.wav', '.m4a')
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()


def number_words(n):
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], 'hundred'] + (['and'] + number_words(n % 100) if n % 100 else [])
    if n < 1000000: return number_words(n // 1000) + ['thousand'] + (number_words(n % 1000) if n % 1000 else [])
    return [str(n)]


def norm(s):
    """Tokens to compare: lower case, no punctuation, digits as words."""
    out = []
    for w in re.findall(r"[^\W_]+(?:[’',.][^\W_]+)*", s.lower().replace('’', "'")):
        if re.fullmatch(r'\d{1,3}(,\d{3})+|\d+', w):
            out += number_words(int(w.replace(',', '')))
        else:
            out += [x for x in re.split(r"[,.]", w.replace("'", '')) if x]
    return out


def read_words(p):
    d = json.loads(Path(p).read_text(encoding='utf-8'))
    if isinstance(d, dict):
        d = [w for g in d.get('segments', []) for w in g.get('words', [])]
    return [{'w': (x.get('w') or x.get('word') or '').strip(), 's': float(x.get('s', x.get('start', 0))),
             'e': float(x.get('e', x.get('end', 0)))} for x in d]


def units(chapters, shortest=5):
    """Sentences to look for; one too short to recognise alone joins its neighbour."""
    out = []
    for c in chapters:
        for b in c['blocks']:
            ss = S.sentences(b['text']); i = 0
            while i < len(ss):
                t = ss[i]
                while len(norm(t)) < shortest and i + 1 < len(ss):
                    i += 1; t += ' ' + ss[i]
                if len(norm(t)) < shortest and out and out[-1]['block'] == b['n']:
                    out[-1]['text'] += ' ' + t
                else:
                    out.append({'block': b['n'], 'text': t})
                i += 1
    return out


def align(a, b):
    """Edit distance of a against any prefix of b. -> (distance, tokens of b used, pairs)."""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j-1] + (a[i-1] != b[j-1]), D[i-1][j] + 1, D[i][j-1] + 1)
    j = min(range(m + 1), key=lambda k: (D[n][k], -k)); best = D[n][j]; used = j; i = n; pairs = []
    while i and j:
        if D[i][j] == D[i-1][j-1] + (a[i-1] != b[j-1]):
            if a[i-1] == b[j-1]: pairs.append((i-1, j-1))
            i -= 1; j -= 1
        elif D[i][j] == D[i-1][j] + 1: i -= 1
        else: j -= 1
    return best, used, pairs[::-1]


def tokens(ws):
    """The take's words as comparable tokens, each knowing its word."""
    return [(t, i) for i, w in enumerate(ws) for t in norm(w['w'])]


def find(unit, toks, ws, floor=0.6):
    """Every reading of one sentence in one take."""
    a = norm(unit); seq = [t for t, _ in toks]; hits = []
    if not a: return hits
    head = a[:4]
    for k in range(len(seq)):
        if sum(x in seq[k:k + 5] for x in head) < min(2, len(head)) or seq[k] not in a[:3]:
            continue
        d, used, pairs = align(a, seq[k:k + int(len(a) * 1.4) + 4])
        score = 1 - d / len(a)
        if score >= floor and pairs:
            i, j = toks[k + pairs[0][1]][1], toks[k + pairs[-1][1]][1]
            hits.append({'score': round(score, 3), 'i': i, 'j': j, 'in': ws[i]['s'], 'out': ws[j]['e'],
                         'said': ' '.join(w['w'] for w in ws[i:j + 1])})
    # of readings that overlap, keep the best
    keep = []
    for h in sorted(hits, key=lambda x: -x['score']):
        if all(h['i'] > k['j'] or h['j'] < k['i'] for k in keep): keep.append(h)
    return sorted(keep, key=lambda x: x['i'])


def pick(us, cands, switch=0.12, restart=0.05, order=0.001):
    """The cheapest chain of readings through the script, one per sentence.
    Leaving a take costs `switch`; jumping inside one costs `restart`."""
    prev, back = None, []
    for u, cs in zip(us, cands):
        row = []
        for c in cs:
            own = (1 - c['score']) - order * c['nth']
            if not prev:
                row.append((own, None)); continue
            best = None
            for pi, (pc, pcost) in enumerate(prev):
                if pc is None: move = 0
                elif pc['take'] != c['take']: move = switch
                elif c['i'] == pc['j'] + 1: move = 0
                else: move = restart
                t = pcost + move + own
                if best is None or t < best[0]: best = (t, pi)
            row.append(best)
        if not cs:
            # nobody has said it: carry the cheapest chain across the gap
            if prev:
                pi = min(range(len(prev)), key=lambda q: prev[q][1]); row = [(prev[pi][1], pi)]
            else: row = [(0, None)]
            back.append((row, [None])); prev = [(None, row[0][0])]
        else:
            back.append((row, cs)); prev = [(c, r[0]) for c, r in zip(cs, row)]
    chain, k = [], None
    for row, cs in reversed(back):
        if k is None: k = min(range(len(row)), key=lambda q: row[q][0])
        chain.append(cs[k]); k = row[k][1]
    return chain[::-1]


def segments(us, chain, takes, lead=0.12, tail=0.22):
    """Neighbouring sentences of one reading become one piece; a cut falls in the pause."""
    segs = []
    for u, c in zip(us, chain):
        if c is None: continue
        ws = takes[c['take']]
        if segs and segs[-1]['take'] == c['take'] and segs[-1]['j'] + 1 == c['i'] and segs[-1]['block'] == u['block']:
            g = segs[-1]; g['j'] = c['j']; g['text'] += ' ' + u['text']; g['score'] = min(g['score'], c['score'])
        else:
            segs.append({'block': u['block'], 'take': c['take'], 'i': c['i'], 'j': c['j'], 'text': u['text'], 'score': c['score']})
    for g in segs:
        ws = takes[g['take']]; s, e = ws[g['i']]['s'], ws[g['j']]['e']
        before = ws[g['i'] - 1]['e'] if g['i'] else 0
        after = ws[g['j'] + 1]['s'] if g['j'] + 1 < len(ws) else e + tail
        g['in'] = round(max(0, s - min(lead, max(0, s - before) / 2)), 3)
        g['out'] = round(e + min(tail, max(0, after - e) / 2), 3)
        g['words'] = [{'w': w['w'], 's': w['s'], 'e': w['e']} for w in ws[g['i']:g['j'] + 1]]
        del g['i'], g['j']
    return segs


def match(chapters, takes):
    us = units(chapters); cands = []
    toks = {k: tokens(v) for k, v in takes.items()}
    for u in us:
        cs = []
        for k in sorted(takes):
            for h in find(u['text'], toks[k], takes[k]): cs.append({**h, 'take': k})
        for n, c in enumerate(cs): c['nth'] = n
        cands.append(cs)
    return us, cands, pick(us, cands)


def report(us, cands, chain, own):
    miss = [u for u, c in zip(us, chain) if c is None]
    weak = [(u, c) for u, c in zip(us, chain) if c and c['score'] < 0.95]
    L = ['# Takes', '', f'{len(us)} sentences, {len(us) - len(miss)} found, {len(miss)} not yet said, {len(weak)} said differently.', '', '## To film again', '']
    L += [f'- block {u["block"]}: {u["text"]}' for u in miss] or ['Nothing.']
    L += ['', '## Said differently: keep, or film again', '']
    L += [f'- block {u["block"]}, {c["take"]} {c["in"]:.1f} s ({c["score"]:.0%}). Script: {u["text"]} Said: {c["said"]}' for u, c in weak] or ['Nothing.']
    if own: L += ['', "## The presenter's own words", '', 'Not in the script, so not matched. Find them after these blocks and add them to cut.json: ' + ', '.join(map(str, own)) + '.']
    L += ['', '## Every reading', '', '| Block | Sentence | Picked | Others |', '|---|---|---|---|']
    f = lambda c: f'{c["take"]} {c["in"]:.1f} s {c["score"]:.0%}'
    for u, cs, c in zip(us, cands, chain):
        L.append(f'| {u["block"]} | {u["text"][:60].replace("|", "/")} | {f(c) if c else "none"} | {"; ".join(f(x) for x in cs if x is not c)} |')
    return '\n'.join(L) + '\n'


def main(argv):
    if len(argv) != 2 or argv[0] not in ('transcribe', 'match'): raise SystemExit(__doc__)
    film, cfg, ch, _ = S.load(argv[1]); folder = film / 'takes'
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in VIDEO)
    if argv[0] == 'transcribe':
        from faster_whisper import WhisperModel
        model = WhisperModel(cfg.get('whisper', 'small'), device='auto', compute_type='int8')
        for p in files:
            out = p.with_suffix('.words.json')
            if out.exists(): print('kept', out); continue
            segs, _ = model.transcribe(str(p), language=cfg['language'], word_timestamps=True, condition_on_previous_text=False)
            ws = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for g in segs for w in g.words]
            out.write_text(json.dumps(ws, ensure_ascii=False)); print(out, len(ws), 'words')
        return 0
    takes = {p.name[:-len('.words.json')]: read_words(p) for p in sorted(folder.glob('*.words.json'))}
    if not takes: raise SystemExit('no takes/*.words.json: run transcribe first')
    us, cands, chain = match(ch, takes); segs = segments(us, chain, takes)
    name = {p.stem: str(p.relative_to(film)) for p in files}
    for g in segs: g['src'] = name.get(g['take'], g['take'])
    own = [b['n'] for c in ch for b in c['blocks'] if b['own']]
    (film / 'takes.md').write_text(report(us, cands, chain, own), encoding='utf-8')
    if (film / 'cut.json').exists():
        (film / 'cut.new.json').write_text(json.dumps(segs, ensure_ascii=False, indent=1)); print('cut.json is already there and may carry hand edits: wrote cut.new.json')
    else: (film / 'cut.json').write_text(json.dumps(segs, ensure_ascii=False, indent=1))
    print(f'{len(segs)} pieces, {sum(g["out"] - g["in"] for g in segs)/60:.1f} min, {sum(c is None for c in chain)} sentences to film again: takes.md')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
