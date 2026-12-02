#!/usr/bin/env python3
"""The gate for the guide checker: the good fixture passes, and each rule fails when broken.

Run me when: you change `check_guides.py`, `study-guides/README.md` or a fixture.

    python3 study-guides/test_check_guides.py

The real guides and the real curriculum do not exist yet, so `--all` and `--curriculum`
run on guides and a curriculum that this test builds in a temporary folder from the fixture.
"""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_guides as cg  # noqa: E402

REPO = HERE.parent
FIXTURE = HERE / "fixtures" / "good"
NOTEBOOKS = {p.name[:2]: p.name for p in sorted(REPO.glob("[0-9][0-9]-*.ipynb"))}


def convert(text, nn):
    """Turn text of the chapter 01 fixture into the text of chapter `nn`."""
    stem, title, question = cg.GUIDES[nn]
    _s, title01, question01 = cg.GUIDES["01"]
    text = text.replace("01-A-SELECT-Review.ipynb", NOTEBOOKS[nn])
    text = text.replace(question01, question).replace(title01, title)
    text = text.replace("SG01-", f"SG{nn}-").replace("answers/01.md", f"answers/{nn}.md")
    text = text.replace("Study guide 01", f"Study guide {nn}").replace("study guide 01", f"study guide {nn}")
    return text.replace('"chapter": "01"', f'"chapter": "{nn}"')


def build_guide(root, nn):
    stem = cg.GUIDES[nn][0]
    src = FIXTURE / "study-guides"
    out = root / "study-guides"
    (out / "answers").mkdir(parents=True, exist_ok=True)
    (out / "cases" / nn).mkdir(parents=True, exist_ok=True)
    pairs = [(src / "01-select-review.md", out / f"{stem}.md"),
             (src / "answers" / "01.md", out / "answers" / f"{nn}.md"),
             (src / "cases" / "01" / "cases.json", out / "cases" / nn / "cases.json")]
    for source, target in pairs:
        target.write_text(convert(source.read_text(encoding="utf-8"), nn), encoding="utf-8")
    (root / NOTEBOOKS[nn]).write_text("{}", encoding="utf-8")


def build_root(root, chapters=("01",)):
    root = Path(root)
    shutil.copytree(FIXTURE / "docker", root / "docker")
    for nn in chapters:
        build_guide(root, nn)
    return root


def build_all_root(root):
    root = build_root(root, tuple(cg.GUIDES))
    shutil.copy(HERE / "README.md", root / "study-guides" / "README.md")
    return root


def edit(path, fn):
    path = Path(path)
    path.write_text(fn(path.read_text(encoding="utf-8")), encoding="utf-8")


class FixtureCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def failures(self, nn="01"):
        return cg.check_guide(nn, self.root)

    def assertFails(self, needle, nn="01"):
        errors = self.failures(nn)
        self.assertTrue(any(needle in e for e in errors), f"no error with '{needle}' in {errors}")


class GoodGuide(FixtureCase):
    def test_fixture_passes_in_place(self):
        self.assertEqual(cg.check_guide("01", FIXTURE), [])

    def test_fixture_passes_in_copy(self):
        build_root(self.root)
        self.assertEqual(self.failures(), [])

    def test_each_chapter_converts_and_passes(self):
        build_root(self.root, tuple(cg.GUIDES))
        for nn in cg.GUIDES:
            self.assertEqual(self.failures(nn), [], nn)

    def test_command_line(self):
        build_root(self.root)
        self.assertEqual(cg.main(["01", "--root", str(self.root)]), 0)
        (self.root / "study-guides" / "01-select-review.md").unlink()
        self.assertEqual(cg.main(["01", "--root", str(self.root)]), 1)

    def test_unknown_chapter(self):
        self.assertTrue(cg.check_guide("00", self.root))
        self.assertTrue(cg.check_guide("15", self.root))


