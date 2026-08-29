from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from src.core.schema_models import Content, CoreRecord, Entity, Provenance, Relation
from src.explorer.app import app, get_explorer_service
from src.explorer.service import BrowseResponse, ExplorerOverview, RecordDetail, SourceCount


class FakeService:
    def __init__(self, overview=None, response=None, error=None, detail=None, source_detail=None):
        self.overview = overview or ExplorerOverview(0, (), None, None)
        self.response = response or BrowseResponse([], None)
        self.error = error
        self.detail = detail
        self.source_detail = source_detail
        self.requests = []

    def get_overview(self):
        return self.overview

    def browse_records(self, request):
        self.requests.append(request)
        if self.error:
            raise self.error
        return self.response

    def get_record_detail(self, record_id):
        return self.detail

    def get_record_detail_by_source_id(self, source_id):
        return self.source_detail


def _client(service):
    app.dependency_overrides[get_explorer_service] = lambda: service
    return TestClient(app)


def _record(text="literal text", record_id="record-1", source_id="source-1", **overrides):
    values = dict(
        id=record_id, type="observation", source="daylio", source_id=source_id,
        timestamp=datetime(2026, 8, 29, tzinfo=timezone.utc),
        content=Content(raw_text=text, normalized_text=text),
        provenance=Provenance(origin_system="daylio", ingestion_method="test", ingestion_timestamp=datetime(2026, 8, 29, tzinfo=timezone.utc), parser_version="test"),
        confidence=1.0,
    )
    values.update(overrides)
    return CoreRecord(**values)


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


def test_browse_links_only_ids_to_detail_and_detail_renders_factual_fields():
    record = _record("raw text")
    browse = _client(FakeService(response=BrowseResponse([record], None))).get("/records")
    assert 'href="http://testserver/records/record-1"' in browse.text

    response = _client(FakeService(detail=RecordDetail(record, ()))).get("/records/record-1")
    assert response.status_code == 200
    for expected in ("raw text", "daylio", "source-1", "test", "1.1.0", "Texto normalizado"):
        assert expected in response.text
    assert 'href="http://testserver/records/by-source-id/source-1"' in response.text
    assert "Histórico de versões" not in response.text
    assert "confidence" not in response.text.lower()


def test_detail_by_source_missing_and_lineage_are_factual_and_escaped():
    oldest = _record("<script>alert(1)</script>", "oldest", "source-oldest")
    current = _record(
        "<script>raw</script>", "current", f"alc:v1:{'a' * 64}",
        source_item_id="item-current", source_state_sha256="b" * 64,
        record_state_sha256="c" * 64, previous_version_id="oldest",
        version_reason="SOURCE_CHANGE", version=2,
    )
    current.provenance.origin_file = "<script>origin</script>"
    current.relations = [Relation(relation_id="relation-1", from_id="oldest", to_id="current", relation_type="supports", weight=0.2, confidence=0.9, evidence_context="<script>evidence</script>")]
    current.entities = [Entity(entity_id="entity-1", type="person", name="Alice", confidence=0.8)]
    detail = RecordDetail(current, (oldest, current))
    response = _client(FakeService(detail=detail, source_detail=detail)).get("/records/by-source-id/source-current")
    assert response.status_code == 200
    assert "Histórico de versões" in response.text
    lineage_html = response.text.split("Histórico de versões", 1)[1]
    assert lineage_html.index("oldest") < lineage_html.index("current")
    assert "&lt;script&gt;origin&lt;/script&gt;" in response.text
    assert "&lt;script&gt;evidence&lt;/script&gt;" in response.text
    assert "&lt;script&gt;raw&lt;/script&gt;" in response.text
    assert "<script>" not in response.text
    for expected in ("item-current", "oldest", "SOURCE_CHANGE", "b" * 64, "c" * 64):
        assert expected in response.text

    missing_id = _client(FakeService()).get("/records/missing")
    missing_source = _client(FakeService()).get("/records/by-source-id/missing")
    expected = "Ausência de evidência no Core para esta consulta ou período."
    assert missing_id.status_code == missing_source.status_code == 200
    assert expected in missing_id.text and expected in missing_source.text
    assert _client(FakeService()).post("/records/record-1").status_code == 405
    assert _client(FakeService()).post("/records/by-source-id/source-1").status_code == 405
