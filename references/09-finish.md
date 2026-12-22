# 9. Building, captions and delivery

## Build it in chapters

A twenty-minute film is rendered as **chapters that can be redone alone**: a
correction in minute twelve must not cost the other nineteen.

- Each chapter is one composition with its own list of cues, tied to words in
  `out/timeline.json`.
- All chapters share size, frame rate, codec settings and colour, so that they
  join without encoding again. Compare the frames on both sides of each join.
- Work at half size. Before the full render: stills at every cue, a half-size
  run of each chapter watched with sound, every on-screen word read, every fault
  found fixed in one round. Then render once.
- Say what a heavy step costs (hours, credits) before starting it.

## Captions

- A **file**, not burnt in: the viewer can turn it off, search it and have it
  translated. YouTube's automatic captions will get the names wrong.
- `cut.py captions` puts the script's own spelling at the times the words were
  said: two lines of at most 42 characters, broken at the sense. Read all of it
  once against the film: the presenter's own words and changed lines are not in
  the script.
- If the picture carries words that matter and are not spoken, they are spoken,
  or the caption gives them.

## Chapters

`cut.py chapters`. YouTube wants the first at 00:00, at least three, and none
under ten seconds (https://support.google.com/youtube/answer/9884579). Their
names are read before the film is: a name that raises a question, not "Part 2"
and not the answer.

## The file

- H.264 or better, 16:9, the frame rate it was filmed at, 48 kHz AAC, index at
  the front. At 2160 lines about 35 to 45 Mbps, at 1080 about 8
  (https://support.google.com/youtube/answer/1722171). Filming in 4K and
  delivering at 2160 is worth it even for paper and faces: the platform
  compresses it less.
- The last 5 to 20 seconds can carry the end screen
  (https://support.google.com/youtube/answer/6388789). Leave its half of the
  picture calm and keep talking until it appears.

`tools/qa.py films/<slug>` checks the file, loudness, black and frozen
stretches, silences, captions, chapters, title, description, credits and
thumbnails. What it lists under "look" is looked at, one by one.