class BrokenGuide(FixtureCase):
    def setUp(self):
        super().setUp()
        build_root(self.root)
        self.guide = self.root / "study-guides" / "01-select-review.md"
        self.answers = self.root / "study-guides" / "answers" / "01.md"
        self.cases = self.root / "study-guides" / "cases" / "01" / "cases.json"

    def test_guide_missing(self):
        self.guide.unlink()
        self.assertFails("missing")

    def test_title_line(self):
        edit(self.guide, lambda t: t.replace("# Study guide 01: A SELECT Review", "# A SELECT Review"))
        self.assertFails("first line")

    def test_title_text(self):
        edit(self.guide, lambda t: t.replace("Study guide 01: A SELECT Review", "Study guide 01: Something Else"))
        self.assertFails("the title must be")

    def test_core_question(self):
        edit(self.guide, lambda t: t.replace("*Core question:*", "*Question:*"))
        self.assertFails("Core question")

    def test_chapter_link_missing(self):
        edit(self.guide, lambda t: t.replace("Chapter: [A SELECT Review](../01-A-SELECT-Review.ipynb) · ", ""))
        self.assertFails("Chapter:")

    def test_chapter_link_wrong_target(self):
        (self.root / "other.ipynb").write_text("{}", encoding="utf-8")
        edit(self.guide, lambda t: t.replace("../01-A-SELECT-Review.ipynb", "../other.ipynb"))
        self.assertFails("notebook of chapter 01")

    def test_chapter_link_dead(self):
        edit(self.guide, lambda t: t.replace("../01-A-SELECT-Review.ipynb", "../nowhere.ipynb"))
        self.assertFails("does not resolve")

    def test_answers_link_missing(self):
        edit(self.guide, lambda t: t.replace("Answers: [answers/01.md](answers/01.md)", ""))
        self.assertFails("Answers:")

    def test_heading_missing(self):
        edit(self.guide, lambda t: t.replace("## Dialect notes", "### Dialect notes"))
        self.assertFails("Dialect notes")

    def test_heading_order(self):
        edit(self.guide, lambda t: t.replace("## Connections", "## Temp").replace("## Dialect notes", "## Connections")
             .replace("## Temp", "## Dialect notes"))
        self.assertFails("wrong order")

    def test_heading_extra(self):
        edit(self.guide, lambda t: t + "\n## Appendix\n")
        self.assertFails("wrong order or extra")

    def test_heading_in_code_fence_is_ignored(self):
        edit(self.guide, lambda t: t.replace("## Connections", "```\n## Fake\n```\n\n## Connections"))
        self.assertEqual(self.failures(), [])

    def test_too_short(self):
        edit(self.guide, lambda t: t.split("## The matching problem")[0]
             + "".join(f"## {s}\n\nText.\n\n" for s in cg.SECTIONS[2:]))
        self.assertFails("words")

    def test_too_long(self):
        edit(self.guide, lambda t: t + "\n" + "word " * 1500)
        self.assertFails("words")

    def test_link_dead(self):
        edit(self.guide, lambda t: t.replace("../docker/README.md", "../docker/MISSING.md"))
        self.assertFails("MISSING.md")

    def test_web_link_is_not_resolved(self):
        edit(self.guide, lambda t: t.replace("../docker/README.md", "https://example.com/a"))
        self.assertEqual(self.failures(), [])

    def test_case_not_in_file(self):
        edit(self.guide, lambda t: t + "\nSee `SG01-GHOST`.\n")
        self.assertFails("SG01-GHOST")

    def test_case_not_named(self):
        edit(self.cases, lambda t: t.replace('"cases": [', '"cases": [\n  {"id": "SG01-LONELY", "sql": ["SELECT 1"]},'))
        self.assertFails("SG01-LONELY")

    def test_case_named_only_in_answers_is_fine(self):
        edit(self.cases, lambda t: t.replace('"cases": [', '"cases": [\n  {"id": "SG01-ANSWER-ONLY", "sql": ["SELECT 1"]},'))
        edit(self.answers, lambda t: t + "\nCase `SG01-ANSWER-ONLY`.\n")
        self.assertEqual(self.failures(), [])

    def test_case_prefix(self):
        edit(self.cases, lambda t: t.replace("SG01-NO-ORDER", "NB01-NO-ORDER"))
        self.assertFails("must start with SG01-")

    def test_cases_file_missing(self):
        self.cases.unlink()
        self.assertFails("cases.json' is missing")

    def test_cases_file_bad(self):
        self.cases.write_text("not json", encoding="utf-8")
        self.assertFails("not a case file")

    def test_answers_missing(self):
        self.answers.unlink()
        self.assertFails("answers 01")

    def test_answer_for_exercise_missing(self):
        edit(self.answers, lambda t: t.replace("## Exercise 2", "## Something"))
        self.assertFails("Exercise 2")

    def test_answer_for_question_missing(self):
        edit(self.answers, lambda t: t.replace("## Self-check 4", "## Something"))
        self.assertFails("Self-check 4")

    def test_too_few_exercises(self):
        edit(self.guide, lambda t: re.sub(r"### Exercise 3:.*?(?=\n## )", "", t, flags=re.S))
        self.assertFails("2 exercises")

    def test_exercise_heading_form(self):
        edit(self.guide, lambda t: t.replace("### Exercise 3: Make a match fail", "### Make a match fail"))
        self.assertFails("exercise heading")

    def test_too_few_questions(self):
        edit(self.guide, lambda t: t.replace("4. What query", "What query"))
        self.assertFails("3 self-check questions")

    def test_personal_path(self):
        edit(self.guide, lambda t: t + "\nSee /home/someone/data.\n")
        self.assertFails("personal path")

    def test_personal_path_in_answers(self):
        edit(self.answers, lambda t: t + "\nSee C:\\Users\\someone\\data.\n")
        self.assertFails("personal path")


