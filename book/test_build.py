#!/usr/bin/env python3
"""Unit tests of the book build tool. They need no container.

Run me when: you change book/build.py, book/render.py, book/metadata.yaml or book/book.css.

    python3 book/test_build.py
"""
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build  # noqa: E402
import render  # noqa: E402


def make_repo(files):
    root = tempfile.mkdtemp(prefix="fuzzy-test-")
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return root


TOC = """format: jb-book
root: index
parts:
  - caption: "A"
    chapters:
    - file: 00-Preface
    - file: 02-Two
  - caption: "B"
    chapters:
    - file: 01-One
"""


class DocumentOrder(unittest.TestCase):
    def test_toc_order_is_kept(self):
        self.assertEqual(build.toc_stems(TOC), ["00-Preface", "02-Two", "01-One"])

    def test_the_real_toc_lists_15_notebooks_after_the_front_page(self):
        sources, missing = build.document_sources("book")
        self.assertEqual(sources[0], "index.md")
        self.assertEqual(len(sources), 16)
        self.assertEqual(missing, [])
        self.assertEqual(sources[1], "00-Preface.ipynb")
        self.assertLess(sources.index("07-Dates-Dates-Dates.ipynb"), sources.index("05-Email.ipynb"))

    def test_book_sources_in_a_fixture(self):
        root = make_repo({"_toc.yml": TOC, "index.md": "# Front", "00-Preface.ipynb": "{}"})
        try:
            sources, missing = build.document_sources("book", root)
            self.assertEqual(sources, ["index.md", "00-Preface.ipynb", "02-Two.ipynb", "01-One.ipynb"])
            self.assertEqual(missing, ["02-Two.ipynb", "01-One.ipynb"])
        finally:
            shutil.rmtree(root)

    def test_guides_follow_the_readme_table(self):
        readme = "| Guide | Chapter |\n| --- | --- |\n| [02-b.md](02-b.md) | x |\n| [01-a.md](01-a.md) | y |\n"
        self.assertEqual(build.guide_files(readme), ["02-b.md", "01-a.md"])
        root = make_repo({"study-guides/README.md": readme, "study-guides/02-b.md": "# B"})
        try:
            sources, missing = build.document_sources("study-guides", root)
            self.assertEqual(sources, ["study-guides/README.md", "study-guides/02-b.md", "study-guides/01-a.md"])
            self.assertEqual(missing, ["study-guides/01-a.md"])
        finally:
            shutil.rmtree(root)


class MissingDocumentRule(unittest.TestCase):
    def test_a_document_without_sources_is_missing_not_empty(self):
        root = make_repo({"README.md": "x"})
        try:
            for name in ("study-guides", "curriculum"):
                sources, missing = build.document_sources(name, root)
                self.assertTrue(missing, name)
        finally:
            shutil.rmtree(root)

    def test_curriculum_exists_when_the_file_does(self):
        root = make_repo({"docs/curriculum.md": "# C"})
        try:
            self.assertEqual(build.document_sources("curriculum", root), (["docs/curriculum.md"], []))
        finally:
            shutil.rmtree(root)

    def test_unknown_document_is_an_error(self):
        with self.assertRaises(KeyError):
            build.document_sources("nothing")


class OutputNames(unittest.TestCase):
    def test_six_names(self):
        names = [n for d in build.DOCUMENTS for n in build.output_names(d)]
        self.assertEqual(names, [
            "fuzzy-data-matching-with-sql.pdf", "fuzzy-data-matching-with-sql.epub",
            "fuzzy-data-matching-with-sql-study-guides.pdf", "fuzzy-data-matching-with-sql-study-guides.epub",
            "curriculum.pdf", "curriculum.epub"])


