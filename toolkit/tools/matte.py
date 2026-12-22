#!/usr/bin/env python3
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
"""The presenter cut out of an ordinary room.

  python tools/matte.py check films/01-slug/takes/test.mp4            before filming the rest
  python tools/matte.py cut   films/01-slug/takes/a.mp4 <in> <out> <folder>   RGBA frames of one piece

Uses the Robust Video Matting network as an ONNX file (rvm_mobilenetv3_fp32.onnx,
from its authors' releases; GPL-3.0, so it is fetched by the project and never
shipped with this toolkit): put its path in RVM. Needs onnxruntime, numpy, opencv.

`check` looks at eight moments of a take and says what the cut-out will suffer
from: a body that touches a side of the frame (a cut edge cannot be put back),
too little room above the head, soft edges, a face too dark or too bright.
"""
import os, sys
from pathlib import Path


def judge(alpha, luma=None):
    """alpha: h x w, 0 to 1. -> dict of measures"""
    import numpy as np
    h, w = alpha.shape; on = alpha > .5; cols, rows = on.any(0), on.any(1); m = {'share': float(on.mean())}
    m['left'] = float(on[:int(h * .9), 0].mean()); m['right'] = float(on[:int(h * .9), -1].mean())
    m['head'] = float(rows.argmax() / h) if rows.any() else 1.0
    m['soft'] = float(((alpha > .05) & (alpha < .95)).sum() / max(1, on.sum()))
    if luma is not None and rows.any():
        top = rows.argmax(); band = np.zeros_like(on); band[top + int(h * .06):top + int(h * .3)] = True
        m['face'] = float(np.median(luma[band & on])) if (band & on).any() else 0.0
    return m


def verdict(ms):
    bad = []; mean = lambda k: sum(m[k] for m in ms) / len(ms); worst = lambda k: max(m[k] for m in ms)
    if mean('share') < .08: return ['nobody was found in the picture']
    for k in ('left', 'right'):
        if worst(k) > .02: bad.append(f'the body touches the {k} side of the frame: move the camera back')
    if min(m['head'] for m in ms) < .03: bad.append('no room above the head')
    if mean('soft') > .12: bad.append(f'soft edges ({mean("soft"):.0%} of the body): more light, or a wall unlike the hair and clothes')
    if 'face' in ms[0]:
        if mean('face') < .25: bad.append('the face is dark: turn it to the window')
        if mean('face') > .88: bad.append('the face is burnt out: less light, or lock the exposure lower')
    return bad


class Matte:
    def __init__(self, path=None):
        import numpy as np, onnxruntime as ort
        path = path or os.environ.get('RVM')
        if not path or not Path(path).is_file(): raise SystemExit('set RVM to the path of rvm_mobilenetv3_fp32.onnx')
        self.np = np; self.s = ort.InferenceSession(str(path), providers=['CPUExecutionProvider']); self.r = [np.zeros([1, 1, 1, 1], np.float32)] * 4

    def __call__(self, bgr):
        np = self.np; x = bgr[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255
        d = np.array([min(1.0, 512 / max(bgr.shape[:2]))], np.float32)
        fg, a, *self.r = self.s.run(None, {'src': x, 'r1i': self.r[0], 'r2i': self.r[1], 'r3i': self.r[2], 'r4i': self.r[3], 'downsample_ratio': d})
        return fg[0].transpose(1, 2, 0)[..., ::-1], a[0, 0]


def main(argv):
    if not argv or argv[0] not in ('check', 'cut') or len(argv) != (2 if argv[0] == 'check' else 5): raise SystemExit(__doc__)
    import cv2, numpy as np
    v = cv2.VideoCapture(argv[1]); fps = v.get(cv2.CAP_PROP_FPS) or 25; total = int(v.get(cv2.CAP_PROP_FRAME_COUNT))
    if argv[0] == 'cut':
        a, z = int(float(argv[2]) * fps), int(float(argv[3]) * fps); out = Path(argv[4]); out.mkdir(parents=True, exist_ok=True)
        net = Matte(); warm = min(a, 8); v.set(cv2.CAP_PROP_POS_FRAMES, a - warm)   # the network needs a few frames to settle
        for i in range(-warm, z - a):
            ok, f = v.read()
            if not ok: break
            fg, al = net(f)
            if i >= 0: cv2.imwrite(str(out / f'{i:05d}.png'), np.dstack([fg * 255, al[..., None] * 255]).clip(0, 255).astype(np.uint8))
        print(out, max(0, z - a), 'frames'); return 0
    ms = []
    for k in range(8):
        net = Matte() if not k else net; net.r = [np.zeros([1, 1, 1, 1], np.float32)] * 4
        v.set(cv2.CAP_PROP_POS_FRAMES, int(total * (k + .5) / 8))
        for _ in range(4):
            ok, f = v.read()
            if ok: s = 960 / max(f.shape[:2]); g = cv2.resize(f, None, fx=s, fy=s) if s < 1 else f; _, al = net(g)
        if ok: ms.append(judge(al, cv2.cvtColor(g, cv2.COLOR_BGR2GRAY) / 255))
    if not ms: raise SystemExit('the take could not be read')
    bad = verdict(ms)
    for b in bad: print('FAIL  ', b)
    print(len(ms), 'moments looked at,', len(bad), 'to fix'); return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
