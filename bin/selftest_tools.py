# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
"""The tools on small inputs whose right answer is known. Run by selftest.sh.
The last part makes a ten-second film with ffmpeg and takes it from takes to QA."""
import json, math, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent; TK = ROOT / 'toolkit'; sys.path.insert(0, str(TK / 'tools'))
import script as S, takes as T, cut as C, qa as Q, cover as V
n = [0, 0, 0]


def t(name, got, want=True):
    ok = got == want; n[0 if ok else 1] += 1
    print(f'  {"ok  " if ok else "FAIL"} {name}' + ('' if ok else f': got {got!r}, wanted {want!r}'))


def skip(name): n[2] += 1; print('  skip', name)


SCRIPT = '''# 01: A test

Notes nobody reads aloud.

## 0. Cold open

**CLOSE.** In 1998 the painter Ada Smith sold "nothing at all." Three days later, *he* came back. *(beat)* It cost 2,500 pounds. [1]

*A picture note, which is not spoken.*

**VO.** Nobody could explain it. She said she had simply been waiting for the rain. [2]

## 1. The end

**CHAIR.** You would have waited too.

**SPLIT.** You're filled with energy.
You talk fast.
You like the rain. [2]
'''
ch = S.parse(SCRIPT); b = [x for c in ch for x in c['blocks']]
t('chapters and blocks are found', ([c['title'] for c in ch], len(b)), (['Cold open', 'The end'], 4))
t('what is said leaves out notes, marks and references', b[0]['text'], 'In 1998 the painter Ada Smith sold "nothing at all." Three days later, he came back. It cost 2,500 pounds.')
t('references are kept with their block', [x['refs'] for x in b], [[1], [2], [], [2]])
t('a sentence that ends in a quotation keeps its closing mark', S.sentences(b[0]['text'])[0].endswith('all."'))
p = S.prompter(ch)
t('the prompter holds nothing but the words said', (' '.join(p.split()) == ' '.join(x['text'] for x in b), [m for m in ('(', '[', '*', '---', '==', 'Cold open') if m in p]), (True, []))
t('a pause is an empty line', 'he came back.\n\nIt cost' in p)
t('the prompter keeps a list line by line', "energy.\nYou talk fast.\nYou like" in p)
cfg = {**S.DEFAULTS, 'minutes': [0, 1]}
row = lambda i, s: f'| {i} | claim | {s} | source |\n'
t('a clean script passes', S.check(ch, cfg, row(1, 'Read') + row(2, 'Read'))[0], [])
t('an instruction inside the words fails', len(S.check(S.parse(SCRIPT.replace('You would have waited too.', '*(own words: what you would do)*')), cfg, row(1, 'Read') + row(2, 'Read'))[0]), 2)
t('a missing row fails', S.check(ch, cfg, row(1, 'Read'))[0], ['[2] has no row in verification.md'])
t('an open row fails', S.check(ch, cfg, row(1, 'Open') + row(2, 'Read'))[0], ['[1] is still open in verification.md'])
t('a promise missing from the opening fails', len(S.check(ch, {**cfg, 'opening_must_say': ['Ada Smith', 'the lawyer']})[0]), 1)
t('a stretch with no picture named is reported', [any('no picture named' in x for x in S.check(ch, {**cfg, 'bare_seconds': k})[1]) for k in (45, 1)], [False, True])
t('a film that is too short fails', len(S.check(ch, S.DEFAULTS)[0]), 1)
t('too little of the presenter fails', len(S.check(ch, {**cfg, 'presenter_frames': ['CHAIR']})[0]), 1)
t('numbers are compared as words', (T.norm('2,500'), T.norm('1998')), ('two thousand five hundred'.split(), 'one thousand nine hundred and ninety eight'.split()))
t('the distance to a prefix', T.align('a b c'.split(), 'a x c d'.split())[:2], (1, 3))


def read(texts, t0=0.0):
    ws = []
    for s in texts:
        for w in s.split():
            d = .1 + .04 * len(w); ws.append({'w': w, 's': round(t0, 3), 'e': round(t0 + d, 3)}); t0 += d + .05 + (.4 if w[-1] in '.?!"' else 0)
    return ws