class AllGuides(FixtureCase):
    def test_all_pass(self):
        build_all_root(self.root)
        self.assertEqual(cg.check_all(self.root), [])
        self.assertEqual(cg.main(["--all", "--root", str(self.root)]), 0)

    def test_one_guide_missing(self):
        build_all_root(self.root)
        (self.root / "study-guides" / "09-orthogonal-data.md").unlink()
        self.assertTrue(any("guide 09" in e for e in cg.check_all(self.root)))

    def test_one_guide_broken(self):
        build_all_root(self.root)
        edit(self.root / "study-guides" / "14-data-model.md", lambda t: t.replace("## Connections", "## Links"))
        self.assertTrue(any("guide 14" in e for e in cg.check_all(self.root)))

    def test_readme_missing(self):
        build_all_root(self.root)
        (self.root / "study-guides" / "README.md").unlink()
        self.assertTrue(any("README" in e for e in cg.check_all(self.root)))

    def test_readme_without_a_link(self):
        build_all_root(self.root)
        edit(self.root / "study-guides" / "README.md",
             lambda t: t.replace("[05-email.md](05-email.md)", "05-email.md"))
        self.assertTrue(any("05-email.md" in e for e in cg.check_all(self.root)))


class RealReadme(unittest.TestCase):
    def test_table_matches_the_table_of_the_checker(self):
        text = (HERE / "README.md").read_text(encoding="utf-8")
        rows = [r for r in cg.table_rows(text.splitlines()) if r[0].startswith("[") and ".md" in r[0]]
        self.assertEqual(len(rows), 14)
        for (nn, (stem, title, question)), row in zip(cg.GUIDES.items(), rows):
            self.assertIn(f"({stem}.md)", row[0])
            self.assertIn(title, row[1])
            self.assertIn(f"../{NOTEBOOKS[nn]}", row[1])
            self.assertEqual(row[2], question)

    def test_says_chapter_00_has_no_guide(self):
        text = (HERE / "README.md").read_text(encoding="utf-8")
        self.assertIn("Chapter 00 has no guide", text)
        self.assertIn("docker/README.md", text)

    def test_has_no_personal_path(self):
        self.assertIsNone(cg.PERSONAL_PATH.search((HERE / "README.md").read_text(encoding="utf-8")))


def curriculum_text(root):
    """A good curriculum for the files under `root`."""
    names = {nn: NOTEBOOKS[nn] for nn in NOTEBOOKS}
    labs = sorted(p.name for p in (root / "Course" / "Lab-Files-For-Students").iterdir())
    guides = {nn: cg.GUIDES[nn][0] + ".md" for nn in cg.GUIDES}
    order = ["00", "01", "02", "03", "04", "07", "05", "06", "08", "09", "10", "11", "12", "13", "14"]
    rows = []
    for week, nn in enumerate(order):
        read = f"[chapter]({'../' + names[nn]})"
        if nn in guides:
            read += f" [guide](../study-guides/{guides[nn]})"
        if nn == "13":
            read += f" [chapter 14](../{names['14']}) [guide 14](../study-guides/{guides['14']})"
        rows.append(f"| {week} | Question {week}? | {read} | Do it |")
    rows = rows[:14]
    rows.append("| 14 | Can a stranger run it? | [all](../README.md) | " +
                " ".join(f"[lab](../Course/Lab-Files-For-Students/{n.replace(' ', '%20')})" for n in labs) + " |")
    table = "| Week | Question | Read | Do |\n| --- | --- | --- | --- |\n" + "\n".join(rows)
    return f"""---
gist: "Read me when: you follow the self-study course."
---

# Curriculum

*Fuzzy Data Matching with SQL: a 14-week self-study course.*

## Who this is for

A person who can write a SELECT.

## What you will be able to do

Things.

## How every week works

Four steps.

### How much to do

Three tiers.

## Week by week

{table}

## The capstone

Lab.

## Assessment

Rubric.

## If you get stuck

Restore.

## Scope

Not this.
"""


