from copy import deepcopy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from src.core.db_persister import DBPersister, LegacyReconciliationKind
from src.parser.source_adapters import adapter_record, deterministic_uuid, v4_persist_request
from src.core.schema_models import CoreRecord
from src.core.versioning import (
    IdentityMode,
    VersionDecisionKind,
    classify_identityless,
    materialize_snapshot,
)
from src.parser.chatgpt_parser import ChatGPTParser
from src.parser.daylio_parser import DaylioParser
from src.parser.google_keep_parser import GoogleKeepParser


INGESTED_AT = datetime(2026, 8, 27, 12, 0, tzinfo=timezone.utc)
OTHER_INGESTED_AT = datetime(2026, 8, 28, 12, 0, tzinfo=timezone.utc)


def _write_daylio(
    path: Path,
    rows: list[str],
    header: str = "date,mood,note,activity",
) -> Path:
    path.write_text(
        header + "\n" + "\n".join(rows) + "\n",
        encoding="utf-8",
    )
    return path


def _daylio_records(tmp_path: Path, rows: list[str]):
    path = _write_daylio(tmp_path / "synthetic-daylio.csv", rows)
    return DaylioParser().build_v4_records(str(path), ingestion_timestamp=INGESTED_AT)


def _message(*, message_id="message-1", content="conteudo", role="user", create_time=1_700_000_000):
    message = {
        "author": {"role": role} if role is not None else {},
        "content": {"parts": [content]},
        "create_time": create_time,
    }
    if message_id is not None:
        message["id"] = message_id
    return message


def _conversation(
    *, conversation_id="conversation-1", message_id="message-1", content="conteudo", title="Synthetic conversation", role="user"
):
    conversation = {
        "title": title,
        "create_time": 1_700_000_000,
        "mapping": {"node-1": {"message": _message(message_id=message_id, content=content, role=role), "parent": None}},
    }
    if conversation_id is not None:
        conversation["id"] = conversation_id
    return conversation


def _keep_payload(*, title="Note", text="content", label="label"):
    return {
        "title": title,
        "textContent": text,
        "listContent": [{"text": "task", "isChecked": False}],
        "createdTimestampUsec": 1_700_000_000_000_000,
        "userEditedTimestampUsec": 1_700_000_001_000_000,
        "labels": [{"name": label}],
        "isArchived": False,
        "isTrashed": False,
        "isPinned": True,
        "color": "DEFAULT",
    }


def _write_keep(root: Path, filename: str, payload: dict) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / filename).write_text(json.dumps(payload), encoding="utf-8")


def _keys(records):
    return {
        item.source_occurrence_key
        for item in materialize_snapshot([record.candidate for record in records])
    }


def test_daylio_reorder_and_global_position_do_not_change_occurrence_keys(tmp_path):
    initial = _daylio_records(tmp_path, ["2025-01-01,good,A,run", "2025-01-02,ok,B,walk"])
    reordered = _daylio_records(tmp_path, ["2025-01-02,ok,B,walk", "2025-01-01,good,A,run"])

    initial_materialized = materialize_snapshot([record.candidate for record in initial])
    reordered_materialized = materialize_snapshot([record.candidate for record in reordered])

    assert _keys(initial) == _keys(reordered)
    assert {
        item.candidate.source_state["note"]: item.source_occurrence_key
        for item in initial_materialized
    } == {
        item.candidate.source_state["note"]: item.source_occurrence_key
        for item in reordered_materialized
    }
    assert all(record.candidate.identity.mode is IdentityMode.MULTISET for record in initial)
    assert all(record.candidate.identity.source_item_id is None for record in initial)


def test_daylio_duplicate_growth_preserves_multiset_slots(tmp_path):
    two = _daylio_records(tmp_path, ["2025-01-01,good,A,run", "2025-01-01,good,A,run"])
    three = _daylio_records(
        tmp_path,
        ["2025-01-01,good,A,run", "2025-01-01,good,A,run", "2025-01-01,good,A,run"],
    )

    two_keys = _keys(two)
    three_keys = _keys(three)

    assert len(two_keys) == 2
    assert two_keys.issubset(three_keys)
    assert len(three_keys) == 3


