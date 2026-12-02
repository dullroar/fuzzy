# Voice review

Date: 2026-12-01. Reviewer: the operator model that directs the loop (not a person). The owner has not read the text yet.

## What was read

- Two added paragraphs from each of the 15 chapters, chosen at random, next to the original text, plus the before and after pairs that each of the eight operator voice passes reported (chapters 00, 01, 05, 06, 08, 10, 12, 14).
- A scan of all 345 added paragraphs for the mechanical rules of `voice.md` (third person about the author, "simply", "obviously", paragraphs made only of labels).
- The first half of study guide 10, the word counts of all 14 guides, and the week table of the curriculum.

## Findings

- Chapters 00, 01, 05, 06, 10 and 14 had no voice pass after the chapter steps, and chapters 08 and 12 had less than half. The cause: the loop agents can not edit notebook files. Steps `25-voice-NN` and `exercises/check_voice_record.py` were added, and operator agents did the passes. Each chapter now has a record `exercises/cases/NN/voice.md`.
- The added text now reads as sentences in the first person, with the bold labels inside them. Jokes are few and light. No changed number, case ID or code span was found. The scan found no rule break in added text.
- One repair by the reviewer: chapter 10, the paragraph before case `NB10-C014` asked for a prediction and gave the counts in the same sentence. The counts now come after "come back here".
- The guides use the second voice of `voice.md` (short paragraphs, plain words) and do not repeat the chapter.

## For the owner

- The voice is closer to the book, but it is still an imitation. Chapters 02 and 10 have the most added text and are the best places to judge it.
- Chapter 12: the original text says 27 import rows and 67% perfect matches. The checked-in data gives 19 of 27, which is 70%. An added note tells the reader to trust the query. The original number is not changed.
- Small first-person claims were added where a DuckDB note tells of a choice ("I left the error in on purpose", "I cut with `LEFT(zip, 5)` first"). Remove them if they do not sound like you.

approved-on: 2026-12-01
