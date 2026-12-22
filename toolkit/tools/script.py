#!/usr/bin/env python3
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
"""The script file: read it, check it, turn it into a teleprompter.

  python tools/script.py check    films/01-slug     every rule a machine can hold
  python tools/script.py prompter films/01-slug     out/teleprompter.txt
  python tools/script.py plan     films/01-slug     chapters, blocks, minutes, frames

The format is in templates/script.md. Everything before the first "## " is
notes to the crew. After it, each "## " is a chapter and each paragraph that
opens with a frame name ("**CLOSE.** words") is a block, one thing to film.
"""
import json, re, sys
from pathlib import Path

FRAME = re.compile(r'^\*\*([A-Z][A-Z ]*)\.\*\*\s*')
OWN = re.compile(r'\*\(her own words[^)]*\)\*|\*\(own words[^)]*\)\*', re.I)
REF = re.compile(r'\s*\[(\d+)\]')
DEFAULTS = {
    'pace_wpm': 150, 'minutes': [15, 26], 'chapter_minutes': 3.5, 'block_words': 110,
    'sentence_words': 32, 'presenter_frames': ['CHAIR', 'CLOSE', 'SPLIT', 'WORLD'],
    'presenter_share': 0.5, 'opening_words': 150, 'say': {}, 'opening_must_say': [],
    'spelling_not': [], 'credits': [], 'title': '', 'language': 'en',
}


def config(film):
    """series.json at the project's root, then the film's own film.json over it."""
    film = Path(film); c = dict(DEFAULTS)
    for p in (film.parent.parent / 'series.json', film / 'film.json'):
        if p.exists():
            c.update(json.loads(p.read_text(encoding='utf-8')))
    return c


def parse(text):
    """-> [{title, blocks: [{n, frame, text, notes, refs, own}]}]"""
    at = re.search(r'^## ', text, re.M)
    if not at:
        raise SystemExit('the script has no chapter ("## ...")')
    chapters, n = [], 0
    for sec in re.split(r'^(?=## )', text[at.start():], flags=re.M):
        if not sec.strip():
            continue
        head, _, rest = sec.partition('\n')
        ch = {'title': re.sub(r'^\d+\.\s*', '', head[3:].strip()), 'blocks': []}
        for para in re.split(r'\n\s*\n', rest):
            q = para.strip()
            if not q:
                continue
            m = FRAME.match(q)
            note = q.startswith('*') and not q.startswith('**') and q.endswith('*') \
                and not re.match(r'^\*\((beat|her own|own)', q, re.I)
            if m:
                n += 1
                ch['blocks'].append({'n': n, 'frame': m.group(1), 'raw': q[m.end():], 'notes': []})
            elif not ch['blocks']:
                raise SystemExit(f'"{ch["title"]}": words before the first frame name: {q[:50]!r}')
            elif note:
                ch['blocks'][-1]['notes'].append(' '.join(q.strip('*').split()))
            else:
                ch['blocks'][-1]['raw'] += '\n\n' + q
        chapters.append(ch)
    for ch in chapters:
        for b in ch['blocks']:
            b['refs'] = [int(x) for x in REF.findall(b['raw'])]
            b['own'] = bool(OWN.search(b['raw']))
            b['text'] = spoken(b['raw'])
    return chapters