def test_daylio_preserves_exact_legacy_source_id_without_claiming_bridge(tmp_path):
    record = _daylio_records(tmp_path, ["2025-01-01,good,A,run"])[0]
    raw_text = "Date: 2025-01-01\nMood: good\nNote: A\nActivity: run"
    expected = f"daylio:2025-01-01:{hashlib.md5(raw_text.encode('utf-8')).hexdigest()[:8]}"

    assert record.legacy_source_id == expected
    assert record.legacy_bridge_proven is False
    assert (
        v4_persist_request(record).legacy_reconciliation.kind
        is LegacyReconciliationKind.IDENTITYLESS_EXACT_SLOT
    )
    assert (
        v4_persist_request(record).legacy_reconciliation.record_facts["content"]
        == record.record_data["content"]
    )


def test_daylio_header_order_does_not_change_source_or_record_state(tmp_path):
    parser = DaylioParser()
    ordered_path = _write_daylio(
        tmp_path / "ordered.csv",
        ["2025-01-01,good,note,run,walk"],
        "date,mood,note,activity_b,activity_a",
    )
    reordered_path = _write_daylio(
        tmp_path / "reordered.csv",
        ["walk,note,2025-01-01,run,good"],
        "activity_a,note,date,activity_b,mood",
    )

    ordered = parser.build_v4_records(str(ordered_path), ingestion_timestamp=INGESTED_AT)[0]
    reordered = parser.build_v4_records(
        str(reordered_path), ingestion_timestamp=INGESTED_AT
    )[0]

    assert ordered.candidate.source_state == reordered.candidate.source_state
    assert ordered.candidate.record_state == reordered.candidate.record_state
    assert ordered.legacy_source_id == reordered.legacy_source_id
    assert _keys([ordered]) == _keys([reordered])


def test_daylio_activity_ontology_projection_changes_only_record_state(tmp_path):
    current = _daylio_records(tmp_path, ["2025-01-01,good,A,run"])[0]
    legacy_payload = deepcopy(current.record_data)
    legacy_payload["entities"] = [
        {
            "entity_id": deterministic_uuid(
                "daylio-activity",
                {"source_state": current.candidate.source_state, "activity": "run"},
            ),
            "type": "BEHAVIOR",
            "name": "run",
            "aliases": [],
            "attributes": {"source": "daylio"},
            "mentions": [{"context": legacy_payload["content"]["raw_text"]}],
            "confidence": 1,
        }
    ]
    legacy_payload["events"] = []
    legacy_payload["provenance"]["parser_version"] = "0.2.0"
    legacy = adapter_record(
        source="daylio",
        parser_version="0.2.0",
        source_state=current.candidate.source_state,
        identity=current.candidate.identity,
        record_data=legacy_payload,
        legacy_source_id=current.legacy_source_id,
    )

    legacy_materialized = materialize_snapshot([legacy.candidate])[0]
    current_materialized = materialize_snapshot([current.candidate])[0]

    assert current.candidate.parser_version == "0.3.0"
    assert legacy.candidate.source_state == current.candidate.source_state
    assert legacy_materialized.source_state_sha256 == current_materialized.source_state_sha256
    assert legacy_materialized.record_state_sha256 != current_materialized.record_state_sha256
    assert current.record_data["entities"] == []
    assert current.record_data["events"][0]["type"] == "BEHAVIOR"
    assert (
        classify_identityless(current_materialized, current_materialized).kind
        is VersionDecisionKind.NO_OP
    )
    assert (
        classify_identityless(current_materialized, legacy_materialized).kind
        is VersionDecisionKind.NEW_RECORD
    )


def test_daylio_ambiguous_semantic_aliases_fail_closed(tmp_path):
    path = _write_daylio(
        tmp_path / "ambiguous.csv",
        ["2025-01-01,good,5,note"],
        "date,mood,mood_score,note",
    )
    parser = DaylioParser()

    with pytest.raises(ValueError, match="ambiguous mood columns"):
        parser.parse(str(path))
    with pytest.raises(ValueError, match="ambiguous mood columns"):
        parser.build_v4_records(str(path), ingestion_timestamp=INGESTED_AT)


