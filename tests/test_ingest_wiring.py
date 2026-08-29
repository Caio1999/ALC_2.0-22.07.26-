from datetime import datetime, timezone

import pytest

from src.core.db_persister import V4PersistRequest
from src.core.versioning import IdentityMode, IdentityPolicy, SourceCandidate
from src.parser.source_adapters import SourceAdapterRecord


def _adapter_record() -> SourceAdapterRecord:
    candidate = SourceCandidate(
        source="synthetic",
        parser_version="test",
        source_state={"state": "A"},
        record_state={
            "type": "observation",
            "timestamp": "2026-01-01T12:00:00+00:00",
            "content": {"raw_text": "synthetic", "normalized_text": "synthetic"},
            "provenance": {
                "origin_system": "synthetic",
                "ingestion_method": "unit_test",
            },
            "confidence": 1,
        },
        identity=IdentityPolicy(mode=IdentityMode.MULTISET),
    )
    return SourceAdapterRecord(
        candidate=candidate,
        record_data={
            "type": "observation",
            "timestamp": "2026-01-01T12:00:00+00:00",
            "content": {"raw_text": "synthetic", "normalized_text": "synthetic"},
            "provenance": {
                "origin_system": "synthetic",
                "ingestion_method": "unit_test",
                "ingestion_timestamp": "2026-01-01T12:00:00+00:00",
                "parser_version": "test",
            },
            "confidence": 1,
        },
        legacy_source_id=None,
    )


class _DBContext:
    def __enter__(self):
        return object()

    def __exit__(self, *_):
        return False


class _Persister:
    calls: list[list[V4PersistRequest]] = []

    def __init__(self, _db):
        pass

    def persist(self, _records):
        raise AssertionError("legacy persist() must not be used by a V4 ingester")

    def persist_v4(self, requests):
        self.calls.append(requests)
        return True


@pytest.mark.parametrize(
    ("module_name", "function_name", "argument"),
    [
        ("src.ingest_daylio", "ingest_daylio", "synthetic.csv"),
        ("src.ingest_chatgpt", "ingest_chatgpt", "synthetic.zip"),
    ],
)
def test_command_ingesters_wire_adapter_records_to_persist_v4(
    monkeypatch, module_name, function_name, argument
):
    module = __import__(module_name, fromlist=["unused"])
    adapter = _adapter_record()

    class Parser:
        def build_v4_records(self, path, *, ingestion_timestamp):
            assert path == argument
            assert isinstance(ingestion_timestamp, datetime)
            assert ingestion_timestamp.tzinfo is timezone.utc
            return [adapter]

        def parse(self, _path):
            raise AssertionError("legacy parser path must not be used")

    _Persister.calls = []
    monkeypatch.setattr(module, "DBConnection", _DBContext)
    monkeypatch.setattr(module, "DBPersister", _Persister)
    monkeypatch.setattr(
        module,
        "DaylioParser" if module_name.endswith("daylio") else "ChatGPTParser",
        Parser,
    )

    assert getattr(module, function_name)(argument) is True
    assert len(_Persister.calls) == 1
    assert isinstance(_Persister.calls[0][0], V4PersistRequest)
    assert _Persister.calls[0][0].candidate is adapter.candidate


def test_keep_ingester_wires_adapter_records_to_persist_v4(monkeypatch):
    import src.ingest_google_keep as module

    adapter = _adapter_record()

    class Parser:
        def build_v4_records(self, path, *, ingestion_timestamp):
            assert path == "synthetic-keep"
            assert isinstance(ingestion_timestamp, datetime)
            return [adapter]

        def parse(self, _path):
            raise AssertionError("legacy parser path must not be used")

    _Persister.calls = []
    monkeypatch.setattr(module, "DBConnection", _DBContext)
    monkeypatch.setattr(module, "DBPersister", _Persister)
    monkeypatch.setattr(module, "GoogleKeepParser", Parser)

    assert module.main("synthetic-keep") is None
    assert len(_Persister.calls) == 1
    assert isinstance(_Persister.calls[0][0], V4PersistRequest)
