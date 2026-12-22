# 0. Setting up a series

Copy `toolkit/` into a new repository. `pip install -r requirements.txt` for
the parts you will use; ffmpeg for all of them; Chrome for the thumbnail.
`sh new-film.sh 01-slug` makes a film's folder:

| Path | What | In git |
|---|---|---|
| `series.json` | pace, length, frames, spellings, delivery: the values all films share | yes |
| `films/<NN-slug>/film.json` | this film's title, readings, credits, chapter names | yes |
| `script.md`, `verification.md`, `takes.md`, `cut.json` | the words, their proof, the edit | yes |
| `description.txt`, `thumbnail/` | what goes up with it | yes |
| `source-book/` | the book the film is about: the owner's copy, and a README saying which chapters were read | README only |
| `reference/` | a film this one learns from: the film, its frames at full size, its transcript, and a README with its link and the terms | README only |
| `takes/`, `out/` | originals and renders | word times only |

Originals are the one thing that cannot be made again. Keep them in two
places, neither of them git, before anything is cut.

## The project's own layer

This skill holds what is true of any long presenter-led film. What is true of
one series goes in one file beside it (`SERIES.md`): the name, the promise, the
look, the presenter's frames, the owner's decisions with their dates and words.
Read both before any work.

- **Every requirement the owner states is written down in the same turn it is
  stated**: here if it would hold for any series, in the series' file if not.
  Then the film in hand is searched for the same fault. The owner should never
  have to say a thing twice.
- A later instruction replaces the earlier line; two that disagree are never
  both left standing.
- Keep a ledger in the project (what remains, how to set up the machine, what
  happened) so that a fresh session can go on from the repository alone.

## Prove the machine first

`sh bin/selftest.sh` in the skill's own folder. Then one minute of the real
presenter in the real room through `tools/matte.py check`, before the rest is
filmed (`05-filming.md`).