s1 = S.sentences(b[0]['text']); s2 = S.sentences(b[1]['text']); s4 = b[3]['text']
A = read(['one', s1[0], 'Three days later, Three days later, he came back.', 'It cost 2,500 pounds.', 'two', s2[0], 'She said she had been waiting for something.'], 1)
B = read(['two', *s2, b[2]['text']], 1)
us, cands, chain = T.match(ch, {'a': A, 'b': B})
t('the good reading of a fluffed sentence is taken from the other take', chain[-3]['take'] if len(chain) > 2 and chain[-3] else None, 'b')
t('what nobody said is on the list', [u['text'] for u, c in zip(us, chain) if c is None], [s4])
segs = T.segments(us, chain, {'a': A, 'b': B})
t('a false start is left out', any('later, Three' in ' '.join(w['w'] for w in g['words']) for g in segs), False)
t('no piece runs into the words on either side', all(g['in'] >= max([w['e'] for w in {'a': A, 'b': B}[g['take']] if w['e'] <= g['words'][0]['s']], default=0) for g in segs))
tl = C.timeline(segs, 25); ws = C.timed_words(tl)
t('pieces land on whole frames, end to end', all(abs(x['t'] + x['frames'] / 25 - y['t']) < 1e-3 for x, y in zip(tl, tl[1:])))
t('captions show the script, not the recogniser', ' '.join(w['w'] for w in ws), ' '.join(u['text'] for u, c in zip(us, chain) if c))
cs = C.cues(ws)
t('captions: two lines of 42, in order, none overlapping', all(len(c['lines']) <= 2 and max(map(len, c['lines'])) <= 42 for c in cs) and all(x['e'] <= y['s'] for x, y in zip(cs, cs[1:])))
t('a long line breaks in balance', C.lines('And this is a line that has to break somewhere sensible'.split()), ['And this is a line that has', 'to break somewhere sensible'])
t('time codes', (C.stamp(3661.5), Q.seconds('01:01:01,500')), ('01:01:01,500', 3661.5))
t('good chapters pass', Q.check_chapters('00:00 A\n00:20 B\n00:40 C\n', 60), [])
t('bad chapters fail three ways', len(Q.check_chapters('00:05 A\n00:10 B\n', 60)), 3)
t('overlapping captions fail', len(Q.check_srt('1\n00:00:00,000 --> 00:00:02,000\na\n\n2\n00:00:01,000 --> 00:00:03,000\nb\n', 3)), 1)
t('text: a missing credit, a long title, a placeholder', len(Q.check_text('x' * 101, 'a [name]', '', ['Photo: B'])), 3)
box = lambda name, b, line=True: {'n': name, 'b': b, 't': line}
c = {'headline': [{'text': 'Two words', 'size': 220}], 'keep_clear': [{'name': 'the face', 'box': [1000, 0, 1500, 600]}]}
t('a clear thumbnail passes', V.judge([box('Two words', [60, 40, 900, 250])], c), [])
t('a headline on the face fails', V.judge([box('Two words', [60, 40, 1100, 250])], c), ['"Two words" runs into the face'])
slip = lambda right: {**box('the slip', [600, 650, 1500, 1000], False), 's': [['his words', right, 900]]}
t('words inside their slip pass, words at its edge fail', [len(V.judge([slip(r)], c)) for r in (820, 890)], [0, 1])
t('a line under the printed length fails', len(V.judge([box('Two words', [1300, 990, 1880, 1060])], c)), 1)
tail = [['r', 60, 40, 200, 250], ['y', 700, 40, 900, 250]]; low = box('the chair', [50, 215, 400, 700], False)
t('an object may stand beside the tail of a y, under the other letters', V.judge([{**box('Two words', [60, 40, 900, 250]), 'c': tail}, low], c), [])
t('an object under the tail itself fails', len(V.judge([{**box('Two words', [60, 40, 900, 250]), 'c': tail}, box('the chair', [650, 215, 950, 700], False)], c)), 1)
try:
    import numpy as np, matte as M
    a = np.zeros((90, 160)); a[20:, 40:120] = 1; l = np.full((90, 160), .5)
    t('a body inside the frame passes', M.verdict([M.judge(a, l)]), [])
    a2 = a.copy(); a2[40:, :60] = 1
    t('a body at the side of the frame fails', len(M.verdict([M.judge(a2, l)])), 1)
    t('an empty picture fails', M.verdict([M.judge(np.zeros((90, 160)))]), ['nobody was found in the picture'])
