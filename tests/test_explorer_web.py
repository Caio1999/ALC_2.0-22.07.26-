from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from src.core.schema_models import Content, CoreRecord, Provenance
from src.explorer.app import app, get_explorer_service
from src.explorer.service import BrowseResponse, ExplorerOverview, SourceCount


class FakeService:
    def __init__(self, overview=None, response=None, error=None):
        self.overview = overview or ExplorerOverview(0, (), None, None)
        self.response = response or BrowseResponse([], None)
        self.error = error
        self.requests = []

    def get_overview(self):
        return self.overview

    def browse_records(self, request):
        self.requests.append(request)
        if self.error:
            raise self.error
        return self.response


def _client(service):
    app.dependency_overrides[get_explorer_service] = lambda: service
    return TestClient(app)


def _record(text="literal text"):
    return CoreRecord(
        id="record-1", type="observation", source="daylio",
        timestamp=datetime(2026, 8, 29, tzinfo=timezone.utc),
        content=Content(raw_text=text, normalized_text=text),
        provenance=Provenance(origin_system="daylio", ingestion_method="test", ingestion_timestamp=datetime(2026, 8, 29, tzinfo=timezone.utc), parser_version="test"),
        confidence=1.0,
    )


def test_overview_renders_factual_values_and_empty_core():
    service = FakeService(overview=ExplorerOverview(3, (SourceCount("daylio", 2), SourceCount("chatgpt", 1)), datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 2, 1, tzinfo=timezone.utc)))
    response = _client(service).get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "3" in response.text and "daylio" in response.text and "2026-01-01" in response.text
    empty = _client(FakeService()).get("/")
    assert empty.status_code == 200
    assert "Ausência de evidência no Core para esta consulta ou período." in empty.text


def test_browse_forwards_literal_filters_and_page_size():
    service = FakeService(response=BrowseResponse([_record()], None))
    response = _client(service).get("/records?source=daylio&start=2026-08-01T00%3A00%3A00%2B00%3A00&end=2026-09-01T00%3A00%3A00%2B00%3A00&text=literal&page_size=7")
    assert response.status_code == 200
    request = service.requests[-1]
    assert (request.source, request.text, request.page_size) == ("daylio", "literal", 7)
    assert request.start.tzinfo is not None and request.end.tzinfo is not None
    assert "Busca textual/literal" in response.text
    assert "confidence" not in response.text.lower()


def test_next_page_preserves_filters_and_empty_state_has_exact_message():
    service = FakeService(response=BrowseResponse([_record()], "opaque token"))
    response = _client(service).get("/records?source=daylio&start=2026-08-01T00%3A00%3A00%2B00%3A00&end=2026-09-01T00%3A00%3A00%2B00%3A00&text=a&page_size=7")
    assert "Próxima página" in response.text
    assert "source=daylio" in response.text and "page_size=7" in response.text and "cursor=opaque+token" in response.text
    no_next = _client(FakeService()).get("/records")
    assert "Próxima página" not in no_next.text
    assert "Ausência de evidência no Core para esta consulta ou período." in no_next.text


def test_invalid_transport_values_and_service_cursor_error_are_html_400():
    for url in ("/records?start=not-a-date", "/records?start=2026-08-01T00:00:00", "/records?page_size=101"):
        response = _client(FakeService()).get(url)
        assert response.status_code == 400 and "text/html" in response.headers["content-type"]
    assert _client(FakeService(error=ValueError("bad cursor"))).get("/records?cursor=nope").status_code == 400


def test_core_text_is_escaped_and_routes_are_get_only_without_api_or_external_assets():
    response = _client(FakeService(response=BrowseResponse([_record("<script>alert(1)</script>")], None))).get("/records")
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in response.text
    assert "<script>alert(1)</script>" not in response.text
    assert _client(FakeService()).post("/").status_code == 405
    assert _client(FakeService()).post("/records").status_code == 405
    assert _client(FakeService()).get("/api/records").status_code == 404
    assert _client(FakeService()).get("/openapi.json").status_code == 404
    template_and_asset_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (Path("src/explorer/templates/base.html"), Path("src/explorer/static/explorer.css"))
    )
    assert "http://" not in template_and_asset_text and "https://" not in template_and_asset_text