def make_epub(path, members, mimetype_first=True, stored=True):
    with zipfile.ZipFile(path, "w") as z:
        order = list(members)
        if mimetype_first:
            z.writestr("mimetype", "application/epub+zip",
                       compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
        for name in order:
            z.writestr(name, members[name], compress_type=zipfile.ZIP_DEFLATED)


def page(body):
    return f"<html><body>{body}</body></html>"


class Comparison(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fuzzy-test-")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def p(self, name):
        return os.path.join(self.tmp, name)

    def test_pdf_same_pages_and_text(self):
        a = {"pages": 3, "text": "One  two\nthree"}
        b = {"pages": 3, "text": "One two three"}
        self.assertEqual(build.compare_pdf_facts(a, b), [])

    def test_pdf_page_count_and_text_differences(self):
        a = {"pages": 3, "text": "One two three"}
        b = {"pages": 4, "text": "One two four"}
        problems = build.compare_pdf_facts(a, b)
        self.assertEqual(len(problems), 2)
        self.assertIn("page count", problems[0])
        self.assertIn("text differs", problems[1])

    def test_epub_same(self):
        members = {"text/ch001.xhtml": page("<h1>A</h1><p>x</p>")}
        make_epub(self.p("a.epub"), members)
        make_epub(self.p("b.epub"), members)
        self.assertEqual(build.compare_epub(self.p("a.epub"), self.p("b.epub")), [])

    def test_epub_ignores_markup_but_not_text(self):
        make_epub(self.p("a.epub"), {"text/ch001.xhtml": page("<p>x <b>y</b></p>")})
        make_epub(self.p("b.epub"), {"text/ch001.xhtml": page("<p>x y</p>")})
        self.assertEqual(build.compare_epub(self.p("a.epub"), self.p("b.epub")), [])
        make_epub(self.p("c.epub"), {"text/ch001.xhtml": page("<p>x z</p>")})
        problems = build.compare_epub(self.p("a.epub"), self.p("c.epub"))
        self.assertEqual(len(problems), 1)
        self.assertIn("ch001.xhtml differs", problems[0])

    def test_epub_member_list_differs(self):
        make_epub(self.p("a.epub"), {"text/ch001.xhtml": page("<p>x</p>")})
        make_epub(self.p("b.epub"), {"text/ch001.xhtml": page("<p>x</p>"), "media/i.png": "png"})
        problems = build.compare_epub(self.p("a.epub"), self.p("b.epub"))
        self.assertTrue(any("member list" in p for p in problems))


class Checks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fuzzy-test-")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_titles_in_order_once(self):
        self.assertEqual(build.titles_problems(["A", "B"], ["A", "B"]), [])
        self.assertTrue(build.titles_problems(["A", "B"], ["A"]))
        self.assertTrue(build.titles_problems(["A"], ["A", "A"]))
        self.assertTrue(build.titles_problems(["A", "B"], ["B", "A"]))
        self.assertEqual(build.titles_problems(["A", "B"], ["A", "Extra", "B"]), [])

    def test_unexpected_error_text(self):
        self.assertTrue(build.text_problems("x Traceback (most recent call last) y", "f"))
        self.assertEqual(build.text_problems("The error is: Parser Error", "f"), [])

    def test_pdf_checks(self):
        good = {"pages": 1, "text": "Title A\n text Title B", "fonts": 2, "unembedded": [], "outside": []}
        self.assertEqual(build.pdf_problems(good, ["Title A", "Title B"], "f.pdf"), [])
        bad = dict(good, unembedded=["Arial"], outside=[[2, "wide"]])
        problems = build.pdf_problems(bad, ["Title A"], "f.pdf")
        self.assertEqual(len(problems), 2)
        self.assertTrue(build.pdf_problems(good, ["Title B", "Title A"], "f.pdf"))

    def test_epub_checks(self):
        ok = os.path.join(self.tmp, "ok.epub")
        make_epub(ok, {"text/ch001.xhtml": page('<h1>A</h1><img src="../media/i.png"/><a href="#x">x</a>'),
                       "media/i.png": "png"})
        self.assertEqual(build.epub_problems(ok, ["A"], "ok"), [])
        missing = os.path.join(self.tmp, "missing.epub")
        make_epub(missing, {"text/ch001.xhtml": page('<h1>A</h1><img src="../media/i.png"/>'
                                                     '<a href="../notes.md">n</a>')})
        problems = build.epub_problems(missing, ["A"], "missing")
        self.assertEqual(len(problems), 2)
        order = os.path.join(self.tmp, "order.epub")
        make_epub(order, {"text/ch001.xhtml": page("<h1>A</h1>")}, mimetype_first=False)
        self.assertTrue(any("mimetype" in p for p in build.epub_problems(order, ["A"], "order")))
        packed = os.path.join(self.tmp, "packed.epub")
        make_epub(packed, {"text/ch001.xhtml": page("<h1>A</h1>")}, stored=False)
        self.assertTrue(any("compressed" in p for p in build.epub_problems(packed, ["A"], "packed")))
        broken = os.path.join(self.tmp, "broken.epub")
        with open(broken, "w") as f:
            f.write("not a zip")
        self.assertTrue(build.epub_problems(broken, ["A"], "broken"))


class TextFunctions(unittest.TestCase):
    def test_myst_label_note_and_ref(self):
        text = "(ch03)=\n# Names\n\n:::{note} Careful\nBody {ref}`ch03`\n:::\n"
        out = render.myst_to_pandoc(text, {"ch03": "Names"})
        self.assertIn("# Names {#ch03}", out)
        self.assertIn("::: {.admonition .note}", out)
        self.assertIn("[Names](#ch03)", out)

    def test_myst_glossary_and_epigraph_and_math(self):
        out = render.myst_to_pandoc(":::{glossary}\nTerm\n  Its meaning.\n:::\n")
        self.assertIn("Term\n\n:   Its meaning.", out)
        out = render.myst_to_pandoc("```{epigraph}\nA quote.\n```\n")
        self.assertIn("> A quote.", out)
        out = render.myst_to_pandoc("Before\n\n$$\n9-1=8\n$$\n")
        self.assertIn("::: {.math-display}\n9-1=8\n:::", out)

    def test_code_fence_is_not_changed(self):
        text = "```sql\n:::{note} x\n$$ y $$\n```\n"
        self.assertEqual(render.myst_to_pandoc(text), text.rstrip("\n") + "\n")

    def test_empty_link_is_its_text(self):
        self.assertEqual(render.myst_to_pandoc("* [**Aggregate**]()"), "* **Aggregate**")

    def test_links_become_anchors_or_github(self):
        root = make_repo({"docs/a.md": "x", "docs/b.md": "x", "data/c.csv": "x"})
        try:
            text = "[b](b.md) [c](../data/c.csv) [web](https://example.com) [s](#Some-Head) [r](ch01) ![i](../data/c.csv)"
            out, problems = render.rewrite_links(text, "docs/a.md", {"docs/b.md": "doc-b"}, root)
            self.assertEqual(problems, [])
            self.assertIn("[b](#doc-b)", out)
            self.assertIn("[c](https://github.com/dullroar/fuzzy/blob/master/data/c.csv)", out)
            self.assertIn("(https://example.com)", out)
            self.assertIn("(#some-head)", out)
            self.assertIn("[r](#ch01)", out)
            self.assertIn("![i](data/c.csv)", out)
            out, problems = render.rewrite_links("[x](nothing.md)", "docs/a.md", {}, root)
            self.assertEqual(len(problems), 1)
        finally:
            shutil.rmtree(root)

    def test_titles(self):
        self.assertEqual(render.first_h1("```\n# no\n```\n# *Real* Title {#x}\n"), ("Real Title", "*Real* Title {#x}"))
        self.assertIsNone(render.first_h1("## only two"))
        self.assertEqual(render.title_id("# T {#doc-t}"), "doc-t")
        self.assertIn("{#doc-t}", render.with_title_id("# T\ntext", "doc-t"))

    def test_html_result_tables(self):
        self.assertEqual(render.table_body_rows("<table><thead><tr><th>a</th></tr></thead><tbody></tbody></table>"), [0])
        self.assertEqual(render.table_body_rows("<table><tbody><tr><td>1</td></tr><tr><td>2</td></tr></tbody></table>"), [2])
        self.assertNotIn("<style", render.clean_html("<style>x{}</style><table id=\"T_ab12\"></table>"))

    def test_outputs_empty_table_and_error(self):
        empty = [{"output_type": "display_data",
                  "data": {"text/html": "<table><thead></thead><tbody></tbody></table>"}}]
        _, problems = render.output_markdown(empty, None, "c1", expected_rows=3)
        self.assertEqual(len(problems), 1)
        _, problems = render.output_markdown(empty, None, "c1", expected_rows=None)
        self.assertEqual(problems, [])
        error = [{"output_type": "error", "ename": "ValueError", "evalue": "bad"}]
        self.assertEqual(len(render.output_markdown(error, None, "c2")[1]), 1)
        stream = [{"output_type": "stream", "name": "stdout", "text": ["This query fails on purpose.\n", "Error text\n"]}]
        text, problems = render.output_markdown(stream, None, "c3")
        self.assertEqual(problems, [])
        self.assertIn("Error text", text)

    def test_run_time_stamps_and_object_addresses_do_not_reach_the_text(self):
        render.FIXED_STAMP[0] = "20260101000000"
        self.assertEqual(render.fix_timestamps("dbo.Foo_20261202010101 and 12345"), "dbo.Foo_20260101000000 and 12345")
        stream = [{"output_type": "stream", "name": "stdout", "text": ["Foo_20991231235959\n"]}]
        self.assertIn("Foo_20260101000000", render.output_markdown(stream, None, "c")[0])
        plain = [{"output_type": "execute_result", "data": {"text/plain": "<_duckdb.DuckDBPyConnection at 0x7f00>"}}]
        self.assertEqual(render.output_markdown(plain, None, "c"), ("", []))

    def test_html_links_and_headings(self):
        h1, bad = render.scan_html('<h1 class="title">Doc</h1><h1 id="a">One</h1><a href="#a">ok</a>'
                                   '<a href="#zz">bad</a><a href="https://x.org">web</a><a href="f.md">local</a>')
        self.assertEqual(h1, ["One"])
        self.assertEqual(bad, ["#zz", "f.md"])


class Metadata(unittest.TestCase):
    def read_metadata(self):
        with open(os.path.join(HERE, "metadata.yaml"), encoding="utf-8") as f:
            return f.read()

    def test_license_text_is_the_license_file(self):
        meta = self.read_metadata()
        block = meta.split("license: |\n", 1)[1].split("\n...", 1)[0]
        text = "\n".join(line[2:] if line.startswith("  ") else line for line in block.split("\n"))
        with open(os.path.join(REPO, "LICENSE"), encoding="utf-8") as f:
            self.assertEqual(text.strip(), f.read().strip())

    def test_title_author_and_copyright_are_the_ones_of_the_site(self):
        meta = self.read_metadata()
        with open(os.path.join(REPO, "metadata.yml"), encoding="utf-8") as f:
            site = f.read()
        for key in ("title", "author", "copyright"):
            line = next(l for l in site.splitlines() if l.startswith(key + ":"))
            value = line.split(":", 1)[1].strip()
            self.assertIn(f"{key}: {value}", meta)

    def test_fixed_date(self):
        self.assertRegex(self.read_metadata(), r"(?m)^date: '\d{4}-\d{2}-\d{2}'$")


if __name__ == "__main__":
    unittest.main(verbosity=1)
