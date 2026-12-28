"""Build the project's page for the owner's portfolio.

Writes a self-contained static folder (front page, notebooks as HTML, documents
as HTML, charts) following the portfolio's ADD-A-PROJECT.md:

- every page links /scott/backbar.css and the favicons and starts with the
  shared back bar;
- every page carries a noindex robots tag;
- every link into the site is an absolute /scott/... path;
- the build writes only its own folder and its own screenshot. It never
  writes the portfolio's index.html or styles.css;
- the milestone line under the title and the milestones page are read from
  docs/Site-Milestones.md at every build, so they always match the plan.

Where it writes: the folder named by SITE_DIR, from the environment or from a
.env file in the project folder, or by --out. The folder's name must be
"customer-segmentation" (the project's slug), so a wrong setting cannot empty
some other folder.

Usage:
    python scripts/build_site.py              # uses SITE_DIR
    python scripts/build_site.py --out PATH   # any folder named customer-segmentation
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import os
import re
import shutil
import sys
from pathlib import Path

import markdown
import nbformat
from nbconvert import HTMLExporter

PROJECT = Path(__file__).resolve().parents[1]
SLUG = "customer-segmentation"
BASE = f"/scott/{SLUG}/"
TITLE = "Customer Segmentation for Distributors"
REPO = "https://github.com/schirko/K-means-and-Hierarchical-Clustering"
FOOTER_OWNER = "an IntelliDec LLC project"

NOTEBOOKS = [
    (
        "01-explore-and-prepare",
        "Explore and prepare",
        "Phase 1: 440 wholesale customers, why spending needs a log step, and how k-means and hierarchical clustering work",
    ),
    (
        "02-cluster-the-customers",
        "Cluster the customers",
        "Four kinds of evidence on the number of groups, two methods compared, and two groups described in money",
    ),
    (
        "03-customers-slipping-away",
        "Customers slipping away",
        "Each store's own ordering rhythm as a warning sign, backtested: 91% to 95% of 'gone quiet' stores did not order again",
    ),
    (
        "04-customers-who-buy-alike",
        "Customers who buy alike",
        "2,085 Iowa stores in three buying groups, checked against a second method, the calendar and unusual stores",
    ),
    (
        "05-customers-who-do-not-fit-their-label",
        "Customers who don't fit their label",
        "A tested confidence margin for every store, and 132 stores whose kind of business and buying disagree",
    ),
    (
        "06-where-each-group-is",
        "Where each group is",
        "Stores placed by zip code and a shuffle test for gathering: one group sits in six cities, slipping away is everywhere",
    ),
]

DOCS = [
    ("Project-Brief", "Project Brief", "Why the tool is built, for whom, what is in and out of scope"),
    (
        "Beginning-End-Development-Guide",
        "Development Guide",
        "Every step, what was built, why and how it was checked; tools, decisions and the change log",
    ),
    (
        "Learning-Guide",
        "Learning Guide",
        "Plain-language explanation of the methods, what each notebook showed and why decisions were made",
    ),
    ("Tool-Design", "Tool Design", "The four questions, the design decisions and the plan for the tool's pages"),
    ("Market-Research", "Market Research", "What already exists and why small wholesale distributors were chosen"),
]
DATA_DOC = ("Data-Sources", "Data Sources", "Every dataset: where it came from, its licence and how it was checked")

# (notebook, chart number in that notebook, file name on the site)
CHARTS = [
    ("02-cluster-the-customers", 4, "wholesale-customer-groups-share-of-spending-by-category.png"),
    ("03-customers-slipping-away", 3, "early-warning-backtest-stores-gone-quiet.png"),
    ("04-customers-who-buy-alike", 2, "iowa-store-groups-what-each-group-buys.png"),
    ("05-customers-who-do-not-fit-their-label", 1, "border-margin-check-shaky-cluster-placements.png"),
    ("06-where-each-group-is", 1, "iowa-customer-groups-map-by-zip-code.png"),
    ("06-where-each-group-is", 2, "tequila-brandy-buyers-share-by-iowa-city.png"),
]

BACKBAR_SVG = (
    '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"/><path d="m12 19-7-7 7-7"/></svg>'
)
BACKBAR = (
    f'<div class="sx-backbar"><a class="sx-back" href="/scott/">{BACKBAR_SVG} Portfolio</a>'
    f'<span class="sx-crumb">{TITLE}</span><span class="sx-links">'
    f'<a href="{BASE}">Overview</a><a href="{BASE}notebooks/">Notebooks</a><a href="{BASE}milestones/">Milestones</a>'
    f'<a href="{BASE}docs/">Docs</a></span></div>'
)
HEAD_LINKS = """<meta name="robots" content="noindex, nofollow">
<link rel="stylesheet" href="/scott/backbar.css">
<link rel="icon" href="/scott/favicon.ico" sizes="32x32">
<link rel="icon" type="image/png" sizes="16x16" href="/scott/favicon-16.png">
<link rel="icon" type="image/png" sizes="32x32" href="/scott/favicon-32.png">
<link rel="apple-touch-icon" href="/scott/apple-touch-icon.png">"""
GENERATED = "<!-- Generated by K-means-and-Hierarchical-Clustering/scripts/build_site.py. Edit that project, not this file: the next build overwrites it. -->"


# ---------- where to write ----------


def site_dir_from_env(project: Path = PROJECT) -> str | None:
    if os.environ.get("SITE_DIR"):
        return os.environ["SITE_DIR"]
    env = project / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("SITE_DIR="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def check_out_dir(out: Path) -> Path:
    out = Path(out).resolve()
    if out.name != SLUG:
        raise SystemExit(f"Refusing to build into {out}: the folder must be named {SLUG}")
    if out.parent == out or out.parent.name == "":
        raise SystemExit(f"Refusing to build into {out}")
    return out


# ---------- page pieces ----------


def page(title: str, description: str, body: str, css: str, built: str) -> str:
    return f"""<!doctype html>
{GENERATED}
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{HEAD_LINKS}
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<style>
{css}
</style>
</head>
<body>
{BACKBAR}
<div class="wrap">
{body}
<footer><a href="/scott/">Portfolio</a> · Page built {built}. {FOOTER_OWNER[0].upper() + FOOTER_OWNER[1:]}.
Code and full records: <a href="{REPO}">GitHub</a>.</footer>
</div>
</body>
</html>
"""


def list_items(entries, folder: str) -> str:
    rows = []
    for i, (stem, title, blurb) in enumerate(entries, start=1):
        num = f'<span class="num">{i:02d}</span>' if folder == "notebooks" else ""
        rows.append(
            f'  <li><a href="{BASE}{folder}/{stem}.html">{num}<span class="nbtitle">{html.escape(title)}</span></a>'
            f'<span class="blurb">{html.escape(blurb)}</span></li>'
        )
    return "\n".join(rows)


# ---------- milestones ----------


def read_milestones(path: Path) -> list[dict]:
    """The table in Site-Milestones.md (# | Milestone | Status | Target date | Done date), in its own order.
    Anything in [square brackets] is internal detail and is dropped."""
    rows, in_table = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not in_table:
            in_table = len(cells) >= 5 and cells[0] == "#" and cells[1].lower() == "milestone"
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        number, name, status, _target, done = cells[:5]
        rows.append(
            {
                "number": number,
                "name": re.sub(r"\s*\[[^\]]*\]", "", name).strip(),
                "status": status,
                "done": "" if done in ("", "-", "—", "–") else done,
            }
        )
    return rows


def short_name(name: str) -> str:
    """'Phase 3: tool design (features, security, hosting) agreed' -> 'Tool design agreed'."""
    name = re.sub(r"^Phase \d+:\s*", "", name)
    name = re.sub(r"\s*\([^)]*\)", "", name).strip()
    return name[:1].upper() + name[1:]


def current_milestone(rows: list[dict]) -> dict | None:
    """The first milestone in progress; if none, the first not yet done; None when all are done."""
    for wanted in (lambda r: r["status"].lower() == "in progress", lambda r: r["status"].lower() != "done"):
        for r in rows:
            if wanted(r):
                return r
    return None


def milestone_line(rows: list[dict]) -> str:
    """One line for under the title, e.g. 'Milestone 9 of 13 · Tool design agreed (in progress)'."""
    now = current_milestone(rows)
    if now is None:
        return f"All {len(rows)} milestones done"
    return f"Milestone {now['number']} of {len(rows)} · {short_name(now['name'])} ({now['status'].lower()})"


def milestone_table(rows: list[dict]) -> str:
    body = []
    for r in rows:
        cls = "done" if r["status"].lower() == "done" else ("now" if r["status"].lower() == "in progress" else "")
        body.append(
            f"  <tr><td>{html.escape(r['number'])}</td><td>{html.escape(r['name'])}</td>"
            f'<td><span class="ms-status {cls}">{html.escape(r["status"])}</span></td>'
            f"<td>{html.escape(r['done']) or '&ndash;'}</td></tr>"
        )
    return (
        '<div class="ms-wrap"><table class="ms-table">\n'
        "  <thead><tr><th>#</th><th>Milestone</th><th>Status</th><th>Done</th></tr></thead>\n<tbody>\n"
        + "\n".join(body)
        + "\n</tbody></table></div>"
    )


# ---------- charts ----------


def notebook_charts(path: Path) -> list[bytes]:
    nb = nbformat.read(path, as_version=4)
    charts = []
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        for out in cell.get("outputs", []):
            data = out.get("data", {})
            if "image/png" in data:
                charts.append(base64.b64decode(data["image/png"]))
    return charts


# ---------- notebooks ----------

_SCRIPT_SRC = re.compile(r'<script[^>]*\bsrc="https?://[^"]*"[^>]*>\s*</script>\s*', re.I)


def notebook_page(path: Path, title: str, built: str) -> str:
    exporter = HTMLExporter(template_name="lab")
    body, _ = exporter.from_filename(str(path))
    body = _SCRIPT_SRC.sub("", body)  # require.js and MathJax from CDNs: the notebooks need neither
    body = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)} · {TITLE}</title>", body, count=1, flags=re.S)
    body = body.replace("<head>", f"<head>\n{HEAD_LINKS}", 1)
    body = re.sub(r"(<body[^>]*>)", r"\1\n" + BACKBAR.replace("\\", "\\\\"), body, count=1)
    note = (
        f'<p style="max-width:1100px;margin:12px auto;padding:0 20px;font:14px/1.5 system-ui,sans-serif;color:#4a524d">'
        f'Notebook from <a href="{REPO}/blob/main/notebooks/{path.name}">{path.name}</a>, exported {built}. '
        f"{FOOTER_OWNER[0].upper() + FOOTER_OWNER[1:]}.</p>"
    )
    body = body.replace("</body>", note + "\n</body>", 1)
    return GENERATED + "\n" + body


# ---------- documents ----------


def rewrite_links(md_text: str, published: set[str], source_folder: str) -> str:
    """Point links at published pages, or at the file on GitHub."""

    def fix(match):
        text, target = match.group(1), match.group(2)
        if re.match(r"^[a-z]+:", target) or target.startswith(("#", "/")):
            return match.group(0)
        file, _, anchor = target.partition("#")
        anchor = f"#{anchor}" if anchor else ""
        stem = Path(file).stem
        if file.endswith(".md") and stem in published:
            return f"[{text}]({BASE}docs/{stem}.html{anchor})"
        repo_path = (Path(source_folder) / file).as_posix()
        return f"[{text}]({REPO}/blob/main/{repo_path}{anchor})"

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", fix, md_text)


def doc_page(
    md_path: Path, title: str, blurb: str, published: set[str], source_folder: str, css: str, built: str
) -> str:
    text = md_path.read_text(encoding="utf-8")
    text = re.sub(r"\n---\s*\nIntelliDec LLC\s*$", "\n", text)  # the page has its own footer
    text = rewrite_links(text, published, source_folder)
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc", "sane_lists"])
    note = (
        f'<p class="note">Rendered from <a href="{REPO}/blob/main/{source_folder}/{md_path.name}">'
        f"{source_folder}/{md_path.name}</a> on {built}. The project folder's copy is the source of truth.</p>"
    )
    return page(f"{title} · {TITLE}", blurb, f'<div class="doc">{note}\n{body}</div>', css, built)


# ---------- the build ----------


def build(out: Path, project: Path = PROJECT, today: dt.date | None = None) -> dict:
    out = check_out_dir(out)
    today = today or dt.date.today()
    built = f"{today:%B} {today.day}, {today.year}"
    css = (project / "site" / "page.css").read_text(encoding="utf-8")

    if out.exists():
        shutil.rmtree(out)  # the folder is ours alone; each build starts clean
    for sub in ("images", "notebooks", "docs", "milestones"):
        (out / sub).mkdir(parents=True)

    # charts
    for stem, number, name in CHARTS:
        charts = notebook_charts(project / "notebooks" / f"{stem}.ipynb")
        if number > len(charts):
            raise SystemExit(f"{stem} has {len(charts)} charts; chart {number} is missing. Has the notebook been run?")
        (out / "images" / name).write_bytes(charts[number - 1])

    # front page
    milestones = read_milestones(project / "docs" / "Site-Milestones.md")
    line = milestone_line(milestones)
    body = (project / "site" / "index.html").read_text(encoding="utf-8")
    body = (
        body.replace("{{MILESTONE_LINE}}", html.escape(line))
        .replace("{{TITLE}}", TITLE)
        .replace("{{BASE}}", BASE)
        .replace("{{REPO}}", REPO)
        .replace("{{NOTEBOOK_LIST}}", list_items(NOTEBOOKS, "notebooks"))
        .replace("{{DOC_LIST}}", list_items(DOCS + [DATA_DOC], "docs"))
    )
    if "{{" in body:
        raise SystemExit("site/index.html has a placeholder the build does not fill")
    description = (
        "Customer segmentation for small wholesale distributors: which customers buy alike, which are "
        "slipping away, which don't fit their label and where each group is, tested on 2.49 million "
        "Iowa invoice lines."
    )
    (out / "index.html").write_text(page(TITLE, description, body, css, built), encoding="utf-8")

    # notebooks
    for stem, title, _ in NOTEBOOKS:
        (out / "notebooks" / f"{stem}.html").write_text(
            notebook_page(project / "notebooks" / f"{stem}.ipynb", title, built), encoding="utf-8"
        )
    nb_body = (
        f'<header><div class="kicker">{TITLE}</div><h1>The notebooks</h1>'
        f'<p class="lede">Each step as code, its result, and a plain-language reading of it.</p></header>\n'
        f'<ul class="nbs">\n{list_items(NOTEBOOKS, "notebooks")}\n</ul>'
    )
    (out / "notebooks" / "index.html").write_text(
        page(f"Notebooks · {TITLE}", "The project's six analysis notebooks.", nb_body, css, built), encoding="utf-8"
    )

    # milestones
    done = sum(r["status"].lower() == "done" for r in milestones)
    ms_body = (
        f'<header><div class="kicker">{TITLE}</div><h1>Milestones</h1>'
        f'<p class="lede">The project runs on a written plan. This list is read from the plan each time the page is '
        f"built: {done} of {len(milestones)} milestones are done.</p>"
        f'<p class="milestone">{html.escape(line)}</p></header>\n'
        f"{milestone_table(milestones)}\n"
        f'<p class="ms-note">Dates are when each milestone was finished. The full plan, with notes, is '
        f'<a href="{REPO}/blob/main/docs/Site-Milestones.md">Site-Milestones.md</a> in the repository.</p>'
    )
    (out / "milestones" / "index.html").write_text(
        page(
            f"Milestones · {TITLE}",
            "The project's plan: each milestone, its status and the date it was done.",
            ms_body,
            css,
            built,
        ),
        encoding="utf-8",
    )

    # documents
    published = {stem for stem, _, _ in DOCS}
    for stem, title, blurb in DOCS:
        (out / "docs" / f"{stem}.html").write_text(
            doc_page(project / "docs" / f"{stem}.md", title, blurb, published, "docs", css, built), encoding="utf-8"
        )
    (out / "docs" / f"{DATA_DOC[0]}.html").write_text(
        doc_page(project / "data" / "README.md", DATA_DOC[1], DATA_DOC[2], published, "data", css, built),
        encoding="utf-8",
    )
    doc_body = (
        f'<header><div class="kicker">{TITLE}</div><h1>Documents</h1>'
        f'<p class="lede">The project\'s records, rendered from the documents in its repository.</p></header>\n'
        f'<ul class="nbs">\n{list_items(DOCS + [DATA_DOC], "docs")}\n</ul>'
    )
    (out / "docs" / "index.html").write_text(
        page(f"Documents · {TITLE}", "The project's documents.", doc_body, css, built), encoding="utf-8"
    )

    # screenshot for the portfolio card (owned by this project)
    shot = project / "site" / f"{SLUG}.png"
    wrote_shot = False
    if shot.exists():
        target = out.parent / "images" / "screenshots" / f"{SLUG}.png"
        if target.parent.is_dir():
            shutil.copyfile(shot, target)
            wrote_shot = True

    files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    return {"out": out, "files": files, "screenshot": wrote_shot, "built": built, "milestone_line": line}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", help=f"folder to build into (must be named {SLUG}); default: SITE_DIR")
    args = parser.parse_args(argv)
    target = args.out or site_dir_from_env()
    if not target:
        print("Set SITE_DIR in .env (see docs\\Training-Guide.md) or pass --out.", file=sys.stderr)
        return 2
    result = build(Path(target))
    size = sum((result["out"] / f).stat().st_size for f in result["files"])
    print(f"Built {len(result['files'])} files ({size / 1e6:.1f} MB) in {result['out']}")
    print(f"Milestone line: {result['milestone_line']}")
    print(f"Screenshot copied to the portfolio: {'yes' if result['screenshot'] else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
