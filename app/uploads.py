"""Reading an uploaded file into memory, and only into memory.

Why this file exists: the usual way to receive an upload in FastAPI (Starlette's
form parser and UploadFile) keeps small files in memory but writes any file
over 1 MB to a temporary file on disk. The tool promises that a sales file is
never written to disk, so it reads the upload itself: the request is streamed
straight into a multipart parser, the file's bytes go into a BytesIO in memory,
and reading stops as soon as the size limit is passed.

Nothing here logs the file's name or contents.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field

import pandas as pd
from python_multipart.multipart import MultipartParser, parse_options_header

FORM_OVERHEAD = 64 * 1024  # room for multipart headers and boundaries around the file


class UploadError(Exception):
    """A problem with the upload that the visitor can fix. ``status`` is the HTTP status to send."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.message = message
        self.status = status


@dataclass
class _Part:
    headers: dict = field(default_factory=dict)
    data: io.BytesIO = field(default_factory=io.BytesIO)
    size: int = 0


def _content_disposition(part: _Part) -> tuple[str | None, str | None]:
    raw = part.headers.get(b"content-disposition", b"")
    _, params = parse_options_header(raw)
    name = params.get(b"name")
    filename = params.get(b"filename")
    return (
        name.decode("utf-8", "replace") if name is not None else None,
        filename.decode("utf-8", "replace") if filename is not None else None,
    )


async def read_file_field(
    content_type: str, content_length: str | None, stream, limit: int, field_name: str = "file"
) -> tuple[str, bytes]:
    """Read one file field from a multipart request into memory.

    Returns the file's name and bytes. Raises UploadError (413) as soon as the
    file passes ``limit`` bytes, without reading the rest of the request.
    """
    ctype, params = parse_options_header(content_type or "")
    if ctype != b"multipart/form-data" or b"boundary" not in params:
        raise UploadError("The upload did not arrive as a file. Please use the upload form.")
    if content_length and content_length.isdigit() and int(content_length) > limit + FORM_OVERHEAD:
        raise UploadError(_too_big(limit), status=413)

    parts: list[_Part] = []
    current: dict = {"part": None, "field": b"", "value": b""}

    def on_part_begin():
        current["part"] = _Part()
        parts.append(current["part"])

    def on_header_field(data, start, end):
        current["field"] += data[start:end]

    def on_header_value(data, start, end):
        current["value"] += data[start:end]

    def on_header_end():
        current["part"].headers[current["field"].lower()] = current["value"]
        current["field"], current["value"] = b"", b""

    def on_part_data(data, start, end):
        part = current["part"]
        part.size += end - start
        if part.size > limit:
            raise UploadError(_too_big(limit), status=413)
        part.data.write(data[start:end])

    parser = MultipartParser(
        params[b"boundary"],
        {
            "on_part_begin": on_part_begin,
            "on_header_field": on_header_field,
            "on_header_value": on_header_value,
            "on_header_end": on_header_end,
            "on_part_data": on_part_data,
        },
    )
    received = 0
    try:
        async for chunk in stream:
            received += len(chunk)
            if received > limit + FORM_OVERHEAD:
                raise UploadError(_too_big(limit), status=413)
            parser.write(chunk)
        parser.finalize()
    except UploadError:
        raise
    except Exception:  # noqa: BLE001 - any failure reading a visitor's upload becomes one plain message
        raise UploadError("The upload could not be read. Please try again with the upload form.") from None

    for part in parts:
        name, filename = _content_disposition(part)
        if name == field_name and filename is not None:
            if part.size == 0:
                raise UploadError("The file is empty. Please choose a sales file with some rows in it.")
            return filename, part.data.getvalue()
    raise UploadError("No file was chosen. Please choose a sales file and try again.")


def _too_big(limit: int) -> str:
    return (
        f"The file is larger than {limit / (1024 * 1024):.0f} MB, the most this tool accepts. "
        f"Try exporting a shorter date range."
    )


@dataclass
class TableSummary:
    rows: int
    columns: list[str]
    delimiter: str
    encoding: str
    table: pd.DataFrame | None = None  # every cell as text; held only while a page is being made


_DELIMITERS = {",": "comma", ";": "semicolon", "\t": "tab", "|": "vertical bar"}


def read_table(data: bytes, max_rows: int) -> TableSummary:
    """Read an uploaded CSV in memory and describe it. Never echoes cell values in an error."""
    if data[:4] == b"PK\x03\x04" or data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise UploadError(
            "This looks like an Excel file. For now the tool reads CSV files: in Excel, "
            "choose File, Save As, and pick CSV."
        )
    if b"\x00" in data[:65536]:
        raise UploadError("This does not look like a text (CSV) file.")

    for encoding in ("utf-8-sig", "cp1252"):
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:  # pragma: no cover - cp1252 decodes almost anything
        raise UploadError("The file's text could not be read.")

    sample = text[:65536]
    try:
        delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","
    try:
        table = pd.read_csv(
            io.StringIO(text), sep=delimiter, dtype=str, keep_default_na=False, nrows=max_rows + 1, on_bad_lines="error"
        )
    except Exception:  # noqa: BLE001 - pandas raises many kinds of error for a malformed file; each becomes one message
        raise UploadError(
            "The file could not be read as a table. Check that it is a CSV file with one header row."
        ) from None
    if len(table) > max_rows:
        raise UploadError(
            f"The file has more than {max_rows:,} rows, the most this tool accepts. "
            f"Try exporting a shorter date range.",
            status=413,
        )
    if len(table.columns) < 2 or len(table) == 0:
        raise UploadError("The file needs a header row and at least one row of data in two or more columns.")
    header = next(csv.reader(io.StringIO(sample), delimiter=delimiter), [])
    names = [h.strip() for h in header]
    if len(set(names)) < len(names):  # pandas would quietly rename the second one "name.1"
        raise UploadError("Two or more columns have the same name. Give each column its own name and upload again.")
    table.columns = [str(c).strip() for c in table.columns]
    return TableSummary(
        rows=len(table),
        columns=list(table.columns),
        delimiter=_DELIMITERS.get(delimiter, delimiter),
        encoding="UTF-8" if encoding == "utf-8-sig" else "Windows (cp1252)",
        table=table,
    )
