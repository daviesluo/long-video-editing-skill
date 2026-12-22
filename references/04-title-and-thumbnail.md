# 4. The title and the thumbnail

They are designed **before the script is finished**, because the first sentence
has to keep their promise, and they are designed together, because they are
seen together.

## What each one does

| | Does | Does not |
|---|---|---|
| The words on the picture | **assert the film's idea** as one spoken sentence with a sting in it, nine words at most | report the news, name the book, ask to be decoded |
| The face or object | say **who or what it is about** at a glance | stand for a type of person |
| The news, if there is any | appear as **a verified fact or the person's own words**, on a slip, a page, a date | as gossip, or as a claim of ours |
| The title | ask or explain **why**, name the person people search for, then the source | repeat the thumbnail's words |

A study of 80 titles and thumbnails of one successful channel of book films
(2026) found the same division: the thumbnail's words were the book's claim,
the picture acted it out as one staged joke, one word was far larger than the
rest; 58 of the 80 titles held a question, 74 named the book.

Three failures from one afternoon, each of which passed every check of layout:

1. A quotation from the film's best scene. Nobody outside the film could tell
   what it was about. **A line that needs the film to be understood is not a
   thumbnail line.**
2. The size of the day's news. It said who, and nothing about the film's idea.
   **It must carry the theme.**
3. The theme, well put, with no trace of the event that everybody was talking
   about and that opened the film. **If the film rides the news, title,
   thumbnail and first sentence all show it.**

So the test has three questions, asked of a stranger who sees it for two
seconds: Who is it about? What does it claim? Why today?

## The picture

- 16:9, 1920x1080 or more. Judged first at **168 px wide**, where most people
  meet it, then at 400, then full size.
- One person, cut out large, the face untouched. One solid object: if the film
  is about a book, **the real cover on a real volume with its thickness and
  pages**, drawn in perspective, not a flat rectangle.
- **One object of the series' own** in every thumbnail, the same each time, with
  the film's subject placed in or on it. It comes from the series' name or
  promise, is built once as a real model so that it can be lit, turned and
  reused, has one odd detail that is its own, and keeps its colour while the
  grounds change. Test it without the channel's name beside it: could it belong
  to anybody else?
- Objects stand straight and face the viewer unless the tilt means something. A
  camera a little above gives them their depth.
- One ground colour with a slow pattern, two colours of type. The largest word
  at least 200 px of 1080.
- Nothing that matters in the bottom right corner: the length is printed there.
- Headline clear of the hair, slips clear of the chin.
- The person is not made to look ill, drunk, guilty or ridiculous, and the
  words beside the face are read once more as an accusation: "is this sentence,
  next to this person, true?"

`tools/cover.py` draws all of this from `thumbnail/cover.json`, prints the
small sizes and refuses collisions. Then look at it.

## The title

- At most 100 characters; the first 50 carry it, because lists cut the rest.
- The searched name first, then the promise, then the source after a bar.
- A sentence somebody would say. No colon chains, no capitals for emphasis.
- Offer the owner two or three, with one recommended and why. When one is
  picked, delete the others from the project.

YouTube can test up to three titles and thumbnails against each other and picks
by watch time (https://support.google.com/youtube/answer/13861714). Prepare the
second pair before release day. A change to either during the test stops it.