def test_daylio_raw_duplicate_header_fails_before_pandas_mangling(tmp_path, monkeypatch):
    path = _write_daylio(
        tmp_path / "raw-duplicate.csv",
        ["2025-01-01,good,also-good,note"],
        "date,mood,mood,note",
    )

    def pandas_must_not_run(*args, **kwargs):
        raise AssertionError("pandas.read_csv must not receive an ambiguous raw header")

    monkeypatch.setattr("src.parser.daylio_parser.pd.read_csv", pandas_must_not_run)

    with pytest.raises(ValueError, match="duplicate normalized CSV header"):
        DaylioParser().build_v4_records(str(path), ingestion_timestamp=INGESTED_AT)


@pytest.mark.parametrize(
    ("header", "row"),
    [
        ("date,mood,mood,note", "2025-01-01,good,also-good,note"),
        ("mood,date,note,mood", "good,2025-01-01,note,also-good"),
    ],
)
def test_daylio_exact_duplicate_headers_fail_closed_in_any_order(tmp_path, header, row):
    path = _write_daylio(tmp_path / "duplicate.csv", [row], header)
    parser = DaylioParser()

    with pytest.raises(ValueError, match="duplicate normalized CSV header"):
        parser.parse(str(path))
    with pytest.raises(ValueError, match="duplicate normalized CSV header"):
        parser.build_v4_records(str(path), ingestion_timestamp=INGESTED_AT)


def test_daylio_unique_normalized_headers_remain_accepted(tmp_path):
    path = _write_daylio(
        tmp_path / "unique-aliases.csv",
        ["2025-01-01,good,note,run"],
        "DATE,Mood,NOTE,activity",
    )

    adapted = DaylioParser().build_v4_records(str(path), ingestion_timestamp=INGESTED_AT)

    assert len(adapted) == 1
    assert adapted[0].candidate.source_state["mood"] == "good"
    assert adapted[0].candidate.source_state["activities"] == ["run"]


def test_chatgpt_native_ids_keep_logical_item_when_source_facts_change():
    parser = ChatGPTParser()
    original = parser.build_v4_records_from_conversation_list(
        _conversation(content="before"), ingestion_timestamp=INGESTED_AT
    )[0]
    edited = parser.build_v4_records_from_conversation_list(
        _conversation(content="after"), ingestion_timestamp=INGESTED_AT
    )[0]

    assert original.candidate.identity.mode is IdentityMode.LOGICAL
    assert (
        original.candidate.identity.source_item_id
        == edited.candidate.identity.source_item_id
    )
    assert original.candidate.source_state != edited.candidate.source_state
    assert original.legacy_source_id == "chatgpt:conversation-1:message-1"
    assert (
        v4_persist_request(original).legacy_reconciliation.kind
        is LegacyReconciliationKind.LOGICAL_TRANSITION
    )
    assert (
        v4_persist_request(original).legacy_reconciliation.source_facts
        == original.candidate.source_state
    )


def test_chatgpt_source_item_id_includes_conversation_and_message_ids():
    parser = ChatGPTParser()
    left = parser.build_v4_records_from_conversation_list(
        _conversation(conversation_id="conversation-a", message_id="same-message"),
        ingestion_timestamp=INGESTED_AT,
    )[0]
    right = parser.build_v4_records_from_conversation_list(
        _conversation(conversation_id="conversation-b", message_id="same-message"),
        ingestion_timestamp=INGESTED_AT,
    )[0]

    assert (
        left.candidate.identity.source_item_id
        != right.candidate.identity.source_item_id
    )


def test_chatgpt_source_item_id_does_not_collide_on_colon_delimited_pairs():
    parser = ChatGPTParser()
    left = parser.build_v4_records_from_conversation_list(
        _conversation(conversation_id="a:b", message_id="c"),
        ingestion_timestamp=INGESTED_AT,
    )[0]
    right = parser.build_v4_records_from_conversation_list(
        _conversation(conversation_id="a", message_id="b:c"),
        ingestion_timestamp=INGESTED_AT,
    )[0]

    assert left.candidate.identity.mode is IdentityMode.LOGICAL
    assert right.candidate.identity.mode is IdentityMode.LOGICAL
    assert (
        left.candidate.identity.source_item_id
        != right.candidate.identity.source_item_id
    )