except ImportError: skip('the cut-out checks: no numpy')

if shutil.which('ffmpeg') and shutil.which('ffprobe'):
    with tempfile.TemporaryDirectory() as d:
        film = Path(d) / 'films/01-test'
        for x in ('takes', 'out', 'thumbnail'): (film / x).mkdir(parents=True)
        long = '\n\n'.join(f'## {i}. Part {i}\n\n**CLOSE.** ' + ' '.join(f'Sentence {w} of part {i} is here to be heard.' for w in ('one', 'two', 'three', 'four')) for i in range(3))
        (film / 'script.md').write_text('# 01: A film\n\n' + long); (film / 'verification.md').write_text('')
        (film / 'film.json').write_text(json.dumps({'min_height': 180, 'rough_size': [320, 180], 'minutes': [0, 9], 'credits': ['Photo: B'], 'longest_still': 30}))
        run = lambda *a: subprocess.run([sys.executable, '-B', *map(str, a)], capture_output=True, text=True)
        words = read([x for c in S.parse(long) for q in c['blocks'] for x in S.sentences(q['text'])], .5); end = words[-1]['e'] + 1
        (film / 'takes/a.words.json').write_text(json.dumps(words))
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'testsrc2=s=320x180:r=25:d={end}', '-f', 'lavfi', '-i', f'sine=f=300:r=48000:d={end}', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(film / 'takes/a.mp4')], check=True)
        r = [run(TK / 'tools/takes.py', 'match', film), run(TK / 'tools/cut.py', 'rough', film), run(TK / 'tools/cut.py', 'captions', film), run(TK / 'tools/cut.py', 'chapters', film)]
        t('takes to rough cut, captions and chapters', [x.returncode for x in r], [0, 0, 0, 0])
        for x in r:
            if x.returncode: print(x.stderr[-500:])
        L = json.loads((film / 'out/timeline.json').read_text()); want = sum(g['frames'] for g in L) / 25
        dur = lambda s: float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', 'stream=duration', '-of', 'csv=p=0', str(film / 'out/rough.mp4')], capture_output=True, text=True).stdout.split()[0])
        t('the rough cut is as long as its parts, sound and picture alike', (abs(dur('v') - want) < .05, abs(dur('a') - want) < .06), (True, True))
        t('hand edits to cut.json are never overwritten', run(TK / 'tools/takes.py', 'match', film).returncode == 0 and (film / 'cut.new.json').exists())
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(film / 'out/rough.mp4'), '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-2:LRA=7', '-ar', '48000', '-c:a', 'aac', '-movflags', '+faststart', str(film / 'out/final.mp4')], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=red:s=1280x720', '-frames:v', '1', str(film / 'thumbnail/a.jpg')], check=True)
        chs = (film / 'out/chapters.txt').read_text(); (film / 'description.txt').write_text('About it.\n\n' + chs + '\nPhoto: B\n')
        q = run(TK / 'tools/qa.py', film); t('the finished film passes its checks', q.returncode, 0)
        if q.returncode: print(q.stdout, q.stderr[-400:])
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(film / 'out/rough.mp4'), '-c:v', 'copy', '-af', 'volume=-20dB', '-ar', '44100', str(film / 'out/bad.mp4')], check=True)
        q = run(TK / 'tools/qa.py', film, 'out/bad.mp4').stdout
        t('a quiet film at the wrong rate, with its index at the end, fails for each', [x in q for x in ('LUFS', '44100', 'faststart')], [True] * 3)
else: skip('the film from takes to checks: no ffmpeg')
print('PY', *n); sys.exit(1 if n[1] else 0)
