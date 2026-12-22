"""The web tool's FastAPI app.

Run locally:  uvicorn app.main:app --reload   (then open http://127.0.0.1:8000)

The visitor's path through the tool:
  1. Start page: choose a file.          POST /upload  -> the file is held in memory, columns are guessed
  2. Match the columns: confirm them.    POST /check   -> the file is checked, the answers come next
  3. Delete my file now (any page).      POST /forget  -> the file is removed from memory at once

Privacy rules every response follows (see docs/Security.md):
- an X-Robots-Tag noindex header, set by middleware so errors and static files get it too;
- a strict Content-Security-Policy: no scripts, styles or fonts from other sites;
- uploaded files are held in memory only (app/uploads.py, app/store.py), never on disk or in logs.

Run it as ONE process: the held files live in this process's memory.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from segmentation.columns import HELP, LABELS, OPTIONAL, REQUIRED, ROLES, check_mapping, guess_roles
from segmentation.filecheck import check_file, month_bars_svg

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
    (b"content-security-policy",
     b"default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
     b"form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'"),
]


async def with_security_headers(app, scope, receive, send):
    """Run ``app`` and add the privacy and security headers to every response it sends."""
    if scope["type"] != "http":
        return await app(scope, receive, send)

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
    if store is None:                      # (not "store or ...": an empty store counts as false)
        store = MemoryStore(minutes=settings.hold_minutes, max_bytes=settings.max_held_bytes)
    app = ToolApp(title=S.TITLE, docs_url=None, redoc_url=None, openapi_url=None, debug=False)
    app.state.store = store
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    templates = Jinja2Templates(directory=HERE / "templates")
    common = {"title": S.TITLE, "footer": S.FOOTER, "project_page": S.PROJECT_PAGE, "code_url": S.CODE_URL,
              "max_mb": f"{settings.max_upload_mb:g}", "max_rows": f"{settings.max_rows:,}",
              "hold_minutes": f"{settings.hold_minutes:g}", "labels": LABELS, "help": HELP,
              "required": REQUIRED, "optional": OPTIONAL}

    def render(request, name, status=200, private=False, **values):
        response = templates.TemplateResponse(request, name, {**common, **values}, status_code=status)
        if private:
            response.headers["cache-control"] = "no-store"     # the page shows the visitor's own data
        return response

    def problem(request, message, status=400):
        return render(request, "problem.html", status=status, message=message)

    @app.get("/", response_class=HTMLResponse)
    async def start(request: Request):
        return render(request, "start.html")

    @app.post("/upload", response_class=HTMLResponse)
    async def upload(request: Request):
        try:
            filename, data = await read_file_field(request.headers.get("content-type", ""),
                                                   request.headers.get("content-length"),
                                                   request.stream(), settings.max_upload_bytes)
            summary = read_table(data, settings.max_rows)
            token = store.put(filename, data)
        except UploadError as error:
            return problem(request, error.message, error.status)
        except StoreFull:
            return problem(request, "The tool is busy holding other visitors' files right now. Please try again "
                                    "in a few minutes.", 503)
        guesses = guess_roles(summary.table)
        preview = summary.table.head(5)
        return render(request, "match.html", private=True, token=token, filename=filename,
                      size=f"{len(data) / (1024 * 1024):.1f}", summary=summary, guesses=guesses,
                      chosen={r: g.column for r, g in guesses.items()}, problems=[],
                      preview_columns=list(preview.columns), preview_rows=preview.values.tolist())

    @app.post("/check", response_class=HTMLResponse)
    async def check(request: Request):
        try:
            form = await small_form(request)
        except UploadError as error:
            return problem(request, error.message, error.status)
        token = _form_value(form, "token")
        held = store.get(token)
        if held is None:
            return problem(request, f"Your file is no longer held. Files are deleted {settings.hold_minutes:g} "
                                    "minutes after they were last used, or when you delete them. Please upload "
                                    "it again.", 410)
        try:
            summary = read_table(held.data, settings.max_rows)
        except UploadError as error:              # pragma: no cover - it was read once already
            return problem(request, error.message, error.status)
        mapping = {role: _form_value(form, role) for role in ROLES}
        problems = check_mapping(mapping, summary.columns)
        if problems:
            preview = summary.table.head(5)
            return render(request, "match.html", status=422, private=True, token=token, filename=held.filename,
                          size=f"{len(held.data) / (1024 * 1024):.1f}", summary=summary, guesses=guess_roles(summary.table),
                          chosen=mapping, problems=problems, preview_columns=list(preview.columns),
                          preview_rows=preview.values.tolist())
        result = check_file(summary.table, mapping)
        return render(request, "checked.html", private=True, token=token, filename=held.filename,
                      mapping=mapping, result=result, chart=month_bars_svg(result.monthly))

    @app.post("/forget", response_class=HTMLResponse)
    async def forget(request: Request):
        try:
            form = await small_form(request)
        except UploadError as error:
            return problem(request, error.message, error.status)
        removed = store.forget(_form_value(form, "token"))
        return render(request, "deleted.html", removed=removed)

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
        return render(request, "problem.html", status=500,
                      message="Something went wrong on our side. Nothing from your file was kept; please try again.")

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        message = "That page does not exist." if exc.status_code == 404 else "Something went wrong with that request."
        return render(request, "problem.html", status=exc.status_code, message=message)

    return app


app = create_app()