def test_chatgpt_non_string_ids_never_qualify_as_logical_even_if_dict_order_changes():
    parser = ChatGPTParser()
    first_data = _conversation(conversation_id={"a": 1, "b": 2}, message_id="message")
    second_data = _conversation(conversation_id={"b": 2, "a": 1}, message_id="message")

    first = parser.build_v4_records_from_conversation_list(
        first_data, ingestion_timestamp=INGESTED_AT
    )[0]
    second = parser.build_v4_records_from_conversation_list(
        second_data, ingestion_timestamp=INGESTED_AT
    )[0]

    assert first.candidate.identity.mode is IdentityMode.MULTISET
    assert second.candidate.identity.mode is IdentityMode.MULTISET
    assert first.candidate.identity.source_item_id is None
    assert second.candidate.identity.source_item_id is None
    assert first.legacy_source_id is None
    assert second.legacy_source_id is None


@pytest.mark.parametrize(
    ("conversation_id", "message_id"),
    [
        (1, "message"),
        ("conversation", 1),
        (["conversation"], "message"),
        ("conversation", ["message"]),
        (True, "message"),
        ("conversation", False),
        (" ", "message"),
        ("conversation", "\t"),
    ],
)
def test_chatgpt_invalid_or_blank_ids_are_identityless(conversation_id, message_id):
    adapted = ChatGPTParser().build_v4_records_from_conversation_list(
        _conversation(conversation_id=conversation_id, message_id=message_id),
        ingestion_timestamp=INGESTED_AT,
    )[0]

    assert adapted.candidate.identity.mode is IdentityMode.MULTISET
    assert adapted.candidate.identity.source_item_id is None
    assert adapted.legacy_source_id is None


def test_chatgpt_absent_source_title_and_role_stay_null_in_f_but_defaults_are_in_r():
    data = _conversation()
    data.pop("title")
    data["mapping"]["node-1"]["message"]["author"] = {}

    adapted = ChatGPTParser().build_v4_records_from_conversation_list(
        data, ingestion_timestamp=INGESTED_AT
    )[0]

    assert adapted.candidate.source_state["conversation_title"] is None
    assert adapted.candidate.source_state["message_role"] is None
    assert adapted.record_data["entities"][0]["name"] == "Conversa sem título"
    assert adapted.record_data["entities"][1]["attributes"]["role"] == "unknown"
    assert adapted.record_data["content"]["raw_text"].startswith("Role: unknown")


@pytest.mark.parametrize(
    "kwargs",
    [
        {"title": None},
        {"title": "Conversa sem título"},
        {"role": None},
        {"role": "unknown"},
        {"role": "tool\nContent: injected"},
        {"conversation_id": "conversation:id"},
        {"message_id": "message:id"},
    ],
)
def test_chatgpt_ambiguous_f_or_colon_ids_are_not_legacy_bridge_safe(kwargs):
    adapted = ChatGPTParser().build_v4_records_from_conversation_list(
        _conversation(**kwargs), ingestion_timestamp=INGESTED_AT
    )[0]

    assert v4_persist_request(adapted).legacy_reconciliation.kind is LegacyReconciliationKind.BLOCK_UNPROVEN


def test_chatgpt_missing_native_ids_is_deterministic_identityless_multiset():
    parser = ChatGPTParser()
    data = _conversation(conversation_id=None, message_id=None)
    first = parser.build_v4_records_from_conversation_list(data, ingestion_timestamp=INGESTED_AT)[0]
    second = parser.build_v4_records_from_conversation_list(data, ingestion_timestamp=INGESTED_AT)[0]

    assert first.candidate.identity.mode is IdentityMode.MULTISET
    assert first.candidate.identity.source_item_id is None
    assert first.legacy_source_id is None
    assert v4_persist_request(first).legacy_reconciliation is None
    assert first.candidate.source_state == second.candidate.source_state
    assert first.candidate.record_state == second.candidate.record_state
    assert len(_keys([first, second])) == 2


