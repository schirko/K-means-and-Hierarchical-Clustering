"""The web tool's FastAPI app.

Run locally:  uvicorn app.main:app --reload   (then open http://127.0.0.1:8000)

The visitor's path through the tool:
  1. Start page: choose a file.          POST /upload  -> the file is held in memory, columns are guessed
  2. Match the columns: confirm them.    POST /check   -> the file is checked
  3. Answer: who is slipping away.       POST /slipping -> overdue, buying less and gone quiet customers,
                                                         judged as of the last date in the file
     Answer: who buys alike.             POST /alike    -> groups by the make-up of spend (needs a product column)
     Answer: who doesn't fit their label. POST /labels -> grouped customers whose group differs from the one
                                                         typical of their label (needs product and label columns)
     Answer: where each group is.        POST /places -> a map per group, whether each is gathered, and zip areas
                                                         (needs product and zip columns)
     Download any answer's full list.    POST /slipping.csv, /alike.csv, /labels.csv, /places.csv -> a CSV in memory
  4. Delete my file now (any page).      POST /forget  -> the file is removed from memory at once
  Or, instead of step 1: Try the sample. POST /demo    -> the built-in sample is held like an upload

The sample (data/sample/iowa-sample-sales.csv, made from public data) is read once at start-up and
shared by every visitor who tries it; each visitor still gets their own token.

Privacy rules every response follows (see docs/Security.md):
- an X-Robots-Tag noindex header, set by middleware so errors and static files get it too;
- a strict Content-Security-Policy: no scripts, styles or fonts from other sites;
- uploaded files are held in memory only (app/uploads.py, app/store.py), never on disk or in logs.

Run it as ONE process: the held files live in this process's memory.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from segmentation.alike import BORDER_AT, LEAN_AT, LEAN_POINTS, RESAMPLES, find_groups, firmness, spend_by_product
from segmentation.columns import HELP, LABELS, OPTIONAL, REQUIRED, ROLES, check_mapping, guess_roles, latest_by_customer
from segmentation.filecheck import check_file, month_bars_svg
from segmentation.geo import load_zip_centres
from segmentation.misfits import (
    MIN_LABEL_CUSTOMERS,
    MIN_SHARE,
    MISFIT,
    MISFIT_BORDER,
    NOT_JUDGED,
    SPREAD,
    TOO_FEW,
    VERDICTS,
    find_misfits,
    latest_labels,
)
from segmentation.places import (
    AT_RISK,
    GATHER_MILES,
    GATHERED,
    GATHERED_P,
    NO_NEIGHBOURS,
    SHUFFLES,
    TEST_MAX_CUSTOMERS,
    find_places,
    group_map_svg,
)
from segmentation.slipping import BUYING_LESS, GONE_QUIET, OVERDUE, STATUS_TEXT, customer_days, find_slipping

from . import downloads
from . import settings as S
from .store import MemoryStore, StoreFull
from .uploads import UploadError, read_file_field, read_table

HERE = Path(__file__).resolve().parent

SECURITY_HEADERS = [
    (b"x-robots-tag", S.ROBOTS.encode()),
    (b"x-content-type-options", b"nosniff"),
    (b"referrer-policy", b"no-referrer"),
    (b"x-frame-options", b"DENY"),
    (b"strict-transport-security", b"max-age=31536000"),
    (b"permissions-policy", b"camera=(), microphone=(), geolocation=()"),
    (
        b"content-security-policy",
        b"default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
        b"form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
    ),
]


async def with_security_headers(app, scope, receive, send):
    """Run ``app`` and add the privacy and security headers to every response it sends."""
    if scope["type"] != "http":
        await app(scope, receive, send)
        return

    async def send_with_headers(message):
        if message["type"] == "http.response.start":
            names = {name for name, _ in SECURITY_HEADERS}
            headers = [(n, v) for n, v in message.get("headers", []) if n.lower() not in names]
            message["headers"] = headers + SECURITY_HEADERS
        await send(message)

    await app(scope, receive, send_with_headers)


class ToolApp(FastAPI):
    """FastAPI with the security headers applied outside everything else.

    Ordinary middleware runs inside Starlette's last-resort error handler, so a crash's
    "500" page would leave without the headers. Wrapping the whole app here means every
    response gets them, crashes included.
    """

    async def __call__(self, scope, receive, send):
        await with_security_headers(super().__call__, scope, receive, send)


SMALL_FORM_BYTES = 64 * 1024
SAMPLE_MAX_ROWS = 200_000  # the sample has 80,372 rows (one per store, day and product group)
LIST_LIMIT = 25  # customers shown in each list on the slipping-away page
AREA_LIMIT = 15  # zip areas shown on the map page (the download has every customer)


async def small_form(request: Request):
    """Read a small form of plain fields (the token and column choices).

    Only url-encoded forms are accepted: a multipart form could carry a file, and FastAPI's
    usual parser would write a large one to disk. The size is capped too.
    """
    ctype = request.headers.get("content-type", "").split(";")[0].strip().lower()
    length = request.headers.get("content-length", "")
    if ctype != "application/x-www-form-urlencoded" or (length.isdigit() and int(length) > SMALL_FORM_BYTES):
        raise UploadError("That request could not be read. Please use the buttons on the page.")
    return await request.form(max_fields=50)


def _form_value(form, name: str) -> str | None:
    value = form.get(name)
    return value.strip() if isinstance(value, str) and value.strip() else None


def create_app(settings: S.Settings | None = None, store: MemoryStore | None = None) -> FastAPI:
    settings = settings or S.Settings.from_env()
    if store is None:  # (not "store or ...": an empty store counts as false)
        store = MemoryStore(minutes=settings.hold_minutes, max_bytes=settings.max_held_bytes)
    app = ToolApp(title=S.TITLE, docs_url=None, redoc_url=None, openapi_url=None, debug=False)
    app.state.store = store
    try:
        sample = settings.sample_file.read_bytes()  # read once; shared, never written
    except OSError:
        sample = None  # no sample shipped: the demo button is hidden
    try:
        zip_centres = load_zip_centres(settings.zip_centres_file)  # read once; about 34,000 rows
    except OSError:
        zip_centres = None  # not shipped: the map page says so instead of failing
    except ValueError:
        zip_centres = None  # damaged
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    templates = Jinja2Templates(directory=HERE / "templates")
    common = {
        "title": S.TITLE,
        "footer": S.FOOTER,
        "project_page": S.PROJECT_PAGE,
        "code_url": S.CODE_URL,
        "max_mb": f"{settings.max_upload_mb:g}",
        "max_rows": f"{settings.max_rows:,}",
        "hold_minutes": f"{settings.hold_minutes:g}",
        "labels": LABELS,
        "help": HELP,
        "required": REQUIRED,
        "optional": OPTIONAL,
        "has_sample": sample is not None,
        "sample_source": S.SAMPLE_SOURCE,
        "sample_source_url": S.SAMPLE_SOURCE_URL,
        "sample_licence": S.SAMPLE_LICENCE,
        "sample_licence_url": S.SAMPLE_LICENCE_URL,
    }

    def render(request, name, status=200, private=False, **values):
        response = templates.TemplateResponse(request, name, {**common, **values}, status_code=status)
        if private:
            response.headers["cache-control"] = "no-store"  # the page shows the visitor's own data
        return response

    def problem(request, message, status=400):
        return render(request, "problem.html", status=status, message=message)

    def show_match(request, token, held, summary, chosen=None, problems=(), status=200):
        guesses = guess_roles(summary.table)
        if chosen is None:
            chosen = {r: g.column for r, g in guesses.items()}
        preview = summary.table.head(5)
        return render(
            request,
            "match.html",
            status=status,
            private=True,
            token=token,
            filename=held.filename,
            demo=held.demo,
            size=f"{len(held.data) / (1024 * 1024):.1f}",
            summary=summary,
            guesses=guesses,
            chosen=chosen,
            problems=list(problems),
            preview_columns=list(preview.columns),
            preview_rows=preview.values.tolist(),
        )

    @app.get("/", response_class=HTMLResponse)
    async def start(request: Request):
        return render(request, "start.html")

    @app.post("/upload", response_class=HTMLResponse)
    async def upload(request: Request):
        try:
            filename, data = await read_file_field(
                request.headers.get("content-type", ""),
                request.headers.get("content-length"),
                request.stream(),
                settings.max_upload_bytes,
            )
            summary = read_table(data, settings.max_rows)
            token = store.put(filename, data)
        except UploadError as error:
            return problem(request, error.message, error.status)
        except StoreFull:
            return problem(
                request,
                "The tool is busy holding other visitors' files right now. Please try again in a few minutes.",
                503,
            )
        return show_match(request, token, store.get(token), summary)

    @app.post("/demo", response_class=HTMLResponse)
    async def demo(request: Request):
        try:
            await small_form(request)
        except UploadError as error:
            return problem(request, error.message, error.status)
        if sample is None:
            return problem(request, "The sample file is not available right now. You can still upload your own.", 503)
        try:
            # The sample is our own fixed file, so the visitors' row limit does not apply to it.
            summary = read_table(sample, max(settings.max_rows, SAMPLE_MAX_ROWS))
        except UploadError:  # a damaged sample: say so plainly rather than crash
            return problem(request, "The sample file could not be read. You can still upload your own.", 503)
        token = store.put(S.SAMPLE_NAME, sample, demo=True)
        return show_match(request, token, store.get(token), summary)

    async def held_and_mapping(request: Request):
        """Read a small form holding a token and a choice of columns. Returns (page, None) on a problem."""
        try:
            form = await small_form(request)
        except UploadError as error:
            return problem(request, error.message, error.status), None
        token = _form_value(form, "token")
        held = store.get(token)
        if held is None:
            return problem(
                request,
                f"Your file is no longer held. Files are deleted {settings.hold_minutes:g} "
                "minutes after they were last used, or when you delete them. Please upload "
                "it again.",
                410,
            ), None
        try:
            summary = read_table(held.data, max(settings.max_rows, SAMPLE_MAX_ROWS) if held.demo else settings.max_rows)
        except UploadError as error:  # pragma: no cover - it was read once already
            return problem(request, error.message, error.status), None
        mapping = {role: _form_value(form, role) for role in ROLES}
        problems = check_mapping(mapping, summary.columns)
        if problems:
            return show_match(request, token, held, summary, chosen=mapping, problems=problems, status=422), None
        return None, (token, held, summary, mapping)

    @app.post("/check", response_class=HTMLResponse)
    async def check(request: Request):
        page, found = await held_and_mapping(request)
        if page is not None:
            return page
        token, held, summary, mapping = found
        result = check_file(summary.table, mapping)
        return render(
            request,
            "checked.html",
            private=True,
            token=token,
            filename=held.filename,
            demo=held.demo,
            mapping=mapping,
            result=result,
            chart=month_bars_svg(result.monthly),
        )

    async def slipping_result(request: Request):
        """Read the form and work out who is slipping away. Returns (page, None) on a problem."""
        page, found = await held_and_mapping(request)
        if page is not None:
            return page, None
        token, held, summary, mapping = found
        days = customer_days(summary.table, mapping)
        if days.empty:
            return problem(
                request,
                "No line in the file has a readable customer, date and amount, so there is "
                "nothing to judge. The file check page shows what could not be read.",
                422,
            ), None
        return None, (token, held, mapping, find_slipping(days))

    def group_customers(request: Request, summary, mapping):
        """Group the customers of a table already read. Returns (page, None) on a problem, else (None, (result, no_product))."""
        if not mapping.get("product"):
            return problem(
                request,
                "Grouping customers by what they buy needs a product or product group column. "
                "Go back to matching the columns and choose one.",
                422,
            ), None
        spend, order_days, no_product = spend_by_product(summary.table, mapping)
        if spend.empty:
            return problem(
                request,
                "No line in the file has a readable customer, date, amount and product, so "
                "there is nothing to group. The file check page shows what could not be read.",
                422,
            ), None
        return None, (find_groups(spend, order_days), no_product)

    async def alike_result(request: Request):
        """Read the form and group the customers. Returns (page, None) on a problem."""
        page, found = await held_and_mapping(request)
        if page is not None:
            return page, None
        token, held, summary, mapping = found
        page, grouped = group_customers(request, summary, mapping)
        if page is not None:
            return page, None
        return None, (token, held, mapping, *grouped)

    async def labels_result(request: Request):
        """Read the form, group the customers and check them against their labels. Returns (page, None) on a problem."""
        page, found = await held_and_mapping(request)
        if page is not None:
            return page, None
        token, held, summary, mapping = found
        if not mapping.get("account_type"):
            return problem(
                request,
                "Checking customers against their labels needs a column with your own label for each customer, "
                "such as an account type or customer type. Go back to matching the columns and choose one.",
                422,
            ), None
        page, grouped = group_customers(request, summary, mapping)
        if page is not None:
            return page, None
        groups, _ = grouped
        if groups.k is None:
            return problem(
                request, "There are no groups to check labels against: " + groups.caveats[0].detail, 422
            ), None
        labels, changed = latest_labels(summary.table, mapping)
        zips = (
            latest_by_customer(summary.table, mapping["customer"], mapping["zip"], mapping["date"])[0]
            if mapping.get("zip")
            else None
        )
        return None, (token, held, mapping, groups, find_misfits(groups, labels, changed, zips))

    async def places_result(request: Request):
        """Read the form, group the customers, judge them and place them. Returns (page, None) on a problem."""
        page, found = await held_and_mapping(request)
        if page is not None:
            return page, None
        token, held, summary, mapping = found
        if not mapping.get("zip"):
            return problem(
                request,
                "Putting customers on a map needs a zip code column. Go back to matching the columns and choose one.",
                422,
            ), None
        if zip_centres is None:
            return problem(
                request, "The map's zip code data is not available right now. The other answers still work.", 503
            ), None
        page, grouped = group_customers(request, summary, mapping)
        if page is not None:
            return page, None
        groups, _ = grouped
        if groups.k is None:
            return problem(request, "There are no groups to put on the map: " + groups.caveats[0].detail, 422), None
        slipping = find_slipping(customer_days(summary.table, mapping))
        zips, changed = latest_by_customer(summary.table, mapping["customer"], mapping["zip"], mapping["date"])
        labels = latest_labels(summary.table, mapping)[0] if mapping.get("account_type") else None
        result = find_places(groups, slipping, zips, zip_centres, labels, changed)
        if result.placed.empty:
            return problem(
                request,
                "None of the zip codes in the chosen column is a US zip code area, so no customer could be placed. "
                "Check that the column holds 5-digit US zip codes.",
                422,
            ), None
        return None, (token, held, mapping, groups, result)

    def csv_download(content: bytes, name: str) -> Response:
        # Built in memory and sent once; the browser is told not to keep a copy.
        return Response(
            content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"},
        )

    @app.post("/slipping", response_class=HTMLResponse)
    async def slipping(request: Request):
        page, found = await slipping_result(request)
        if page is not None:
            return page
        token, held, mapping, result = found
        return render(
            request,
            "slipping.html",
            private=True,
            token=token,
            filename=held.filename,
            demo=held.demo,
            mapping=mapping,
            result=result,
            status_text=STATUS_TEXT,
            list_limit=LIST_LIMIT,
            lists=[(OVERDUE, "Overdue"), (BUYING_LESS, "Buying less"), (GONE_QUIET, "Gone quiet")],
        )

    @app.post("/slipping.csv")
    async def slipping_csv(request: Request):
        page, found = await slipping_result(request)
        if page is not None:
            return page
        _, held, _, result = found
        table = downloads.slipping_table(result)
        return csv_download(downloads.to_csv_bytes(table), downloads.filename("slipping-away", result.as_of, held.demo))

    @app.post("/alike", response_class=HTMLResponse)
    async def alike(request: Request):
        page, found = await alike_result(request)
        if page is not None:
            return page
        token, held, mapping, result, no_product = found
        return render(
            request,
            "alike.html",
            private=True,
            token=token,
            filename=held.filename,
            demo=held.demo,
            mapping=mapping,
            result=result,
            no_product=no_product,
            list_limit=LIST_LIMIT,
            border_at=BORDER_AT,
            lean_at=LEAN_AT,
            lean_points=LEAN_POINTS,
            resamples=RESAMPLES,
            firmness=firmness,
        )

    @app.post("/alike.csv")
    async def alike_csv(request: Request):
        page, found = await alike_result(request)
        if page is not None:
            return page
        _, held, _, result, _ = found
        if result.k is None:
            return problem(request, "There are no groups to download: " + result.caveats[0].detail, 422)
        table = downloads.alike_table(result)
        return csv_download(downloads.to_csv_bytes(table), downloads.filename("who-buys-alike", None, held.demo))

    @app.post("/labels", response_class=HTMLResponse)
    async def label_check(request: Request):
        page, found = await labels_result(request)
        if page is not None:
            return page
        token, held, mapping, groups, result = found
        return render(
            request,
            "labels.html",
            private=True,
            token=token,
            filename=held.filename,
            demo=held.demo,
            mapping=mapping,
            groups=groups,
            result=result,
            list_limit=LIST_LIMIT,
            verdicts=VERDICTS,
            misfit=MISFIT,
            misfit_border=MISFIT_BORDER,
            not_judged=NOT_JUDGED,
            too_few=TOO_FEW,
            spread=SPREAD,
            min_share=MIN_SHARE,
            min_label_customers=MIN_LABEL_CUSTOMERS,
            border_at=BORDER_AT,
            firmness=firmness,
        )

    @app.post("/labels.csv")
    async def labels_csv(request: Request):
        page, found = await labels_result(request)
        if page is not None:
            return page
        _, held, _, _, result = found
        table = downloads.labels_table(result)
        return csv_download(downloads.to_csv_bytes(table), downloads.filename("label-check", None, held.demo))

    @app.post("/places", response_class=HTMLResponse)
    async def places(request: Request):
        page, found = await places_result(request)
        if page is not None:
            return page
        token, held, mapping, groups, result = found
        return render(
            request,
            "places.html",
            private=True,
            token=token,
            filename=held.filename,
            demo=held.demo,
            mapping=mapping,
            groups=groups,
            result=result,
            maps={name: group_map_svg(result, name) for name in groups.groups.index},
            areas=result.areas.head(AREA_LIMIT),
            area_limit=AREA_LIMIT,
            gathered=GATHERED,
            no_neighbours=NO_NEIGHBOURS,
            miles=GATHER_MILES,
            gathered_p=GATHERED_P,
            shuffles=SHUFFLES,
            test_max=TEST_MAX_CUSTOMERS,
            at_risk=AT_RISK,
            zip_source=S.ZIP_CENTRES_SOURCE,
        )

    @app.post("/places.csv")
    async def places_csv(request: Request):
        page, found = await places_result(request)
        if page is not None:
            return page
        _, held, _, _, result = found
        table = downloads.places_table(result)
        return csv_download(downloads.to_csv_bytes(table), downloads.filename("where-each-group-is", None, held.demo))

    @app.post("/forget", response_class=HTMLResponse)
    async def forget(request: Request):
        try:
            form = await small_form(request)
        except UploadError as error:
            return problem(request, error.message, error.status)
        removed = store.forget(_form_value(form, "token"))
        return render(request, "deleted.html", removed=removed is not None, demo=bool(removed and removed.demo))

    @app.get("/robots.txt", response_class=PlainTextResponse)
    async def robots():
        # Crawling is allowed on purpose: a search engine has to fetch a page to read its noindex header.
        return "User-agent: *\nAllow: /\n"

    @app.get("/health", response_class=PlainTextResponse)
    async def health():
        return "ok"

    @app.exception_handler(Exception)
    async def crash(request: Request, exc: Exception):
        # A plain page: no stack trace, no file names, nothing from the visitor's file.
        return render(
            request,
            "problem.html",
            status=500,
            message="Something went wrong on our side. Nothing from your file was kept; please try again.",
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        message = "That page does not exist." if exc.status_code == 404 else "Something went wrong with that request."
        return render(request, "problem.html", status=exc.status_code, message=message)

    return app


app = create_app()
