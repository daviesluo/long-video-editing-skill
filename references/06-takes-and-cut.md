# 6. From takes to a performance

The film is cut as **sound first**: the presenter's performance, end to end,
has to hold without a single picture. Pictures laid over a weak performance
hide it for a week and then have to be laid again.

1. **Copy the originals twice** before touching them.
2. `takes.py transcribe`: word times for every take.
3. `takes.py match`: every reading of every sentence, scored against the
   script. It proposes a chain, keeps to one take where it can, and writes
   `takes.md` with what was said differently and **what nobody has said yet**.
4. **Listen to the choices.** The score knows the words, not the performance.
   For each block hear at least the two best readings and take the one that
   means it: the thought arriving, the small smile, the right word leaned on. A
   perfect reading that sounds read loses to a warm one with a stumble that can
   be cut.
5. Change `cut.json` by hand. Once it exists, `match` never overwrites it.
6. `cut.py rough`, and **send the rough cut to the owner before any design**.
   Say what it is: no pictures, no music, and what is wanted (pace, cuts,
   missing lines).
7. The pick-up list goes to the presenter in one message, once, with the light
   and clothes to match.

## Cutting speech

- Cut in the pause, never in a breath. Keep the breath that starts a thought;
  take out the one in the middle of it.
- Tighten to the presenter's own good pace. Not every gap: a joke needs its
  silence, and so does a hard fact.
- Two pieces of one take in the same frame jump. Hide the join with a change of
  frame (CHAIR to CLOSE, at least a third larger), a picture, or nothing at all
  if the head did not move.
- The change of frame falls on a change of thought, not on a clock.
- After any change, run `cut.py captions` and `chapters` again: both come from
  the edit's times.
