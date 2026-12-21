"""The web tool's FastAPI app.

Run locally:  uvicorn app.main:app --reload   (then open http://127.0.0.1:8000)

Privacy rules every response follows (see docs/Security.md):
- an X-Robots-Tag noindex header, set by middleware so errors and static files get it too;
- a strict Content-Security-Policy: no scripts, styles or fonts from other sites;
- uploaded files are read into memory only (app/uploads.py) and never logged.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import settings as S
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


class SecurityHeaders:
    """Adds the privacy and security headers to every response, including errors and static files."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                names = {name for name, _ in SECURITY_HEADERS}
                headers = [(n, v) for n, v in message.get("headers", []) if n.lower() not in names]
                message["headers"] = headers + SECURITY_HEADERS
            await send(message)

        await self.app(scope, receive, send_with_headers)


def create_app(settings: S.Settings | None = None) -> FastAPI:
    settings = settings or S.Settings.from_env()
    app = FastAPI(title=S.TITLE, docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(SecurityHeaders)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    templates = Jinja2Templates(directory=HERE / "templates")
    common = {"title": S.TITLE, "footer": S.FOOTER, "project_page": S.PROJECT_PAGE, "code_url": S.CODE_URL,
              "max_mb": f"{settings.max_upload_mb:g}", "max_rows": f"{settings.max_rows:,}"}

    def render(request, name, status=200, **values):
        response = templates.TemplateResponse(request, name, {**common, **values}, status_code=status)
        return response

    @app.get("/", response_class=HTMLResponse)
    async def start(request: Request):
        return render(request, "start.html")

    @app.post("/check", response_class=HTMLResponse)
    async def check(request: Request):
        try:
            filename, data = await read_file_field(request.headers.get("content-type", ""),
                                                   request.headers.get("content-length"),
                                                   request.stream(), settings.max_upload_bytes)
            summary = read_table(data, settings.max_rows)
            size_mb = len(data) / (1024 * 1024)
            del data                                   # the bytes are dropped here; only the summary remains
        except UploadError as problem:
            return render(request, "problem.html", status=problem.status, message=problem.message)
        response = render(request, "checked.html", filename=filename, size=f"{size_mb:.1f}", summary=summary)
        response.headers["cache-control"] = "no-store"   # the page names the visitor's columns
        return response

    @app.get("/robots.txt", response_class=PlainTextResponse)
    async def robots():
        # Crawling is allowed on purpose: a search engine has to fetch a page to read its noindex header.
        return "User-agent: *\nAllow: /\n"

    @app.get("/health", response_class=PlainTextResponse)
    async def health():
        return "ok"

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        message = "That page does not exist." if exc.status_code == 404 else "Something went wrong with that request."
        return render(request, "problem.html", status=exc.status_code, message=message)

    return app


app = create_app()
