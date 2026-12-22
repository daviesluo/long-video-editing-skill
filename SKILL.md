---
name: long-video-editing
description: >-
  End-to-end production of long presenter-led videos (YouTube, 16:9, about
  15 to 30 minutes: book films, essays, explainers) to a post-ready
  standard: choosing the subject, studying a reference channel, reading the
  source and logging every fact, the script and its first minute, title and
  thumbnail, filming a presenter at home and cutting them out, picking and
  cutting from many takes, designed pictures, sound, captions file and
  chapters, automated checks, independent reviews by sub-agents, the
  release and reading the retention curve afterwards. Load it before any
  work on a long video: a script, a title, a thumbnail, a filming guide,
  raw takes, an edit, a review or a release. For vertical videos of about a
  minute use a short-form skill instead. Works on Claude Code, Cursor,
  Codex or any tool with a shell.
---

# Long presenter-led films, post-ready

Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache
License 2.0, whose text is the LICENSE file beside this one. Keep this
line when you copy the file.

Version 0.1, December 2026. Copies of this file drift, so check this line
against the source, https://github.com/daviesluo/long-video-editing-skill.

This skill makes long horizontal films with a real person talking to
camera: 15 to 30 minutes, one argument, told through people, evidence and
designed pictures. The person who commissions the film is called the owner
below, the one on screen the presenter.

**Post-ready** means the owner finds nothing to fix. **Watched to the end**
is the other half: a long film that is correct and dull has failed.

`references/` has one file per stage, with the depth this page leaves out.
Read a stage's file before doing that stage. `toolkit/` is what a new
project starts from.

## The rules above all others

1. **The promise is one thing.** Title, thumbnail and first sentence say the
   same thing in three ways, and the film keeps it.
2. **The words come first, then the performance, then the pictures.** Each is
   approved before the next is begun, because each costs ten times the last.
3. **Nothing is said or shown that is not in the log**, read at its source.
4. **Whoever made it does not review it.** Script, rough cut and finished film
   are each seen by somebody new.
5. **Every requirement the owner states becomes a written rule in the same
   turn**, and the work in hand is searched for the same fault.
6. **Measure, then look and listen.** A tool finds the collision; only an eye
   finds the ugly picture. Neither replaces the other.
7. **Say what is not known.** Craft lore is labelled as lore, and replaced by
   the channel's own curves as they come.

## The stages

| # | Stage | What must be true at the end | Reference |
|---|---|---|---|
| 0 | Set up | the folder, the series' own file, the machine proved | `references/00-setup.md` |
| 1 | Subject and reference | a puzzle, a claim, a person; what works in the model and where ours is better, as a list | `references/01-subjects-and-reference.md` |
| 2 | Research and rights | the source read; a row for every claim; a basis for every picture | `references/02-research-and-rights.md` |
| 3 | Script | one argument; the first minute; something the viewer does; the case against | `references/03-script.md` |
| 4 | Title and thumbnail | who, what claim, why today, in two seconds at 168 px | `references/04-title-and-thumbnail.md` |
| | *Review one* | *a fact checker, then a cold viewer; all settled* | `references/10-review-and-agents.md` |
| 5 | Filming | a test minute approved, then everything in one light | `references/05-filming.md` |
| 6 | Takes and cut | a performance that plays without pictures; the pick-up list empty | `references/06-takes-and-cut.md` |
| | *Review two* | *the owner approves the rough cut* | |
| 7 | Picture | one world; every picture has a job and arrives on its word | `references/07-picture.md` |
| 8 | Sound | music by cue, not by the yard; -14 LUFS | `references/08-sound.md` |
| 9 | Finish | built in chapters; captions file; chapters; `qa.py` clean | `references/09-finish.md` |
| | *Review three* | *the exhaustive review finds nothing* | |
| 10 | Release and after | the owner publishes; the page read back; the curve written against the script | `references/11-release-and-after.md` |

`references/12-failure-catalogue.md` has what went wrong before and what
now catches it. Read it before any review.

## The parts most often got wrong

- **The first minute.** The strangest verified fact about what the title
  promises, in the first sentence. One sentence of introduction after it. The
  question by 40 seconds. "This is about you" by 90.
- **The thumbnail's words** assert the film's idea; the face says who; the
  person's own words or a bare fact carry the news. The title does not repeat
  them.
- **A real person** in a picture is used as photographed, never altered, never
  diagnosed, and every allegation travels with its denial.
- **The presenter** is large, lit from a window, clear of the frame's sides,
  with a microphone on. A test minute comes before the shoot.
- **The rough cut goes to the owner before any design.**
- **A sentence nobody would say** is rewritten, not defended.

## Commands

From the project's root (`toolkit/`, copied):

```sh
sh new-film.sh 01-slug                              # a film's folder
python tools/script.py plan|check|prompter films/01-slug
python tools/cover.py films/01-slug/thumbnail/cover.json
RVM=<model> python tools/matte.py check films/01-slug/takes/test.mp4
python tools/takes.py transcribe films/01-slug
python tools/takes.py match films/01-slug           # takes.md, cut.json
python tools/cut.py rough|captions|chapters films/01-slug
python tools/qa.py films/01-slug
```

## Sub-agents

| Name | Job | Tier |
|---|---|---|
| film fact checker | the script at its sources, and by ear | strongest |
| film cold viewer | the script and the promise, as three strangers | strongest |
| film reviewer | the finished file, everything | strongest |
| film chores | lists, counts, frames | cheapest |

At most three at a time, reused by message. The briefs are in
`references/10-review-and-agents.md`. Finding pictures and footage stays with
the main session.

## The project's own layer

The name, look, frames, voice, owner's decisions and posting habits of one
series live in the project, in one file beside this skill (`SERIES.md`), each
with its date. Read it with this page. Where the two disagree, the series'
file wins.