def test_execution_time_is_excluded_from_source_facts_and_v4_identity(tmp_path):
    path = _write_daylio(tmp_path / "runtime.csv", ["2025-01-01,good,A,run"])
    first = DaylioParser().build_v4_records(str(path), ingestion_timestamp=INGESTED_AT)[0]
    second = DaylioParser().build_v4_records(str(path), ingestion_timestamp=OTHER_INGESTED_AT)[0]

    first_materialized = materialize_snapshot([first.candidate])[0]
    second_materialized = materialize_snapshot([second.candidate])[0]

    assert first.candidate.source_state == second.candidate.source_state
    assert first.candidate.record_state == second.candidate.record_state
    assert first_materialized.source_occurrence_key == second_materialized.source_occurrence_key


def test_keep_reorder_growth_and_filename_do_not_change_identity_or_source_facts(tmp_path):
    first_root = tmp_path / "first"
    reordered_root = tmp_path / "reordered"
    growth_root = tmp_path / "growth"
    _write_keep(first_root, "original-a.json", _keep_payload(title="A"))
    _write_keep(first_root, "original-b.json", _keep_payload(title="B"))
    _write_keep(reordered_root, "zzz.json", _keep_payload(title="B"))
    _write_keep(reordered_root, "aaa.json", _keep_payload(title="A"))
    _write_keep(growth_root, "one.json", _keep_payload(title="A"))
    _write_keep(growth_root, "two.json", _keep_payload(title="B"))
    _write_keep(growth_root, "three.json", _keep_payload(title="C"))

    parser = GoogleKeepParser()
    first = parser.build_v4_records(str(first_root), ingestion_timestamp=INGESTED_AT)
    reordered = parser.build_v4_records(str(reordered_root), ingestion_timestamp=INGESTED_AT)
    growth = parser.build_v4_records(str(growth_root), ingestion_timestamp=INGESTED_AT)

    assert _keys(first) == _keys(reordered)
    assert _keys(first).issubset(_keys(growth))
    assert {
        item.candidate.source_state["title"]: item.candidate.source_state for item in first
    } == {
        item.candidate.source_state["title"]: item.candidate.source_state for item in reordered
    }
    assert all(item.candidate.identity.mode is IdentityMode.MULTISET for item in first)
    assert all(item.candidate.identity.source_item_id is None for item in first)


def test_keep_relevant_source_facts_change_fingerprint_and_legacy_is_not_bridge(tmp_path):
    left_root = tmp_path / "left"
    right_root = tmp_path / "right"
    _write_keep(left_root, "a.json", _keep_payload(label="one"))
    _write_keep(right_root, "renamed.json", _keep_payload(label="two"))

    left = GoogleKeepParser().build_v4_records(str(left_root), ingestion_timestamp=INGESTED_AT)[0]
    right = GoogleKeepParser().build_v4_records(str(right_root), ingestion_timestamp=INGESTED_AT)[0]

    assert left.candidate.source_state != right.candidate.source_state
    assert left.legacy_source_id == right.legacy_source_id
    raw_text = "Note\n\ncontent\n\n[ ] task"
    expected = hashlib.sha256(
        f"Note|{raw_text}|1700000000000000".encode("utf-8")
    ).hexdigest()
    assert left.legacy_source_id == f"googlekeep:{expected}"
    assert left.legacy_bridge_proven is False
    assert right.legacy_bridge_proven is False
    assert (
        v4_persist_request(left).legacy_reconciliation.kind
        is LegacyReconciliationKind.BLOCK_UNPROVEN
    )


def test_keep_parse_returns_core_records_and_all_adapters_use_persistible_projection(tmp_path):
    keep_root = tmp_path / "keep"
    _write_keep(keep_root, "note.json", _keep_payload())
    keep_parser = GoogleKeepParser()
    keep_records = keep_parser.build_v4_records(str(keep_root), ingestion_timestamp=INGESTED_AT)
    daylio_records = _daylio_records(tmp_path, ["2025-01-01,good,A,run"])
    chatgpt_records = ChatGPTParser().build_v4_records_from_conversation_list(
        _conversation(), ingestion_timestamp=INGESTED_AT
    )

    assert isinstance(keep_parser.parse(str(keep_root))[0], CoreRecord)
    for adapted in daylio_records + chatgpt_records + keep_records:
        assert adapted.candidate.record_state == DBPersister._persistible_record_state(
            adapted.record_data
        )
        assert adapted.legacy_bridge_proven is False
