# 12. The failure catalogue

What went wrong, what it taught, and where it is now caught. Add to it in the
same turn that a fault is found.

| What happened | Rule | Caught by |
|---|---|---|
| A presenter in a small circle was reported as a drawing, from small stills | People and type are judged at full size | `01` |
| The script opened with 75 seconds of news before the film's own subject; two of three imagined viewers had gone | Promise first, one attribution, the question by 40 seconds | cold viewer, `script.py check` (`opening_must_say`) |
| The best joke stood at 3:41 | The strangest detail belongs in the first minute | cold viewer |
| A list for the viewer to score needed a pen and paid nothing for twenty minutes | It works in the head and pays at once | cold viewer |
| The thumbnail quoted a line nobody could place | Who, what, why today | `04` |
| Its replacement gave the news and lost the theme | The words carry the film's claim | `04` |
| The next gave the theme and lost the event that led into it | If the film rides the news, title, thumbnail and first sentence show it | `04` |
| Title and thumbnail said the same sentence | One asserts, the other asks | `04` |
| "A bit mad" beside a frowning man reads as angry in American English | Check regional meanings | `03` |
| A thumbnail with nothing of the channel in it: any channel could have made it | One object of the series' own, every time | `04` |
| That object and the book on it were tilted for liveliness and looked like a mistake | Straight and front on, depth from the camera's height | `04` |
| A headline's box was said to hit an object that only the tail of a "y" reached down beside | Collisions are measured letter by letter | `cover.py`, the self-test |
| No introduction, on the theory that greetings lose viewers | One sentence, after the first beat | `03` |
| A printed average did not follow from the five scores beside it | Recompute | fact checker |
| Two good sources told one story differently | Say so, and give both | `02` |
| A famous anecdote turned out to come from an enemy's joke | Trace a story to its first appearance | fact checker |
| A dark jacket against a dark wall lost its edge | A test minute, checked | `matte.py check` |
| Closing quotation marks disappeared from captions where a quotation ended a sentence | Shown words equal the script's words | the self-test |
| A headline ran under the hair at full size and was not seen at a glance | Measured collisions, then eyes | `cover.py` |
| Words of the owner were remembered in one place and broken in another | Written down in the same turn, then searched for | `00` |
| The reading copy had two blanks marked "your own words", block numbers and stage directions; the owner wanted something to read straight out | Only words to be said | `script.py check` and `prompter`, the self-test |
| The owner was sent the crew's script file and could not follow it | A clean version in the owner's language | `03` |
