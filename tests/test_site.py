"""Tests for the portfolio page build (scripts/build_site.py).

They build the site into a temporary copy of the portfolio folder and check the
portfolio's rules from ADD-A-PROJECT.md, plus this project's own privacy rules.
"""

import datetime as dt
import importlib.util
import re
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_site", PROJECT / "scripts" / "build_site.py")
build_site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_site)

PORTFOLIO_INDEX = "<html>the portfolio's own page</html>"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("portfolio") / "scott"
    (root / "images" / "screenshots").mkdir(parents=True)
    (root / "index.html").write_text(PORTFOLIO_INDEX)
    (root / "styles.css").write_text("/* portfolio */")
    result = build_site.build(root / "customer-segmentation", today=dt.date(2026, 12, 18))
    return root, result


def _pages(out):
    return sorted(out.rglob("*.html"))


def test_builds_the_expected_files(built):
    root, result = built
    files = set(result["files"])
    assert "index.html" in files
    assert {f"notebooks/{stem}.html" for stem, _, _ in build_site.NOTEBOOKS} <= files
    assert {f"docs/{stem}.html" for stem, _, _ in build_site.DOCS} <= files
    assert {"notebooks/index.html", "docs/index.html", "docs/Data-Sources.html"} <= files
    assert {f"images/{name}" for _, _, name in build_site.CHARTS} <= files


def test_never_touches_the_portfolio_page(built):
    root, _ = built
    assert (root / "index.html").read_text() == PORTFOLIO_INDEX
    assert (root / "styles.css").read_text() == "/* portfolio */"


def test_screenshot_goes_only_to_its_own_name(built):
    root, result = built
    assert result["screenshot"] is True
    shots = list((root / "images" / "screenshots").iterdir())
    assert [p.name for p in shots] == ["customer-segmentation.png"]


def test_every_page_has_the_back_bar_noindex_and_favicons(built):
    _, result = built
    for page in _pages(result["out"]):
        text = page.read_text(encoding="utf-8")
        assert '<meta name="robots" content="noindex, nofollow">' in text, page
        assert 'href="/scott/backbar.css"' in text, page
        assert 'href="/scott/favicon.ico"' in text, page
        body = text.split("<body", 1)[1].split(">", 1)[1].lstrip()
        assert body.startswith('<div class="sx-backbar">'), page
        assert f'<span class="sx-crumb">{build_site.TITLE}</span>' in text, page


def test_no_page_defines_portfolio_classes_or_copies_the_back_bar(built):
    _, result = built
    assert not (result["out"] / "backbar.css").exists()
    for page in _pages(result["out"]):
        assert not re.search(r"\.sx-[a-z-]+\s*\{", page.read_text(encoding="utf-8")), page


def test_every_internal_link_is_absolute_and_resolves(built):
    _, result = built
    out = result["out"]
    for page in _pages(out):
        text = page.read_text(encoding="utf-8")
        for target in re.findall(r'(?:href|src)="([^"]+)"', text):
            if target.startswith(("http://", "https://", "#", "mailto:", "data:")):
                continue
            assert target.startswith("/scott/"), f"{page.name}: relative link {target}"
            if target.startswith(build_site.BASE):
                path = target[len(build_site.BASE) :].split("#")[0]
                file = out / path / "index.html" if path == "" or path.endswith("/") else out / path
                assert file.exists(), f"{page.name}: broken link {target}"


def test_no_external_scripts(built):
    _, result = built
    for page in _pages(result["out"]):
        assert not re.search(r'<script[^>]*\bsrc="https?://', page.read_text(encoding="utf-8")), page


def test_no_personal_details_and_the_footer_names_the_company(built):
    _, result = built
    for page in _pages(result["out"]):
        text = page.read_text(encoding="utf-8")
        assert "schirkofsky" not in text.lower(), page
        assert "gmail" not in text.lower(), page
    front = (result["out"] / "index.html").read_text(encoding="utf-8")
    assert "An IntelliDec LLC project." in front