def build_curriculum_root(root):
    root = build_all_root(root)
    labs = root / "Course" / "Lab-Files-For-Students"
    labs.mkdir(parents=True)
    (labs / "02a-Lab-One.sql").write_text("SELECT 1;", encoding="utf-8")
    (labs / "04a-Lab Two.sql").write_text("SELECT 2;", encoding="utf-8")
    (root / "README.md").write_text("# Fixture\n", encoding="utf-8")
    (root / NOTEBOOKS["00"]).write_text("{}", encoding="utf-8")
    (root / "docs").mkdir()
    (root / "docs" / "curriculum.md").write_text(curriculum_text(root), encoding="utf-8")
    return root


class Curriculum(FixtureCase):
    def setUp(self):
        super().setUp()
        build_curriculum_root(self.root)
        self.path = self.root / "docs" / "curriculum.md"

    def assertFails(self, needle, nn=None):
        errors = cg.check_curriculum(self.root)
        self.assertTrue(any(needle in e for e in errors), f"no error with '{needle}' in {errors}")

    def test_good_passes(self):
        self.assertEqual(cg.check_curriculum(self.root), [])
        self.assertEqual(cg.main(["--curriculum", "--root", str(self.root)]), 0)

    def test_file_missing(self):
        self.path.unlink()
        self.assertFails("curriculum")

    def test_front_matter(self):
        edit(self.path, lambda t: t.split("---\n", 2)[2])
        self.assertFails("front matter")

    def test_gist_missing(self):
        edit(self.path, lambda t: t.replace('gist: "Read me when: you follow the self-study course."', "title: x"))
        self.assertFails("gist")

    def test_subtitle(self):
        edit(self.path, lambda t: t.replace("a 14-week self-study course", "a course"))
        self.assertFails("subtitle")

    def test_each_section_is_required(self):
        for _level, title in cg.CURRICULUM_HEADINGS:
            with self.subTest(section=title):
                original = self.path.read_text(encoding="utf-8")
                edit(self.path, lambda t: t.replace(f"# {title}\n", f"# {title} renamed\n"))
                self.assertFails(title)
                self.path.write_text(original, encoding="utf-8")

    def test_sections_out_of_order(self):
        edit(self.path, lambda t: t.replace("## Scope", "## Temp").replace("## Assessment", "## Scope")
             .replace("## Temp", "## Assessment"))
        self.assertFails("out of order")

    def test_week_missing(self):
        edit(self.path, lambda t: re.sub(r"^\| 9 \|.*\n", "", t, flags=re.M))
        self.assertFails("weeks 0 to 14")

    def test_week_table_columns(self):
        edit(self.path, lambda t: t.replace("| Week | Question | Read | Do |", "| Week | Q | Read | Do |"))
        self.assertFails("columns")

    def test_chapter_link_missing(self):
        name = NOTEBOOKS["06"]
        edit(self.path, lambda t: t.replace(f"[chapter](../{name})", "chapter"))
        self.assertFails(name)

    def test_guide_link_missing(self):
        edit(self.path, lambda t: t.replace("[guide](../study-guides/05-email.md)", "guide"))
        self.assertFails("05-email.md")

    def test_lab_link_missing(self):
        edit(self.path, lambda t: t.replace("[lab](../Course/Lab-Files-For-Students/04a-Lab%20Two.sql)", ""))
        self.assertFails("04a-Lab Two.sql")

    def test_lab_link_in_wrong_cell(self):
        edit(self.path, lambda t: t.replace("[lab](../Course/Lab-Files-For-Students/04a-Lab%20Two.sql)", "")
             .replace("Question 3?", "Question 3? [lab](../Course/Lab-Files-For-Students/04a-Lab%20Two.sql)"))
        self.assertFails("04a-Lab Two.sql")

    def test_link_dead(self):
        edit(self.path, lambda t: t + "\nSee [it](nowhere.md).\n")
        self.assertFails("nowhere.md")

    def test_personal_path(self):
        edit(self.path, lambda t: t + "\nRun in /home/someone/repo.\n")
        self.assertFails("personal path")


if __name__ == "__main__":
    unittest.main(verbosity=1)
