# long-video-editing

An agent skill for long films with a person talking to camera: YouTube,
16:9, about 15 to 30 minutes. It takes a session from "what should this be
about" to reading the retention curve after release, and ships with the
small tools that the job needs.

It is the long-form companion to
[video-editing](https://github.com/daviesluo/video-editing-skill), which
makes faceless vertical explainers of about a minute. They share a way of
working (facts logged, nothing sent before an independent review, every
requirement written down once) and almost no numbers.

## The problem

A long film fails in ways a short one cannot. Its opening talks about the
news for 75 seconds before it reaches its subject. Its thumbnail quotes a
line that only makes sense after minute four. Twenty minutes of performance
are filmed before anybody notices that an elbow leaves the frame. Forty
takes sit in a folder and nobody knows which sentence was never said.
Pictures are designed over a cut that then changes. Each of these costs days.
This skill puts a check in front of each.

## What is in here

| File | What it is |
|---|---|
| `SKILL.md` | The skill: the rules, the stages, the commands. A session reads it first. |
| `references/` | One file per stage: setup, subject and reference, research and rights, script, title and thumbnail, filming, takes and cut, picture, sound, finish, reviews with every brief, release and after, the failure catalogue. |
| `toolkit/tools/script.py` | Reads the script file; checks length, chapters, sentences, the presenter's share, the promise in the first minute, and that every claim has a closed row in the log; writes the teleprompter copy. |
| `toolkit/tools/takes.py` | Transcribes takes, finds every reading of every sentence, proposes the edit, lists what was said differently and what nobody has said yet. |
| `toolkit/tools/cut.py` | Builds the rough cut; writes the captions file with the script's own spelling at the takes' times; writes the chapters. |
| `toolkit/tools/cover.py` | Draws the thumbnail: cut-out person, a solid book, a torn slip, a headline; measures collisions; shows it at the sizes it is seen at. |
| `toolkit/tools/matte.py` | Says whether a take can be cut out cleanly, and cuts it out. |
| `toolkit/tools/qa.py` | Checks the finished file and everything that goes up with it. |
| `toolkit/templates/` | Script, log, filming guide, description, thumbnail, book notes. |
| `bin/selftest.sh` | Checks the package, its hygiene and its tools, end to end, on a small film it makes itself. |

## Install

Clone it and open it with your tool. Claude Code finds
`.claude/skills/long-video-editing/SKILL.md`; Cursor, Codex and others find
the same file under `.agents/`. Both point at `SKILL.md`.

To use it in your own project, copy the folder in, point your tool at
`SKILL.md`, and start the project from the toolkit:

```sh
cp -r path/to/long-video-editing-skill/toolkit/. my-series/
cd my-series && pip install -r requirements.txt
sh new-film.sh 01-first-film
```

## Requirements

Python 3.10 or newer and ffmpeg for most of it. Chrome or Chromium and Pillow
for the thumbnail. faster-whisper for transcription, or any recogniser that
gives word times. For cutting out the presenter, the Robust Video Matting model
as an ONNX file, which you fetch yourself (it is under GPL-3.0 and is not part
of this package).

## What it does not do

It does not animate the pictures: use the tool you know (Remotion, After
Effects, a browser), with the rules in `references/07-picture.md`. It does not
publish. It does not judge a performance, a joke or a likeness; it says who
should. It is not legal advice.

## Version, and how far it has been tried

**0.1, December 2026.** Written while making the first films of a series of
long films about books, and changed as they are made.

- **Used on a real film:** subject, reference study, research and log, script,
  both script reviews, title and thumbnail.
- **Tried on test material:** the cut-out (stock footage of a person at a
  desk), choosing takes (a simulated reading of a real 3,900-word script with
  slips and restarts), the rough cut, captions, chapters and the final checks
  (the self-test's own film).
- **Not yet used on a finished film:** filming, picture, sound, finish and
  release. Those pages are built on the short-form skill's practice, the
  reference study and the platform's own pages, and will change first.

Licensed under the Apache License 2.0. Copyright 2026 Zheng Luo (Davies Luo).
