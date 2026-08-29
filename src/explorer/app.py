"""Local, factual, server-rendered web shell for ALC Explorer V0."""

from collections.abc import Generator
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.explorer.dependencies import open_explorer_service
from src.explorer.service import BrowseRequest, ExplorerReadService


_EXPLORER_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=str(_EXPLORER_DIR / "templates"))

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=str(_EXPLORER_DIR / "static")), name="static")


def get_explorer_service() -> Generator[ExplorerReadService, None, None]:
    """Provide one PostgreSQL read-only service for each web request."""
    with open_explorer_service() as service:
        yield service


def _parse_timestamp(value: str | None, name: str) -> datetime | None:
    if value is None:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"{name} deve ser ISO8601 com offset explícito.") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{name} deve incluir offset de timezone explícito.")
    return parsed


def _parse_page_size(value: str | None) -> int:
    if value is None:
        return 50
    try:
        page_size = int(value)
    except ValueError as error:
        raise ValueError("page_size deve ser um inteiro entre 1 e 100.") from error
    if not 1 <= page_size <= 100:
        raise ValueError("page_size deve ser um inteiro entre 1 e 100.")
    return page_size


def _records_context(request: Request, **extra: object) -> dict[str, object]:
    return {
        "request": request,
        "source": request.query_params.get("source", ""),
        "start": request.query_params.get("start", ""),
        "end": request.query_params.get("end", ""),
        "text": request.query_params.get("text", ""),
        "page_size": request.query_params.get("page_size", "50"),
        "records": (),
        "next_page_url": None,
        **extra,
    }


def _bad_records_request(request: Request, message: str) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="records.html",
        context=_records_context(request, error=message),
        status_code=400,
    )


def _detail_response(request: Request, detail: object) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="record_detail.html",
        context={"detail": detail},
    )


@app.get("/", response_class=HTMLResponse)
def overview(
    request: Request,
    service: ExplorerReadService = Depends(get_explorer_service),
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="overview.html",
        context={"overview": service.get_overview()},
    )


@app.get("/records", response_class=HTMLResponse)
def records(
    request: Request,
    service: ExplorerReadService = Depends(get_explorer_service),
) -> HTMLResponse:
    try:
        browse_request = BrowseRequest(
            source=request.query_params.get("source") or None,
            start=_parse_timestamp(request.query_params.get("start"), "start"),
            end=_parse_timestamp(request.query_params.get("end"), "end"),
            text=request.query_params.get("text") or None,
            page_size=_parse_page_size(request.query_params.get("page_size")),
            cursor=request.query_params.get("cursor") or None,
        )
        response = service.browse_records(browse_request)
    except (TypeError, ValueError) as error:
        return _bad_records_request(request, f"Parâmetro inválido: {error}")

    next_page_url = None
    if response.next_cursor is not None:
        next_parameters = {
            key: value
            for key, value in {
                "source": browse_request.source,
                "start": request.query_params.get("start"),
                "end": request.query_params.get("end"),
                "text": browse_request.text,
                "page_size": browse_request.page_size,
                "cursor": response.next_cursor,
            }.items()
            if value is not None
        }
        next_page_url = "/records?" + urlencode(next_parameters)

    return templates.TemplateResponse(
        request=request,
        name="records.html",
        context=_records_context(
            request,
            records=response.records,
            next_page_url=next_page_url,
        ),
    )


@app.get("/records/by-source-id/{source_id}", response_class=HTMLResponse)
def record_detail_by_source_id(
    request: Request,
    source_id: str,
    service: ExplorerReadService = Depends(get_explorer_service),
) -> HTMLResponse:
    return _detail_response(request, service.get_record_detail_by_source_id(source_id))


@app.get("/records/{record_id}", response_class=HTMLResponse)
def record_detail(
    request: Request,
    record_id: str,
    service: ExplorerReadService = Depends(get_explorer_service),
) -> HTMLResponse:
    return _detail_response(request, service.get_record_detail(record_id))
