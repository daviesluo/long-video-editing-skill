# 3. The script

A long film is kept or lost in the writing. Nothing done later repairs a
chapter nobody needed.

## The argument first

Write one sentence: "People think ..., but ..., which means ...". Then the
chapters as questions, each one opened by the answer to the one before. If two
chapters can change places, there is no argument yet, only a list.

- 2,500 to 3,900 spoken words for 17 to 26 minutes at 150 a minute.
- Eight to ten chapters, most under three and a half minutes.
- **One object runs through the film** and carries the argument: it is shown in
  the opening, changes its meaning in the middle and is handed to the viewer at
  the end.
- **One chapter asks whether it is true**, with the critics by name and their
  best evidence. It comes after the viewer has started to believe.
- The idea is taken to **a second case** the source does not mention.
- **The title's question gets a plain answer near the end**, in a sentence that
  repeats the question. Facts that let a viewer work it out are not an answer.
  If the script cannot answer it, the research is not finished.
- **An objection is offered as the film's own only after the source has been
  searched for it.** Good authors have usually raised it themselves. Give their
  best answer, then say what is left of the objection.
- The end is a question with two decent answers, not a summary.
- **The request to subscribe is written like any other line.** After the
  question: what the channel does, in two or three short sentences; one request
  (not like, share and bell as well); a true reason; a joke that belongs to this
  film. No promise of how often films come, no figure the channel does not
  have. Whether the next film is announced is the owner's choice: ask once, and
  keep it in the series layer. There is no controlled test of wording or place;
  one creator who added a reasoned reminder in the first third reports twice the
  subscribers, so try that once there are regular viewers to remind.

## The first minute

Measured on student videos, the first 3 per cent loses more people than any
other stretch (36.6 per cent of sessions, Kim et al. 2014,
https://up.csail.mit.edu/other-pubs/las2014-juhokim-peaks.pdf). YouTube calls
half or more of the audience still there at 30 seconds above typical and says
that the opening has to match the title and thumbnail
(https://support.google.com/youtube/answer/9314415).

1. **The first sentence is the promise of the title and thumbnail**, as the
   strangest verified fact about it. If the title names a person, that person's
   name is in it. If the thumbnail shows their words, the presenter
   says those words.
2. **One sentence of introduction** straight after that first beat: the
   presenter's name, the channel's name, what happens here. Not before it, and
   no title card.
3. The two or three facts without which the story cannot be followed. Three
   attributions in a row are a news bulletin: keep one here and move the rest
   to where they are used.
4. The question, and the book or idea that answers it, by about 40 seconds.
5. "This is about you", with something to do, by about 90 seconds.

The best joke or the strangest detail of the whole film belongs in the first
minute. If it is at minute four, move it. The first draft's opening is almost
always the background; look for the film's real first line further down.

## Keeping them

- **Something the viewer does early** (a test, a guess, a choice) and gets
  back at the end. It must work without a pen and pay something at once. Work it
  through for every answer a viewer can give, the generous and the odd ones
  too: each gets a line, and none is told something false about itself.
- **A sum the viewer has to follow by ear** is done with one round number at a
  time and in the order the money moves, then read to somebody who has not seen
  it.
- Every chapter ends on a fact or a question that makes the next necessary,
  never on "now let's look at".
- After each hard idea, a person. After each story, one line saying what it
  proved.
- The person who brought the viewers in does not vanish for eight minutes.
  Bring them back, or say when they return.
- Name in the notes what goes first if the cut runs long, and what never goes.
  Take the cut on paper first: with it gone, is the person who brought the
  viewers in still never away for eight minutes?

## Written for the ear

Read it aloud, or have it read cold.

- One idea a sentence. Over 32 words is two sentences.
- Contractions, plain verbs, the presenter's own spelling and idiom. No phrase
  that nobody says.
- The name before the pronoun, in full the first time, and again when a chapter
  has passed. The author of the book is the usual victim: "he says" after any
  other man's name is that man.
- Attribute before the claim: "The Times reported that", not after it.
- A number arrives with something to hold it against, and one number a sentence.
- One joke a minute, never at the expense of somebody who was hurt. After a
  death, the next two minutes are searched for jokes, figures of speech and
  pictures that touch how it happened.
- **An unclear word is replaced, not explained.** A sentence the owner cannot
  follow at first hearing is rewritten, however good it looks.
- **Regional meanings**: check that a word does not mean something else to half
  the audience ("mad" is crazy in London and angry in Chicago).
- **Every line is finished and can be read as it stands.** No blank for the
  presenter to fill, no instruction, bracket, number or heading in the reading
  copy. A fact about the presenter is not invented either: write a line that is
  true of anybody ("I'm not telling you mine").

## Living people

- **Whatever makes a person's statement true is said in words, at once.** Not in
  small print, and not twenty minutes later.
- **Read each minute as a clip.** The opening, and every stretch that names a
  living person, will be cut out and posted alone: the sentence that keeps it
  fair has to be inside it, not on either side.
- Two people's names, or their pictures, are not set side by side if the
  second makes an accusation out of the first.
- A person's own line is not used as an admission about something else.

## The file

`templates/script.md`. A paragraph that opens with a frame name is a block, one
thing to film. Under it, in italics, what is on screen and on which word it
arrives. `tools/script.py plan` gives the times and the share of each frame,
`check` holds the rules a machine can hold, `prompter` writes the reading copy.

The pictures are part of the draft, not of the edit. Before a draft is called
finished, the shares are compared with the plan's and no stretch over 45
seconds is without a picture (`check` lists them): a script polished for its
words alone drifts into the presenter talking in a chair.

This file is for the crew. **The owner is not sent it**: its frame names, row
numbers and notes are noise to anybody else. The owner gets the reading copy,
and a clean version to judge it by: chapters and times, the words, what is on
screen in plain language, and a translation if the owner thinks in another
language than the film's.

Two independent readers see it before anybody films it (`10-review-and-agents.md`).

**Where there is a reference film, the finished draft is read against its full
transcript**, section by section: which of the two does it better, and what of
its material is worth having. Whatever comes over is checked at the source
first (a retelling adds details the book does not have), rewritten in this
film's voice, and paid for with a named cut. The film's `verification.md` lists
what was taken and what was left out, with the reasons. The list of what was
left out goes to the owner with the script: scenes from the subject's own life
(an accident, a brother or sister, the others who did the same) are often what
the owner wants back, because they are what a viewer remembers. After a round of
additions the audit is run again: new passages are where the errors are.
