#!/usr/bin/env python3
"""The part of the book build that runs inside the `book` container target.

Run me when: never directly. `python3 book/build.py` calls it through `exercises/container.py exec --target book`.

    render.py build   --name NAME --title TITLE --out DIR SOURCE...   one document: PDF, EPUB and a manifest
    render.py analyze --dir DIR                                        facts about each PDF in DIR, as JSON

`build` runs each notebook from a fresh kernel (the saved outputs are cleared first), turns it into
Markdown with its results, joins the sources, and runs pandoc (EPUB, and HTML for WeasyPrint).
An unexpected cell error stops the build. The pure text functions at the top need only the
standard library, so that `book/test_build.py` can test them on the host.
"""
import argparse
import html
import html.parser
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import quote, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
REPO_URL = "https://github.com/dullroar/fuzzy"
REPO_BRANCH = "master"
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
LINK = re.compile(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\((<[^<>\n]*>|[^()\s]*)((?:\s+\"[^\"]*\")?)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
UNEXPECTED = ("Traceback (most recent call last)",)


# ---------------------------------------------------------------- pure text functions

def strip_front_matter(text):
    """Remove a YAML block at the top of a Markdown file."""
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            rest = text[end + 4:]
            return rest.split("\n", 1)[1] if "\n" in rest else ""
    return text


def plain_title(text):
    """The text of a heading as a reader sees it: no attributes, no Markdown marks, one space."""
    text = re.sub(r"\s*\{#[^}]*\}\s*$", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\\(.)", r"\1", text)
    text = re.sub(r"[*_`]", "", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def split_fences(text):
    """Yield (is_code, lines) pieces. A code piece is a whole fenced block, fences included."""
    piece, code, marker, directive = [], False, None, None
    for line in text.split("\n"):
        m = FENCE.match(line)
        if directive:  # inside a MyST directive fence: prose, up to its closing fence
            piece.append(line)
            if m and m.group(1).startswith(directive) and not m.group(2).strip():
                directive = None
            continue
        if not code:
            if m and m.group(2).strip().startswith("{"):
                directive = m.group(1)[0] * len(m.group(1))
                piece.append(line)
                continue
            if m and not m.group(2).strip().startswith("{"):
                if piece:
                    yield False, piece
                piece, code, marker = [line], True, m.group(1)[0] * len(m.group(1))
                continue
            piece.append(line)
        else:
            piece.append(line)
            if m and m.group(1).startswith(marker) and not m.group(2).strip():
                yield True, piece
                piece, code, marker = [], False, None
    if piece:
        yield code, piece


def first_h1(text):
    """The first level-1 heading outside a code fence: (plain title, raw heading text) or None."""
    for is_code, lines in split_fences(text):
        if is_code:
            continue
        for line in lines:
            m = re.match(r"^#\s+(.*?)\s*$", line)
            if m:
                return plain_title(m.group(1)), m.group(1)
    return None


def _glossary(body):
    """Turn the lines of a MyST glossary into a Pandoc definition list."""
    out, term = [], None
    for line in body:
        if not line.strip():
            out.append("")
        elif line[:1] not in " \t":
            term = line.strip()
            out += ["", term, ""]
        else:
            out.append(":   " + line.strip())
    return out


def myst_to_pandoc(text, titles=None):
    """Turn the Jupyter Book (MyST) syntax of a Markdown cell into Pandoc Markdown.

    `titles` maps a label such as "ch03" to the chapter title, for the {ref} role.
    """
    titles = titles or {}
    out = []
    for is_code, lines in split_fences(text):
        if is_code:
            out += lines
            continue
        out += _convert_prose(lines, titles)
    text = "\n".join(out)
    # a label before a heading becomes the id of the heading
    text = re.sub(r"^\(([A-Za-z0-9_-]+)\)=[ \t]*\n+(#{1,6} [^\n]*?)[ \t]*$",
                  lambda m: f"{m.group(2)} {{#{m.group(1)}}}", text, flags=re.M)
    text = re.sub(r"^\(([A-Za-z0-9_-]+)\)=[ \t]*$", r"[]{#\1}", text, flags=re.M)
    return text


def _convert_prose(lines, titles):
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^:{3,}\{(\w+)\}[ \t]*(.*)$", line)
        d = re.match(r"^(`{3,})\{(\w+)\}[ \t]*(.*)$", line)
        if m and m.group(1) == "glossary":
            j = i + 1
            while j < len(lines) and lines[j].strip() != ":::":
                j += 1
            out += _glossary(lines[i + 1:j]) + [""]
            i = j + 1
            continue
        if m:
            kind, title = m.group(1), m.group(2).strip()
            out += ["", f"::: {{.admonition .{kind}}}", "", "::: {.admonition-title}",
                    title or kind.capitalize(), ":::", ""]
            i += 1
            continue
        if d:
            j = i + 1
            while j < len(lines) and not lines[j].startswith(d.group(1)):
                j += 1
            body = lines[i + 1:j]
            if d.group(2) == "glossary":
                out += _glossary(body) + [""]
            elif d.group(2) == "epigraph":
                out += [""] + ["> " + b if b.strip() else ">" for b in body] + [""]
            else:
                out += body
            i = j + 1
            continue
        out.append(line)
        i += 1
    text = "\n".join(out)
    text = re.sub(r"\{ref\}`([^`<]*?)\s*<([^>`]+)>`", r"[\1](#\2)", text)
    text = re.sub(r"\{ref\}`([^`]+)`",
                  lambda m: f"[{titles.get(m.group(1), m.group(1))}](#{m.group(1)})", text)
    text = re.sub(r"\[((?:[^\[\]])*)\]\(\)", r"\1", text)  # an empty link is only its text
    # $$ math becomes a plain centered line (the text has only simple arithmetic)
    text = re.sub(r"^\$\$[ \t]*\n(.*?)\n\$\$[ \t]*$", r"\n::: {.math-display}\n\1\n:::\n", text,
                  flags=re.M | re.S)
    text = re.sub(r"\$\$(.+?)\$\$", r"[\1]{.math-display}", text)
    return text.split("\n")


def rewrite_links(text, src, doc_anchors, repo_root, repo_url=REPO_URL, branch=REPO_BRANCH):
    """Rewrite each link of one source file.

    `src` is the repository path of the source (with `/`). `doc_anchors` maps the repository
    path of each source of the document to its title anchor. A link to a source of the document
    becomes an anchor. A link to another file of the repository becomes a GitHub link. An image
    path becomes a path from the repository root. Return (text, problems).
    """
    problems = []
    base = posixpath.dirname(src)

    def fix(m):
        bang, label, target, title = m.groups()
        if target.startswith("<") and target.endswith(">"):  # a name with spaces
            target = target[1:-1]
            if not SCHEME.match(target):
                target = target.replace(" ", "%20")
        if not target or SCHEME.match(target):
            return m.group(0)
        if target.startswith("#"):
            return f"{bang}[{label}]({target.lower()}{title})"
        path, _, _frag = target.partition("#")
        path = unquote(path)
        if "/" not in path and "." not in path:  # a MyST label such as ch03
            return f"{bang}[{label}](#{path}{title})"
        resolved = posixpath.normpath(posixpath.join(base, path))
        if resolved.startswith(".."):
            problems.append(f"{src}: link leaves the repository: {target}")
            return label
        if bang:
            if not os.path.exists(os.path.join(repo_root, *resolved.split("/"))):
                problems.append(f"{src}: image not found: {target}")
            return f"{bang}[{label}]({resolved}{title})"
        if resolved in doc_anchors:
            return f"[{label}](#{doc_anchors[resolved]}{title})"
        full = os.path.join(repo_root, *resolved.split("/"))
        if not os.path.exists(full):
            problems.append(f"{src}: link to a file that does not exist: {target}")
            return label
        kind = "tree" if os.path.isdir(full) else "blob"
        return f"[{label}]({repo_url}/{kind}/{branch}/{quote(resolved)}{title})"

    out = []
    for is_code, lines in split_fences(text):
        out += lines if is_code else LINK.sub(fix, "\n".join(lines)).split("\n")
    return "\n".join(out), problems


def with_title_id(text, anchor):
    """Give the first level-1 heading the id `anchor` unless it has an id."""
    out, done = [], False
    for is_code, lines in split_fences(text):
        if not is_code and not done:
            for k, line in enumerate(lines):
                m = re.match(r"^(#\s+.*?)\s*$", line)
                if m:
                    if "{#" not in m.group(1):
                        lines = lines[:k] + [f"{m.group(1)} {{#{anchor}}}"] + lines[k + 1:]
                    done = True
                    break
        out += lines
    return "\n".join(out)


def title_id(text):
    """The `{#id}` of the first level-1 heading, or None."""
    for is_code, lines in split_fences(text):
        if is_code:
            continue
        for line in lines:
            m = re.match(r"^#\s+.*\{#([^}\s]+)\}\s*$", line)
            if m:
                return m.group(1)
            if re.match(r"^#\s+", line):
                return None
    return None


class _Tables(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self._body = False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append(0)
            self._body = False
        elif tag == "tbody":
            self._body = True
        elif tag == "tr" and self.tables and self._body:
            self.tables[-1] += 1


def table_body_rows(fragment):
    """For each <table> in an HTML fragment, the number of rows in its <tbody>."""
    parser = _Tables()
    parser.feed(fragment)
    return parser.tables


def clean_html(fragment):
    """Remove style and script blocks and random ids from the HTML of a result."""
    fragment = re.sub(r"<(style|script)\b.*?</\1>", "", fragment, flags=re.S | re.I)
    fragment = re.sub(r'\s+id="T_[0-9a-f]+[^"]*"', "", fragment)
    return fragment.strip()


TIMESTAMP = re.compile(r"(?<![0-9])20[0-9]{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12][0-9]|3[01])(?:[01][0-9]|2[0-3])[0-5][0-9][0-5][0-9](?![0-9])")
FIXED_STAMP = ["20260101000000"]  # build_document sets it from the date of book/metadata.yaml

# A kernel startup file: one DuckDB thread gives one order for rows that tie in a sort.
STARTUP = '''import duckdb as _d
_connect = _d.connect
def _fixed_connect(*args, **kwargs):
    con = _connect(*args, **kwargs)
    con.execute("SET threads = 1")
    return con
_d.connect = _fixed_connect
'''


def fix_timestamps(text):
    """A result that prints the time of the run (for example a table name with a stamp) must not change from build to build."""
    return TIMESTAMP.sub(FIXED_STAMP[0], text)


def output_markdown(outputs, media, prefix, expected_rows=None):
    """Turn the outputs of one code cell into Markdown. Return (text, problems).

    `media(name, data)` stores an image and returns its path. `expected_rows` is the number of
    rows that the lesson case expects, or None when it is not known.
    """
    parts, problems = [], []
    for k, out in enumerate(outputs):
        kind = out.get("output_type")
        if kind == "error":
            problems.append(f"{prefix}: cell error {out.get('ename')}: {out.get('evalue')}")
            continue
        if kind == "stream":
            text = ANSI.sub("", "".join(out.get("text", [])))
            if text.strip():
                parts.append("```text\n" + text.rstrip("\n") + "\n```")
            continue
        data = out.get("data", {})
        if "image/png" in data:
            import base64
            raw = data["image/png"]
            raw = raw if isinstance(raw, str) else "".join(raw)
            parts.append(f"![]({media(f'{prefix}-{k}.png', base64.b64decode(raw))})")
        elif "text/markdown" in data:
            parts.append("".join(data["text/markdown"]).rstrip("\n"))
        elif "text/html" in data:
            fragment = clean_html("".join(data["text/html"]))
            rows = table_body_rows(fragment)
            if rows and expected_rows and rows[0] == 0:
                problems.append(f"{prefix}: the result table is empty, but the case expects "
                                f"{expected_rows} rows")
            if "<table" not in fragment and not fragment.strip():
                continue
            parts.append("```{=html}\n" + fragment + "\n```")
        elif "text/plain" in data:
            text = ANSI.sub("", "".join(data["text/plain"]))
            if re.search(r" at 0x[0-9a-fA-F]+>", text):  # the repr of an object: not a result, and not repeatable
                continue
            parts.append("```text\n" + text.rstrip("\n") + "\n```")
    return fix_timestamps("\n\n".join(parts)), problems


def is_hidden_code(source):
    """A cell that only loads the data or runs a lesson case shows its result, not its code."""
    s = source.strip()
    loads = "from exercises.notebook import" in s and "start(" in s
    return s.startswith("case(") or loads or "_state[" in s


# ---------------------------------------------------------------- notebooks

def execute_notebook(path):
    """Run a notebook from a fresh kernel with its saved outputs cleared. Return the notebook."""
    import nbformat
    from nbclient import NotebookClient
    nb = nbformat.read(path, as_version=4)
    for cell in nb.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    kernel = nb.metadata.get("kernelspec", {}).get("name", "python3")
    NotebookClient(nb, timeout=600, kernel_name=kernel, resources={"metadata": {"path": REPO}},
                   allow_errors=False).execute()
    return nb


def case_rows(notebook_name, source):
    """The number of rows that the lesson case of a code cell expects, or None."""
    ids = re.findall(r"\bcase\(\s*['\"]([^'\"]+)['\"]", source)
    if len(ids) != 1:  # a cell with several cases shows several tables
        return None
    try:
        sys.path.insert(0, REPO)
        from exercises import notebook as nbmod
        data = nbmod.load_cases(nbmod.chapter_file(notebook_name[:2]))
        for c in data["cases"]:
            if c["id"] == ids[0]:
                e = c["expect"]
                return len(e["rows"]) if "rows" in e else e.get("row_count")
    except Exception:
        return None
    return None


def notebook_to_markdown(path, media_dir, titles):
    """Run a notebook and return (Markdown, problems)."""
    name = os.path.basename(path)
    stem = os.path.splitext(name)[0]
    try:
        nb = execute_notebook(path)
    except Exception as err:
        from_cell = re.sub(r"\x1b\[[0-9;]*m", "", str(err)).strip().splitlines()
        return "", [f"{name}: the notebook did not run: " + " | ".join(from_cell[-6:])]
    os.makedirs(media_dir, exist_ok=True)

    def media(fname, data):
        rel = os.path.join(os.path.basename(media_dir), f"{stem}-{fname}")
        with open(os.path.join(os.path.dirname(media_dir), rel), "wb") as f:
            f.write(data)
        return rel.replace(os.sep, "/")

    parts, problems = [], []
    for n, cell in enumerate(nb.cells):
        if cell.cell_type == "markdown":
            parts.append(myst_to_pandoc(cell.source, titles))
        elif cell.cell_type == "code":
            if cell.source.strip() and not is_hidden_code(cell.source):
                parts.append("```python\n" + cell.source.rstrip("\n") + "\n```")
            text, probs = output_markdown(cell.get("outputs", []), media, f"cell{n}",
                                          case_rows(name, cell.source))
            problems += [f"{name}: {p}" for p in probs]
            if text:
                parts.append(text)
    return "\n\n".join(parts) + "\n", problems


def notebook_label_titles(paths):
    """Map each chapter label (such as ch03) to its chapter title, from the notebooks."""
    import nbformat
    found = {}
    for p in paths:
        nb = nbformat.read(p, as_version=4)
        for cell in nb.cells:
            if cell.cell_type != "markdown":
                continue
            m = re.match(r"^\(([A-Za-z0-9_-]+)\)=\s*\n+#\s+(.*?)\s*$", cell.source, flags=re.M)
            if m:
                found[m.group(1)] = plain_title(m.group(2))
    return found


# ---------------------------------------------------------------- HTML checks

class _Scan(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.hrefs, self.h1, self._in_h1, self._title = set(), [], [], False, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and a.get("href") is not None:
            self.hrefs.append(a["href"])
        if tag == "h1" and "title" not in (a.get("class") or "").split():
            self._in_h1 = True
            self.h1.append("")

    def handle_endtag(self, tag):
        if tag == "h1":
            self._in_h1 = False

    def handle_data(self, data):
        if self._in_h1:
            self.h1[-1] += data


def scan_html(text):
    """Return (h1 texts without the title block, unresolved links) of an HTML page."""
    s = _Scan()
    s.feed(text)
    bad = []
    for href in s.hrefs:
        if SCHEME.match(href):
            continue
        if href.startswith("#") and href[1:] in s.ids:
            continue
        bad.append(href)
    return [re.sub(r"\s+", " ", t).strip() for t in s.h1], bad


# ---------------------------------------------------------------- build

def load_metadata():
    import yaml
    with open(os.path.join(HERE, "metadata.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def run(cmd, **kw):
    result = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if result.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed ({result.returncode}): {result.stderr.strip()[-1500:]}")
    return result


def build_document(name, title, sources, out_dir):
    """Build one document. Write NAME.pdf, NAME.epub and NAME.manifest.json to out_dir."""
    import datetime
    meta = load_metadata()
    date = datetime.datetime.strptime(str(meta["date"]), "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(int(date.timestamp())), PYTHONPATH=REPO)
    os.environ.update({"SOURCE_DATE_EPOCH": env["SOURCE_DATE_EPOCH"], "PYTHONPATH": REPO})
    work = tempfile.mkdtemp(prefix="fuzzy-book-")
    problems, titles_expected = [], []
    FIXED_STAMP[0] = date.strftime("%Y%m%d%H%M%S")
    startup = os.path.join(work, "ipython", "profile_default", "startup")
    os.makedirs(startup)
    with open(os.path.join(startup, "00-repeatable.py"), "w", encoding="utf-8") as f:
        f.write(STARTUP)
    os.environ["IPYTHONDIR"] = os.path.join(work, "ipython")
    try:
        notebooks = sorted(glob_notebooks())
        labels = notebook_label_titles(notebooks)
        # pass 1: the anchor of each source
        texts = {}
        for src in sources:
            full = os.path.join(REPO, *src.split("/"))
            if src.endswith(".ipynb"):
                print(f"  running {src}", file=sys.stderr, flush=True)
                text, probs = notebook_to_markdown(full, os.path.join(work, "media"), labels)
                problems += probs
            else:
                with open(full, encoding="utf-8") as f:
                    text = strip_front_matter(f.read().replace("\r\n", "\n"))
                text = myst_to_pandoc(text, labels)
            texts[src] = text
        anchors = {}
        for src, text in texts.items():
            stem = posixpath.splitext(posixpath.basename(src))[0]
            texts[src] = with_title_id(text, "doc-" + re.sub(r"[^A-Za-z0-9_-]", "-", stem))
            anchors[src] = title_id(texts[src]) or "doc-" + stem
        body = []
        for src, text in texts.items():
            text, probs = rewrite_links(text, src, anchors, REPO)
            problems += probs
            h1 = first_h1(text)
            if h1:
                titles_expected.append(h1[0])
            body.append(text.rstrip("\n"))
        license_div = ("::: {.license}\n" + meta["license"].rstrip("\n") + "\n:::\n")
        markdown = "\n\n".join(body) + "\n\n" + license_div
        for needle in UNEXPECTED:
            if needle in markdown:
                problems.append(f"{name}: the text holds '{needle}' (an unexpected error)")
        md_path = os.path.join(work, f"{name}.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(markdown)
        shutil.copy(os.path.join(HERE, "book.css"), os.path.join(work, "book.css"))
        with open(os.path.join(work, "head.html"), "w", encoding="utf-8") as f:
            stamp = date.strftime("%Y-%m-%dT%H:%M:%S+00:00")
            f.write(f'<meta name="dcterms.created" content="{stamp}">\n'
                    f'<meta name="dcterms.modified" content="{stamp}">\n')
        common = ["pandoc", md_path, "-f", "markdown-smart-tex_math_dollars-yaml_metadata_block",
                  "--metadata-file", os.path.join(HERE, "metadata.yaml"),
                  "-M", f"title={title}", "-M", f"pagetitle={title}", "-M", f"subtitle=Version {meta['version']}",
                  "-M", f"identifier=urn:fuzzy-data-matching-with-sql:{name}",
                  "--resource-path", f"{work}:{REPO}", "--toc", "--toc-depth=2",
                  "--highlight-style=tango", "--section-divs", "--css", "book.css"]
        epub = os.path.join(out_dir, name + ".epub")
        run(common + ["-t", "epub3", "--epub-chapter-level=1", "-o", epub], cwd=work, env=env)
        page = os.path.join(work, name + ".html")
        run(common + ["-t", "html5", "-s", "-V", "document-css=false", "--include-in-header",
                      os.path.join(work, "head.html"), "-o", page], cwd=work, env=env)
        with open(page, encoding="utf-8") as f:
            page_html = f.read()
        h1, bad_links = scan_html(page_html)
        # WeasyPrint does not break a long unspaced code token (nested function calls) at the box edge;
        # offer a break after each opening bracket of a code block, in the PDF only
        with open(page, "w", encoding="utf-8") as f:
            f.write(allow_code_breaks(page_html))
        problems += [f"{name}: link that goes nowhere: {h}" for h in bad_links]
        import weasyprint
        weasyprint.HTML(filename=page, base_url=work + "/").write_pdf(os.path.join(out_dir, name + ".pdf"))
        manifest = {"name": name, "titles": titles_expected, "h1": h1, "problems": problems}
        with open(os.path.join(out_dir, name + ".manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=1)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return problems


def allow_code_breaks(page_html):
    """Add a zero width space after "(" or "," in the text of each <pre> block, so a long line can wrap at the box edge."""
    def fix(m):
        parts = re.split(r"(<[^>]*>)", m.group(0))
        return "".join(p if p.startswith("<") else re.sub(r"([(,])(?!\s)", "\\1\u200b", p)
                       for p in parts)
    return re.sub(r"<pre\b.*?</pre>", fix, page_html, flags=re.S)


def glob_notebooks():
    return [os.path.join(REPO, f) for f in os.listdir(REPO) if re.match(r"^\d\d-.*\.ipynb$", f)]


# ---------------------------------------------------------------- analyze (PDF facts)

def pdf_facts(path):
    """Pages, text, fonts and text outside the page box of one PDF."""
    info = run(["pdfinfo", path]).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    text = run(["pdftotext", "-enc", "UTF-8", path, "-"]).stdout
    fonts, unembedded = 0, []
    for line in run(["pdffonts", path]).stdout.splitlines()[2:]:
        tokens = line.split()
        if len(tokens) >= 5:
            fonts += 1
            if tokens[-5] != "yes":
                unembedded.append(tokens[0])
    bbox = run(["pdftotext", "-bbox", "-enc", "UTF-8", path, "-"]).stdout
    outside = []
    pages_found = re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', bbox, re.S)
    for number, page in enumerate(pages_found, 1):
        w, h = float(page.group(1)), float(page.group(2))
        for word in re.finditer(
                r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">(.*?)</word>',
                page.group(3)):
            x0, y0, x1, y1 = (float(word.group(i)) for i in range(1, 5))
            if x0 < -0.5 or y0 < -0.5 or x1 > w + 0.5 or y1 > h + 0.5:
                outside.append([number, word.group(5)])
    return {"pages": pages, "text": text, "fonts": fonts, "unembedded": unembedded,
            "outside": outside}


def analyze(directory):
    facts = {}
    for name in sorted(os.listdir(directory)):
        if name.endswith(".pdf"):
            facts[name] = pdf_facts(os.path.join(directory, name))
    with open(os.path.join(directory, "analysis.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f)
    return facts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    b.add_argument("--name", required=True)
    b.add_argument("--title", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("sources", nargs="+")
    a = sub.add_parser("analyze")
    a.add_argument("--dir", required=True)
    args = parser.parse_args(argv)
    if args.command == "analyze":
        analyze(args.dir)
        return 0
    problems = build_document(args.name, args.title, args.sources, args.out)
    for p in problems:
        print("PROBLEM: " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