def spoken(raw):
    """Only what is said aloud."""
    s = REF.sub('', OWN.sub('', raw))
    s = re.sub(r'\*\([^)]*\)\*', '', s)
    s = re.sub(r'\*+', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def words(s):
    return re.findall(r"[^\W_]+(?:[’'.,][^\W_]+)*", s)


def sentences(s):
    """Split at . ? ! followed by a space and a capital, a quote or a digit."""
    parts = re.split(r'(?:(?<=[.?!])|(?<=[.?!]["”’]))(?<!\b[A-Z]\.)(?<!Mr\.)(?<!Dr\.)(?<!Mrs\.)(?<!St\.)\s+(?=["“‘A-Z0-9])', s)
    return [p.strip() for p in parts if p.strip()]


def prompter(chapters, cfg, raw_title=''):
    out = [cfg['title'] or raw_title,
           'Say the block number, pause a second, then read. (beat) is a one-second pause.',
           'CAPITALS: lean on the word.']
    if cfg['say']:
        out.append(' '.join(f'{k}: {v}.' for k, v in cfg['say'].items()))
    for ch in chapters:
        out += ['', '=' * 46, ch['title'].upper(), '=' * 46]
        for b in ch['blocks']:
            t = REF.sub('', b['raw'])
            t = OWN.sub(lambda m: '[YOUR OWN WORDS: ' + re.sub(r'^\*\((?:her )?own words:?\s*|\)\*$', '', m.group(0), flags=re.I) + '. One true sentence, or skip it.]', t)
            t = re.sub(r'\*\(([^)]*)\)\*', r'(\1)', t)
            t = re.sub(r'(?<![\w*])\*([a-z]+)\*(?![\w*])', lambda m: m.group(1).upper(), t)
            t = re.sub(r'\*+', '', t)
            paras = []
            for q in re.split(r'\n\s*\n', t):
                ls = [x.strip() for x in q.split('\n')]
                # a list the presenter reads line by line keeps its lines
                paras.append('\n'.join(ls) if len(ls) > 2 and all(len(x) < 90 for x in ls) and
                             sum(x.endswith(('.', '?', '!')) for x in ls) >= len(ls) - 1 else ' '.join(ls))
            out += ['', f'--- {b["n"]:02d} ---', '\n\n'.join(paras).strip()]
    return '\n'.join(out) + '\n'


def check(chapters, cfg, verification=None, title=''):
    """-> (errors, warnings), each a list of sentences."""
    err, warn = [], []
    blocks = [b for c in chapters for b in c['blocks']]
    count = {b['n']: len(words(b['text'])) for b in blocks}
    total = sum(count.values()); wpm = cfg['pace_wpm']; mins = total / wpm
    lo, hi = cfg['minutes']
    if not lo <= mins <= hi:
        err.append(f'{total} words, {mins:.1f} min at {wpm} a minute: outside {lo} to {hi}')
    for c in chapters:
        m = sum(count[b['n']] for b in c['blocks']) / wpm
        if m > cfg['chapter_minutes']:
            warn.append(f'chapter "{c["title"]}" runs {m:.1f} min (limit {cfg["chapter_minutes"]})')
    for b in blocks:
        if count[b['n']] > cfg['block_words']:
            warn.append(f'block {b["n"]} is {count[b["n"]]} words: two things to film, not one')
        if not b['text'] and not b['own']:
            err.append(f'block {b["n"]} has no words')
        for s in sentences(b['text']):
            k = len(words(s))
            if k > cfg['sentence_words']:
                warn.append(f'block {b["n"]}: a sentence of {k} words: "{s[:60]}..."')
        for w in cfg['spelling_not']:
            if re.search(r'\b' + re.escape(w) + r'\b', b['text'], re.I):
                err.append(f'block {b["n"]}: "{w}" is spelled another way in this series')
    seen = sum(count[b['n']] for b in blocks if b['frame'] in cfg['presenter_frames'])
    if total and seen / total < cfg['presenter_share']:
        err.append(f'the presenter is on screen for {seen/total:.0%} of the words (at least {cfg["presenter_share"]:.0%})')
    opening = ' '.join(words(' '.join(b['text'] for b in blocks))[:cfg['opening_words']]).lower()
    for w in cfg['opening_must_say']:
        if ' '.join(words(w)).lower() not in opening:
            err.append(f'"{w}", promised by the title or thumbnail, is not in the first {cfg["opening_words"]} words')
    t = cfg['title'] or title
    if len(t) > 100:
        err.append(f'the title is {len(t)} characters (YouTube allows 100)')
    if verification is not None:
        rows, still_open = {}, []
        for line in verification.splitlines():
            m = re.match(r'^\|\s*(\d+)\s*\|(.*)', line)
            if m:
                cells = [x.strip() for x in m.group(2).split('|')]
                rows[int(m.group(1))] = cells
                if len(cells) > 1 and re.match(r'open\b', cells[1], re.I):
                    still_open.append(int(m.group(1)))
        used = {r for b in blocks for r in b['refs']}
        for r in sorted(used - set(rows)):
            err.append(f'[{r}] has no row in verification.md')
        for r in sorted(used & set(still_open)):
            err.append(f'[{r}] is still open in verification.md')
        for b in blocks:
            if re.search(r'\d', b['text']) and not b['refs']:
                warn.append(f'block {b["n"]} says a number and cites no row')
    return err, warn


def load(film):
    film = Path(film); text = (film / 'script.md').read_text(encoding='utf-8')
    m = re.match(r'^# (.+)', text)
    return film, config(film), parse(text), re.sub(r'^\d+:\s*', '', m.group(1)) if m else ''


def main(argv):
    if len(argv) != 2 or argv[0] not in ('check', 'prompter', 'plan'):
        raise SystemExit(__doc__)
    film, cfg, ch, title = load(argv[1])
    if argv[0] == 'prompter':
        (film / 'out').mkdir(exist_ok=True)
        p = film / 'out' / 'teleprompter.txt'
        p.write_text(prompter(ch, cfg, title), encoding='utf-8'); print(p)
        return 0
    if argv[0] == 'plan':
        t = 0; frames = {}
        for c in ch:
            k = sum(len(words(b['text'])) for b in c['blocks'])
            print(f'{int(t//60):02d}:{int(t%60):02d}  {k/cfg["pace_wpm"]:4.1f} min  {len(c["blocks"]):3d} blocks  {c["title"]}')
            t += k / cfg['pace_wpm'] * 60
            for b in c['blocks']:
                frames[b['frame']] = frames.get(b['frame'], 0) + len(words(b['text']))
        tot = sum(frames.values()) or 1
        print(f'{tot} words, {tot/cfg["pace_wpm"]:.1f} min;', ', '.join(f'{k} {v/tot:.0%}' for k, v in sorted(frames.items(), key=lambda x: -x[1])))
        return 0
    v = film / 'verification.md'
    err, warn = check(ch, cfg, v.read_text(encoding='utf-8') if v.exists() else None, title)
    if not v.exists():
        err.append('no verification.md')
    for w in warn:
        print('look  ', w)
    for e in err:
        print('FAIL  ', e)
    print(f'{len(err)} to fix, {len(warn)} to look at')
    return 1 if err else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
