# Voice guide for reader text

Read me when: you write or reword text that a reader of the book, a study guide or the curriculum sees.

Plan text and tool text use Simplified Technical English. Reader text does not. Reader text must sound like it belongs beside the author's own paragraphs.

## What the author sounds like

Read three or four original paragraphs of the chapter before you write. These habits show in all chapters:

- First person, and talks to "you". "I match against LDAP user data a ***lot***." "Note the *x*."
- Conversational openers and turns: "Well, actually, not much more than we've already seen." "Observe:" "So what happened?"
- Emphasis with bold italics on one word: `***NOT***`, `***that***`, `***lot***`. One per paragraph at most.
- Dry jokes and asides in parentheses. Scare quotes for a raised eyebrow: `But "12" seems "high."`
- Names things the reader will meet again ("person-like entities") and says "we will be digging into why later."
- Long sentences are fine. A list is used only for steps.
- Admits limits and opinions: "since that is muscle memory for me."

## Rules for added text

1. Keep the labels **Predict**, **Change** and **Check**, in bold, so a reader can find the exercise. Put them inside a sentence. Do not let a paragraph be only labels and fragments.
   - Weak: "**Predict** the three codes. **Change** `'Garcia Lopez'` to `'Lopez Garcia'`."
   - Better: "Before you run it, **predict** the three codes. Then **change** `'Garcia Lopez'` to `'Lopez Garcia'` and see which code moves. (Only one does. Why that one?)"
2. A DuckDB note says what changed from the original SQL Server form, and why the reader should care. Start it with "**DuckDB:**". Use the author's first person when the note tells of a choice: "I cut with `LEFT(zip, 5)` first, because ...".
3. Say what the reader will see before the fact, not after it. Ask a question the run will answer.
4. One aside or joke for each exercise at most. Do not force one. A plain sentence is better than a weak joke.
5. Do not explain what the next original paragraph already explains. Lead into it.
6. Do not use "simply", "just", "obviously" for a thing the reader has not done yet. Do not write "Note that" twice in one cell.
7. Do not write in the third person about the author or "the original book" where "I" is true. Write "this edition" only where the DuckDB edition differs.
8. No new facts. A voice pass changes how a sentence reads. It does not change a number, a name, a query or a result. If a fact in added text is wrong, repair it and record it as a defect.
9. Keep each code span, case ID, table name and number as it is.
10. Keep American spelling and the author's punctuation (the period goes inside the quotation marks).

## What you must not touch

- An original paragraph. `exercises/check_voice.py` fails if one changes without a row in `exercises/original-text/NN.tsv`.
- Code cells, `case('...')` calls, case files and expected results.
- Headings of the original book.

## Study guides and the curriculum

The guides and the curriculum are new documents with a second voice: a patient lab partner. Second person, short paragraphs, plain words, a little warmth. Jokes are rare. A guide can quote the book and can point at its jokes. It does not copy the book's long explanations.