def test_refuses_a_folder_with_another_name(tmp_path):
    with pytest.raises(SystemExit, match="must be named"):
        build_site.build(tmp_path / "scott")


def test_reads_site_dir_from_a_dot_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("SITE_DIR", raising=False)
    (tmp_path / ".env").write_text('OTHER=1\nSITE_DIR="B:\\Somewhere\\scott\\customer-segmentation"\n')
    assert build_site.site_dir_from_env(tmp_path) == "B:\\Somewhere\\scott\\customer-segmentation"


def test_document_links_point_to_pages_or_github():
    md = "[a](Market-Research.md#what-already-exists) [b](Security.md) [c](https://x.org) [d](#top)"
    out = build_site.rewrite_links(md, {"Market-Research"}, "docs")
    assert f"[a]({build_site.BASE}docs/Market-Research.html#what-already-exists)" in out
    assert f"[b]({build_site.REPO}/blob/main/docs/Security.md)" in out
    assert "[c](https://x.org)" in out and "[d](#top)" in out


# ---------- milestone line and milestones page (portfolio request, 2026-12-20) ----------

SAMPLE_PLAN = """## Current Status

- **Status:** In Progress

| # | Milestone | Status | Target date | Done date |
|---|---|---|---|---|
| 1 | Project setup [items 1 to 3] | Done | — | 2026-12-11 |
| 2 | Phase 3: tool design (features, security, hosting) agreed | In Progress | — | — |
| 3 | Phase 3: tool built | In Progress | — | — |
| 4 | Live | Planned | — | — |

| not | the | plan | table | row |
"""


def test_milestones_are_read_without_internal_detail(tmp_path):
    plan = tmp_path / "Site-Milestones.md"
    plan.write_text(SAMPLE_PLAN, encoding="utf-8")
    rows = build_site.read_milestones(plan)
    assert [r["number"] for r in rows] == ["1", "2", "3", "4"]
    assert rows[0] == {"number": "1", "name": "Project setup", "status": "Done", "done": "2026-12-11"}
    assert rows[1]["done"] == ""
    assert build_site.milestone_line(rows) == "Milestone 2 of 4 · Tool design agreed (in progress)"
    planned_only = [dict(r, status="Done") if r["number"] in ("1", "2", "3") else r for r in rows]
    assert build_site.milestone_line(planned_only) == "Milestone 4 of 4 · Live (planned)"
    assert build_site.milestone_line([dict(r, status="Done") for r in rows]) == "All 4 milestones done"


def test_front_page_shows_the_milestone_line_under_the_title(built):
    _, result = built
    front = (result["out"] / "index.html").read_text(encoding="utf-8")
    line = build_site.milestone_line(build_site.read_milestones(PROJECT / "docs" / "Site-Milestones.md"))
    expected = (
        f'<p class="milestone"><a href="/scott/customer-segmentation/milestones/">{line.replace("&", "&amp;")}</a></p>'
    )
    assert expected in front
    assert front.index("<h1>") < front.index(expected) < front.index('class="lede"')


def test_milestones_page_lists_every_milestone(built):
    _, result = built
    assert "milestones/index.html" in result["files"]
    text = (result["out"] / "milestones" / "index.html").read_text(encoding="utf-8")
    rows = build_site.read_milestones(PROJECT / "docs" / "Site-Milestones.md")
    assert text.count("<tr><td>") == len(rows)
    for r in rows:
        assert f"<td>{r['number']}</td>" in text
        if r["status"] == "Done":
            assert r["done"] in text, f"milestone {r['number']} is Done but has no done date"
    assert "[" not in "".join(r["name"] for r in rows)


def test_back_bar_links_the_milestones_page(built):
    _, result = built
    for page in _pages(result["out"]):
        text = page.read_text(encoding="utf-8")
        links = text.split('<span class="sx-links">', 1)[1].split("</span>", 1)[0]
        assert '<a href="/scott/customer-segmentation/milestones/">Milestones</a>' in links, page
