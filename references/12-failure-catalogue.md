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
| Quotation marks were added to a slip and its first line touched the paper's edge; the tool measured the slip and not the words on it | Words are measured inside their paper | `cover.py`, the self-test |
| Eleven drafts were polished for words while nearly half of the film was the presenter in a chair with nothing beside them, and nineteen stretches of 47 s or more had no picture named | The picture plan is reviewed with the words, against the shares in the plan | `script.py plan` and `check` (`bare_seconds`) |
| A passage said "he'd lost his son in a duel" before saying a duel was coming, and "he" was the wrong man | A cold reader asks of every "he", "she", "they": who was named last? | the last review |
| A bridge promised the answer to one question and the next eight minutes answered another | A bridge names what the next chapter gives | the last review |
| The owner was sent the crew's script file and could not follow it | A clean version in the owner's language | `03` |
| A test with the viewer's own hand gave the wrong result to one kind of viewer; another had no line for those who gave the most | The test is worked through for every possible answer | the last reader |
| The title asked why somebody could not do a thing; the film showed somebody else doing it and never said why | The question is answered in one sentence near the end | cold viewer, the last reader |
| An objection was presented as the film's; the author makes it himself three paragraphs after the passage quoted | Search the source for the objection first | the last reader |
| A sworn answer that was true was followed by "there's a footnote", and explained 21 minutes later: the first 48 seconds could be posted as an accusation of perjury | What makes it true is said at once, in words | the last reader |
| An author's confession about one subject was used as if he conceded another | A line keeps the subject it had | fact checker |
| A hat floated down a river, as a joke, a minute and a half after five deaths at sea | The minutes after a death are searched, pictures too | the last reader |
| The key quotation was in quotation marks in one outlet's sub-heading only | Find it inside a full quotation, or report it | the last reader |
| A pronunciation note read as another word, one line before that word was an insult | Notes are read aloud too | the last reader |
| A law was quoted in the present tense; the act named one block earlier had amended that very section a month before | Laws, prices and posts are read as they stand today, and quoted to the end of the clause | the last reader |
| "Who would save 28 cents" was said of what a thing lost, not of what stopping it saves | A figure keeps the name its source gives it | the last reader |
| The first cut named in the notes would have left the person in the title away for nearly nine minutes | Every planned cut is timed before it is planned | the last reader |
| Thumbnail words that were the book's claim read, beside a large face, as a verdict on that person | Read the words once more as an accusation; make the thing they are about the second largest thing in the picture | the last reader |
