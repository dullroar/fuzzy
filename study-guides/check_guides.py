#!/usr/bin/env python3
"""Check the study guides and the curriculum.

Run me when: you write or change a study guide, `study-guides/README.md` or
`docs/curriculum.md`, and before you finish a guide step.

    python3 study-guides/check_guides.py 03           one guide
    python3 study-guides/check_guides.py --all        all 14 guides and the README table
    python3 study-guides/check_guides.py --curriculum docs/curriculum.md and its links

The rules come from `plans/container-course/guide-template.md` and
`plans/container-course/curriculum-outline.md`.

Conventions that the check needs:
  * A guide exercise is a `### Exercise N: <title>` heading inside `## Exercises`.
  * A self-check question is a numbered list item (`1.`) inside `## Self-check`.
  * `study-guides/answers/NN.md` has a heading `Exercise N` for each exercise and a
    heading `Self-check N` for each question, at level 2 or 3.

Standard library only. Exit code 0 means pass, 1 means at least one rule failed.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parent.parent

# Chapter number: (file stem, chapter title, core question)
GUIDES = {
    "01": ("01-select-review", "A SELECT Review",
           "What does a query promise about rows and their order, and what does it leave to chance?"),
    "02": ("02-functions", "Function Junction",
           "Which function changes a value, which changes only its shape, and what does NULL do to each?"),
    "03": ("03-names", "Names, Names, Names",
           "When are two names the same person?"),
    "04": ("04-locations", "Location, Location, Location",
           "Which part of an address names a place, and which part is only spelling?"),
    "05": ("05-email", "Email",
           "Which parts of an email address matter for a match?"),
    "06": ("06-phone-numbers", "Phone Numbers",
           "What is left of a phone number when you keep only the digits?"),
    "07": ("07-dates", "Dates, Dates, Dates",
           "Which date did the text mean?"),
    "08": ("08-bad-characters", "Bad Characters",
           "Which characters are in the field that you can not see?"),
    "09": ("09-orthogonal-data", "Orthogonal Data",
           "Which independent fields can confirm a match, and which can reject one?"),
    "10": ("10-scoring", "The Big Score",
           "How do weights turn weak signals into a decision, and where is the threshold?"),
    "11": ("11-data-quality", "Data Quality, or GIGO",
           "How do you measure the dirt before you match?"),
    "12": ("12-pipeline", "Tying It All Together",
           "Does the whole pipeline find the right pairs, and can you explain each one?"),
    "13": ("13-code-is-data", "Code Is Data Too",
           "When is a query result the next query?"),
    "14": ("14-data-model", "Data Model",
           "What in the model makes matching possible, and what makes it hard?"),
}

SECTIONS = [
    "What this guide is for",
    "Before you begin",
    "The matching problem",
    "The rule to identify",
    "Trace one pair",
    "Compare the designs",
    "Exercises",
    "Failure modes and boundaries",
    "Dialect notes",
    "Connections",
    "Self-check",
]

CURRICULUM_HEADINGS = [
    (1, "Curriculum"),
    (2, "Who this is for"),
    (2, "What you will be able to do"),
    (2, "How every week works"),
    (3, "How much to do"),
    (2, "Week by week"),
    (2, "The capstone"),
    (2, "Assessment"),
    (2, "If you get stuck"),
    (2, "Scope"),
]

MIN_WORDS, MAX_WORDS = 1200, 2200
MIN_EXERCISES, MIN_QUESTIONS = 3, 4

PERSONAL_PATH = re.compile(r"(/home/|/Users/|[A-Za-z]:\\Users\\|(?<![\w.])~/)")
LINK = re.compile(r"\]\((<[^>]*>|[^)\s]*)(?:\s+\"[^\"]*\")?\)")
CASE_ID = re.compile(r"SG\d{2}-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def unfenced_lines(text):
    """Yield (line number, line) for each line outside a code fence."""
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if not fenced:
            yield number, line


def headings(text):
    """(level, title, line number) for each heading outside a code fence."""
    found = []
    for number, line in unfenced_lines(text):
        match = HEADING.match(line)
        if match:
            found.append((len(match.group(1)), match.group(2), number))
    return found


def section_body(text, title, level=2):
    """The lines under the heading `title` up to the next heading of the same or higher level."""
    lines = []
    inside = False
    for _number, line in unfenced_lines(text):
        match = HEADING.match(line)
        if match:
            if inside and len(match.group(1)) <= level:
                break
            if len(match.group(1)) == level and match.group(2) == title:
                inside = True
                continue
        if inside:
            lines.append(line)
    return lines


def link_targets(text):
    """Relative link targets of the text, outside code fences. Web and anchor links are skipped."""
    targets = []
    for _number, line in unfenced_lines(text):
        for raw in LINK.findall(line):
            target = raw[1:-1] if raw.startswith("<") else raw
            if not target or target.startswith("#") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
                continue
            targets.append(target)
    return targets


def resolve(base_file, target):
    path = unquote(target.split("#", 1)[0])
    return (Path(base_file).parent / path).resolve()


def check_links(path, text, errors):
    for target in link_targets(text):
        if not resolve(path, target).exists():
            errors.append(f"{path.name}: the link '{target}' does not resolve")


def find_notebook(root, nn):
    found = sorted(Path(root).glob(f"{nn}-*.ipynb"))
    return found[0] if found else None


def read(path, errors, label):
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        errors.append(f"{label}: file '{path}' is missing")
        return None


def check_guide(nn, root):
    """Return the list of rule failures for the guide of chapter `nn` under `root`."""
    root = Path(root)
    errors = []
    if nn not in GUIDES:
        return [f"{nn}: not a chapter with a guide (use 01 to 14)"]
    stem, title, question = GUIDES[nn]
    path = root / "study-guides" / f"{stem}.md"
    text = read(path, errors, f"guide {nn}")
    if text is None:
        return errors
    name = path.name

    # Front of the file
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines or not re.fullmatch(rf"# Study guide {nn}: .+", lines[0]):
        errors.append(f"{name}: the first line must be '# Study guide {nn}: <chapter title>'")
    elif lines[0] != f"# Study guide {nn}: {title}":
        errors.append(f"{name}: the title must be '# Study guide {nn}: {title}'")
    if len(lines) < 2 or lines[1] != f"*Core question:* {question}":
        errors.append(f"{name}: the second line must be '*Core question:* {question}'")
    front = "\n".join(lines[:4])
    chapter = re.search(r"Chapter: \[[^\]]+\]\((\.\./[^)\s]+\.ipynb)\)", front)
    if not chapter:
        errors.append(f"{name}: the front must have a 'Chapter: [title](../NN-name.ipynb)' link")
    else:
        notebook = find_notebook(root, nn)
        target = resolve(path, chapter.group(1))
        if not target.exists():
            errors.append(f"{name}: the chapter link '{chapter.group(1)}' does not resolve")
        elif notebook is None or target != notebook.resolve():
            errors.append(f"{name}: the chapter link must point at the notebook of chapter {nn}")
    if f"Answers: [answers/{nn}.md](answers/{nn}.md)" not in front:
        errors.append(f"{name}: the front must have 'Answers: [answers/{nn}.md](answers/{nn}.md)'")

    # The eleven headings, in order
    found = [title_ for level, title_, _n in headings(text) if level == 2]
    if found != SECTIONS:
        missing = [s for s in SECTIONS if s not in found]
        detail = f"missing: {', '.join(missing)}" if missing else "wrong order or extra '##' headings"
        errors.append(f"{name}: the '##' headings must be the eleven of the template in order ({detail})")

    # Length
    words = len(text.split())
    if not MIN_WORDS <= words <= MAX_WORDS:
        errors.append(f"{name}: {words} words; the guide must have {MIN_WORDS} to {MAX_WORDS}")

    # Links and personal paths
    check_links(path, text, errors)
    if PERSONAL_PATH.search(text):
        errors.append(f"{name}: a personal path is in the text")

    # Exercises and questions
    exercise_lines = section_body(text, "Exercises")
    exercises = [line for line in exercise_lines if line.startswith("### ")]
    numbers = []
    for line in exercises:
        match = re.match(r"### Exercise (\d+)\b", line)
        if not match:
            errors.append(f"{name}: an exercise heading must read '### Exercise N: <title>' ('{line}')")
        else:
            numbers.append(int(match.group(1)))
    if numbers and numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"{name}: the exercises must be numbered 1 to {len(numbers)} in order")
    if len(exercises) < MIN_EXERCISES:
        errors.append(f"{name}: {len(exercises)} exercises; the guide needs at least {MIN_EXERCISES}")
    questions = [line for line in section_body(text, "Self-check") if re.match(r"\d+\.\s", line)]
    if len(questions) < MIN_QUESTIONS:
        errors.append(f"{name}: {len(questions)} self-check questions; the guide needs at least {MIN_QUESTIONS}")

    # Answer file
    answers_path = root / "study-guides" / "answers" / f"{nn}.md"
    answers = read(answers_path, errors, f"answers {nn}")
    if answers is not None:
        titles = [t for level, t, _n in headings(answers) if level in (2, 3)]
        for kind, count in (("Exercise", len(exercises)), ("Self-check", len(questions))):
            for number in range(1, count + 1):
                if not any(re.match(rf"{kind} {number}\b", t) for t in titles):
                    errors.append(f"answers/{nn}.md: no heading '{kind} {number}'")
        if PERSONAL_PATH.search(answers):
            errors.append(f"answers/{nn}.md: a personal path is in the text")
        check_links(answers_path, answers, errors)

    # Cases
    cases_path = root / "study-guides" / "cases" / nn / "cases.json"
    cases_text = read(cases_path, errors, f"cases {nn}")
    if cases_text is not None:
        try:
            data = json.loads(cases_text)
            ids = [case["id"] for case in data["cases"]]
        except (ValueError, KeyError, TypeError):
            errors.append(f"cases/{nn}/cases.json: not a case file (need a 'cases' list of objects with an 'id')")
            ids = None
        if ids is not None:
            for case_id in ids:
                if not case_id.startswith(f"SG{nn}-"):
                    errors.append(f"cases/{nn}/cases.json: case '{case_id}' must start with SG{nn}-")
                if case_id not in text and (answers is None or case_id not in answers):
                    errors.append(f"cases/{nn}/cases.json: case '{case_id}' is named in neither the guide nor the answers")
            for named in sorted(set(CASE_ID.findall(text))):
                if named not in ids:
                    errors.append(f"{name}: case '{named}' is not in cases/{nn}/cases.json")
    return errors


def check_readme(root):
    errors = []
    path = Path(root) / "study-guides" / "README.md"
    text = read(path, errors, "README")
    if text is None:
        return errors
    targets = {Path(unquote(t.split("#", 1)[0])).name for t in link_targets(text)}
    for nn, (stem, _title, _question) in GUIDES.items():
        if f"{stem}.md" not in targets:
            errors.append(f"README.md: the table has no link to {stem}.md")
    check_links(path, text, errors)
    if PERSONAL_PATH.search(text):
        errors.append("README.md: a personal path is in the text")
    return errors


def check_all(root):
    errors = []
    for nn in GUIDES:
        errors += [f"guide {nn}: {e}" for e in check_guide(nn, root)]
    return errors + check_readme(root)


def table_rows(lines):
    rows = []
    for line in lines:
        if line.lstrip().startswith("|"):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def check_curriculum(root):
    root = Path(root)
    errors = []
    path = root / "docs" / "curriculum.md"
    text = read(path, errors, "curriculum")
    if text is None:
        return errors

    if not re.match(r"---\n(?:.*\n)*?gist:\s*\S.*\n(?:.*\n)*?---\n", text):
        errors.append("curriculum.md: the file must start with front matter that has a 'gist' line")

    found = [(level, title) for level, title, _n in headings(text)]
    position = 0
    for wanted in CURRICULUM_HEADINGS:
        if wanted in found[position:]:
            position = found.index(wanted, position) + 1
        else:
            marks = "#" * wanted[0]
            errors.append(f"curriculum.md: the heading '{marks} {wanted[1]}' is missing or out of order")

    head = text.split("\n## ", 1)[0]
    if "Fuzzy Data Matching with SQL" not in head or "14-week self-study course" not in head:
        errors.append("curriculum.md: the subtitle must name the book and 'a 14-week self-study course'")

    # The week table
    rows = table_rows(section_body(text, "Week by week"))
    if not rows or [c.lower() for c in rows[0][:4]] != ["week", "question", "read", "do"]:
        errors.append("curriculum.md: the week table needs the columns Week, Question, Read, Do")
        week_rows = []
    else:
        week_rows = [r for r in rows[1:] if r and r[0].isdigit() and len(r) >= 4]
    weeks = sorted(int(r[0]) for r in week_rows)
    if weeks != list(range(15)):
        errors.append(f"curriculum.md: the week table needs the weeks 0 to 14 (found {weeks})")
    read_cells = "\n".join(r[2] for r in week_rows)
    do_cells = "\n".join(r[3] for r in week_rows)

    def linked(cells):
        return {resolve(path, t) for t in link_targets(cells)}

    in_read, in_do = linked(read_cells), linked(do_cells)
    for number in range(15):
        nn = f"{number:02d}"
        notebook = find_notebook(root, nn)
        if notebook is None:
            errors.append(f"curriculum.md: the repository has no notebook for chapter {nn}")
        elif notebook.resolve() not in in_read:
            errors.append(f"curriculum.md: the Read cells have no link to {notebook.name}")
    for nn, (stem, _title, _question) in GUIDES.items():
        guide = (root / "study-guides" / f"{stem}.md").resolve()
        if guide not in in_read:
            errors.append(f"curriculum.md: the Read cells have no link to study-guides/{stem}.md")
    labs = sorted((root / "Course" / "Lab-Files-For-Students").glob("*"))
    for lab in labs:
        if lab.is_file() and lab.resolve() not in in_do:
            errors.append(f"curriculum.md: the Do cells have no link to Course/Lab-Files-For-Students/{lab.name}")
    if not labs:
        errors.append("curriculum.md: Course/Lab-Files-For-Students/ has no files")

    check_links(path, text, errors)
    if PERSONAL_PATH.search(text):
        errors.append("curriculum.md: a personal path is in the text")
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the study guides and the curriculum.")
    ap.add_argument("chapter", nargs="?", metavar="NN", help="check the guide of chapter NN (01 to 14)")
    ap.add_argument("--all", action="store_true", help="check all 14 guides and the README table")
    ap.add_argument("--curriculum", action="store_true", help="check docs/curriculum.md")
    ap.add_argument("--root", default=str(REPO), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if not (args.chapter or args.all or args.curriculum):
        ap.error("give a chapter number, --all or --curriculum")

    errors = []
    if args.chapter:
        errors += check_guide(args.chapter, args.root)
    if args.all:
        errors += check_all(args.root)
    if args.curriculum:
        errors += check_curriculum(args.root)
    for error in errors:
        print(f"FAIL: {error}")
    if errors:
        print(f"{len(errors)} rule(s) failed")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
