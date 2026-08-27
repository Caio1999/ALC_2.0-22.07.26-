from datetime import datetime
from enum import IntEnum

import pytest

from src.core.versioning import (
    CanonicalJsonError,
    AmbiguousIdentitylessMultisetError,
    IdentityMode,
    IdentityPolicy,
    InvariantFailureError,
    SourceCandidate,
    VersionDecision,
    VersionDecisionKind,
    VersionHead,
    VersionReason,
    canonical_json_bytes,
    classify_identityless,
    classify_logical,
    materialize_candidate,
    materialize_snapshot,
    sha256_hex,
    source_occurrence_key,
    v4_source_id,
)


def logical_candidate(source_state="A", record_state="record-A", parser_version="parser-1"):
    return SourceCandidate(
        source="synthetic",
        parser_version=parser_version,
        source_state={"state": source_state},
        record_state={"record": record_state},
        identity=IdentityPolicy(
            mode=IdentityMode.LOGICAL,
            source_item_id="item-1",
        ),
    )


def identityless_candidate(source_state, record_state=None, parser_version="parser-1"):
    return SourceCandidate(
        source="synthetic",
        parser_version=parser_version,
        source_state={"state": source_state},
        record_state={"record": record_state or f"record-{source_state}"},
        identity=IdentityPolicy(mode=IdentityMode.MULTISET),
    )


def head_from(materialized, *, record_id="head-1", version=1, parser_version=None):
    return VersionHead(
        id=record_id,
        version=version,
        source_state_sha256=materialized.source_state_sha256,
        record_state_sha256=materialized.record_state_sha256,
        parser_version=parser_version or materialized.candidate.parser_version,
    )


def state_keyed_occurrences(materialized):
    return {
        item.candidate.source_state["state"]: item.source_occurrence_key
        for item in materialized
    }


def test_canonical_json_ignores_key_order_and_preserves_unicode():
    left = {"beta": [True, None, "café"], "alpha": {"x": 1}}
    right = {"alpha": {"x": 1}, "beta": [True, None, "café"]}

    assert canonical_json_bytes(left) == canonical_json_bytes(right)
    assert canonical_json_bytes(left) == b'{"alpha":{"x":1},"beta":[true,null,"caf\xc3\xa9"]}'


@pytest.mark.parametrize(
    "value",
    [
        datetime(2026, 1, 1),
        float("nan"),
        float("inf"),
        ("tuple",),
        {1: "non-string key"},
        IntEnum("One", {"ONE": 1}).ONE,
    ],
)
def test_noncanonical_inputs_fail_explicitly(value):
    with pytest.raises(CanonicalJsonError):
        canonical_json_bytes(value)


def test_sha256_is_lowercase_64_hex_and_rejects_non_bytes():
    digest = sha256_hex(b"VERSION-01")

    assert digest == "205e645ad64f8a066cac7f985222d3b01157005245bd59238a9003c6aa19dc87"
    assert len(digest) == 64
    assert digest == digest.lower()
    with pytest.raises(TypeError):
        sha256_hex("VERSION-01")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("source_state", "record_state"),
    [
        ({"parser_version": "wrong-place"}, {"record": "safe"}),
        ({"factual": "safe"}, {"id": "generated-record-id"}),
        ({"factual": "safe"}, {"entity_id": "generated-entity-id"}),
        ({"path": "mutable-export-path"}, {"record": "safe"}),
    ],
)
def test_volatile_or_derived_fields_are_rejected_from_fingerprints(source_state, record_state):
    candidate = SourceCandidate(
        source="synthetic",
        parser_version="parser-1",
        source_state=source_state,
        record_state=record_state,
        identity=IdentityPolicy(mode=IdentityMode.MULTISET),
    )

    with pytest.raises(CanonicalJsonError):
        materialize_candidate(candidate, ordinal=1)


@pytest.mark.parametrize(
    ("source_state", "record_state"),
    [
        ({"nested": [{"record_state_sha256": "derived"}]}, {"record": "safe"}),
        ({"factual": "safe"}, {"nested": [{"source_state_sha256": "derived"}]}),
    ],
)
def test_cross_fingerprint_contamination_is_rejected_recursively(source_state, record_state):
    candidate = SourceCandidate(
        source="synthetic",
        parser_version="parser-1",
        source_state=source_state,
        record_state=record_state,
        identity=IdentityPolicy(mode=IdentityMode.MULTISET),
    )

    with pytest.raises(CanonicalJsonError):
        materialize_candidate(candidate, ordinal=1)


def test_v4_source_id_golden_vector():
    source_id = v4_source_id(
        source="synthetic",
        source_item_id="item-1",
        source_occurrence_key=None,
        version=2,
        source_state_hash="a" * 64,
        record_state_hash="b" * 64,
    )

    assert source_id == "alc:v1:e387543ba90dc96730a43026b6eb28985a5faf959172e4a7f42fca460ad02d97"


def test_source_id_changes_when_any_relevant_payload_field_changes():
    baseline = dict(
        source="synthetic",
        source_item_id="item-1",
        source_occurrence_key=None,
        version=1,
        source_state_hash="a" * 64,
        record_state_hash="b" * 64,
    )
    baseline_id = v4_source_id(**baseline)
    variants = [
        {**baseline, "source": "other"},
        {**baseline, "source_item_id": "item-2"},
        {**baseline, "source_occurrence_key": "occurrence-1"},
        {**baseline, "version": 2},
        {**baseline, "source_state_hash": "c" * 64},
        {**baseline, "record_state_hash": "d" * 64},
    ]

    assert all(v4_source_id(**variant) != baseline_id for variant in variants)


def test_first_logical_item_is_new_record_v1_without_reason():
    decision = classify_logical(materialize_candidate(logical_candidate()), None)

    assert decision.kind is VersionDecisionKind.NEW_RECORD
    assert decision.version == 1
    assert decision.previous_version_id is None
    assert decision.version_reason is None
    assert decision.source_id and decision.source_id.startswith("alc:v1:")


def test_identical_logical_item_is_no_op_even_after_parser_version_change():
    original = materialize_candidate(logical_candidate())
    same_fingerprints = materialize_candidate(logical_candidate(parser_version="parser-2"))
    decision = classify_logical(same_fingerprints, head_from(original))

    assert decision.kind is VersionDecisionKind.NO_OP


def test_logical_source_change_takes_precedence_over_parser_change():
    original = materialize_candidate(logical_candidate())
    changed = materialize_candidate(
        logical_candidate(source_state="B", record_state="record-B", parser_version="parser-2")
    )
    decision = classify_logical(changed, head_from(original, record_id="v1"))

    assert decision.kind is VersionDecisionKind.SOURCE_CHANGE
    assert decision.version == 2
    assert decision.previous_version_id == "v1"
    assert decision.version_reason is VersionReason.SOURCE_CHANGE


def test_logical_parser_upgrade_changes_only_record_state():
    original = materialize_candidate(logical_candidate())
    upgraded = materialize_candidate(logical_candidate(record_state="record-upgraded", parser_version="parser-2"))
    decision = classify_logical(upgraded, head_from(original, record_id="v1"))

    assert decision.kind is VersionDecisionKind.PARSER_UPGRADE
    assert decision.version == 2
    assert decision.previous_version_id == "v1"
    assert decision.version_reason is VersionReason.PARSER_UPGRADE


def test_same_source_with_changed_record_and_same_parser_stops():
    original = materialize_candidate(logical_candidate())
    incompatible = materialize_candidate(logical_candidate(record_state="unexpected"))
    with pytest.raises(InvariantFailureError, match="unchanged"):
        classify_logical(incompatible, head_from(original))


@pytest.mark.parametrize(
    "kwargs",
    [
        {
            "kind": VersionDecisionKind.NEW_RECORD,
            "version": 2,
            "previous_version_id": "v1",
            "version_reason": VersionReason.SOURCE_CHANGE,
            "source_id": "alc:v1:valid",
        },
        {
            "kind": VersionDecisionKind.SOURCE_CHANGE,
            "version": 1,
            "previous_version_id": None,
            "version_reason": None,
            "source_id": "alc:v1:valid",
        },
        {
            "kind": VersionDecisionKind.PARSER_UPGRADE,
            "version": 2,
            "previous_version_id": "v1",
            "version_reason": VersionReason.SOURCE_CHANGE,
            "source_id": "alc:v1:valid",
        },
        {
            "kind": VersionDecisionKind.NO_OP,
            "version": 1,
            "previous_version_id": None,
            "version_reason": None,
            "source_id": None,
        },
        {
            "kind": VersionDecisionKind.STOP,
            "version": None,
            "previous_version_id": None,
            "version_reason": None,
            "source_id": None,
            "detail": "must raise instead",
        },
    ],
)
def test_invalid_version_decision_states_are_rejected(kwargs):
    with pytest.raises(ValueError):
        VersionDecision(**kwargs)


def test_a_b_a_remains_append_only_v1_v2_v3():
    a = materialize_candidate(logical_candidate(source_state="A", record_state="record-A"))
    first = classify_logical(a, None)
    b = materialize_candidate(logical_candidate(source_state="B", record_state="record-B"))
    second = classify_logical(b, head_from(a, record_id="v1", version=first.version))
    final_a = materialize_candidate(logical_candidate(source_state="A", record_state="record-A"))
    third = classify_logical(final_a, head_from(b, record_id="v2", version=second.version))

    assert [first.version, second.version, third.version] == [1, 2, 3]
    assert [first.kind, second.kind, third.kind] == [
        VersionDecisionKind.NEW_RECORD,
        VersionDecisionKind.SOURCE_CHANGE,
        VersionDecisionKind.SOURCE_CHANGE,
    ]


def test_identityless_is_always_standalone_v1_and_exact_reingest_is_no_op():
    candidate = materialize_snapshot([identityless_candidate("A")])[0]
    inserted = classify_identityless(candidate, None)
    noop = classify_identityless(candidate, candidate)

    assert inserted.kind is VersionDecisionKind.NEW_RECORD
    assert inserted.version == 1
    assert inserted.previous_version_id is None
    assert inserted.version_reason is None
    assert noop.kind is VersionDecisionKind.NO_OP


def test_identityless_s1_reorder_and_growth_preserve_existing_multiset_keys():
    s1 = materialize_snapshot([identityless_candidate("A"), identityless_candidate("B")])
    reorder = materialize_snapshot([identityless_candidate("B"), identityless_candidate("A")])
    s2 = materialize_snapshot(
        [identityless_candidate("A"), identityless_candidate("B"), identityless_candidate("C")]
    )

    s1_keys = state_keyed_occurrences(s1)
    assert state_keyed_occurrences(reorder) == s1_keys
    assert state_keyed_occurrences(s2)["A"] == s1_keys["A"]
    assert state_keyed_occurrences(s2)["B"] == s1_keys["B"]
    assert state_keyed_occurrences(s2)["C"] not in s1_keys.values()


def test_identityless_duplicate_slots_are_distinct_and_growth_preserves_prior_slots():
    two = materialize_snapshot([identityless_candidate("A"), identityless_candidate("A")])
    three = materialize_snapshot(
        [identityless_candidate("A"), identityless_candidate("A"), identityless_candidate("A")]
    )

    two_keys = {item.source_occurrence_key for item in two}
    three_keys = {item.source_occurrence_key for item in three}
    assert len(two_keys) == 2
    assert two_keys.issubset(three_keys)
    assert len(three_keys) == 3


def test_identityless_multiset_with_mixed_record_states_fails_closed():
    ambiguous = [
        identityless_candidate("A", record_state="record-1"),
        identityless_candidate("A", record_state="record-2"),
    ]

    with pytest.raises(AmbiguousIdentitylessMultisetError, match="multiple record states"):
        materialize_snapshot(ambiguous)


@pytest.mark.parametrize("ordinal", [0, -1, True, False, IntEnum("Two", {"TWO": 2}).TWO])
def test_multiset_ordinal_requires_a_positive_builtin_int(ordinal):
    with pytest.raises(ValueError):
        source_occurrence_key(identityless_candidate("A"), ordinal=ordinal)


def test_native_and_structural_keys_have_separate_domains_and_policy_versions():
    native = SourceCandidate(
        source="synthetic",
        parser_version="parser-1",
        source_state={"state": "A"},
        record_state={"record": "A"},
        identity=IdentityPolicy(mode=IdentityMode.NATIVE, locator={"id": "note-1"}),
    )
    structural = SourceCandidate(
        source="synthetic",
        parser_version="parser-1",
        source_state={"state": "A"},
        record_state={"record": "A"},
        identity=IdentityPolicy(mode=IdentityMode.STRUCTURAL, locator={"id": "note-1"}),
    )
    native_policy_v2 = SourceCandidate(
        source="synthetic",
        parser_version="parser-1",
        source_state={"state": "A"},
        record_state={"record": "A"},
        identity=IdentityPolicy(
            mode=IdentityMode.NATIVE,
            locator={"id": "note-1"},
            policy_version=2,
        ),
    )

    native_key = source_occurrence_key(native)
    assert native_key == source_occurrence_key(native)
    assert native_key != source_occurrence_key(structural)
    assert native_key != source_occurrence_key(native_policy_v2)


@pytest.mark.parametrize("mode", [IdentityMode.NATIVE, IdentityMode.STRUCTURAL])
def test_native_and_structural_locators_reject_derived_fingerprint_fields(mode):
    with pytest.raises(CanonicalJsonError):
        IdentityPolicy(mode=mode, locator={"record_state_sha256": "derived"})


@pytest.mark.parametrize("mode", [IdentityMode.NATIVE, IdentityMode.STRUCTURAL])
def test_identityless_strong_locator_state_change_is_new_standalone_v1(mode):
    original = materialize_candidate(
        SourceCandidate(
            source="synthetic",
            parser_version="parser-1",
            source_state={"state": "A"},
            record_state={"record": "A"},
            identity=IdentityPolicy(mode=mode, locator={"locator": "stable-1"}),
        )
    )
    changed = materialize_candidate(
        SourceCandidate(
            source="synthetic",
            parser_version="parser-2",
            source_state={"state": "A-prime"},
            record_state={"record": "A-prime"},
            identity=IdentityPolicy(mode=mode, locator={"locator": "stable-1"}),
        )
    )
    decision = classify_identityless(changed, original)

    assert changed.source_occurrence_key == original.source_occurrence_key
    assert decision.kind is VersionDecisionKind.NEW_RECORD
    assert decision.version == 1
    assert decision.previous_version_id is None
    assert decision.version_reason is None
    assert decision.source_id != classify_identityless(original, None).source_id


def test_identityless_changed_state_is_new_standalone_v1_without_predecessor():
    original = materialize_snapshot([identityless_candidate("A")])[0]
    changed = materialize_snapshot([identityless_candidate("A-prime")])[0]
    decision = classify_identityless(changed, original)

    assert decision.kind is VersionDecisionKind.NEW_RECORD
    assert decision.version == 1
    assert decision.previous_version_id is None
    assert decision.version_reason is None
    assert decision.source_id != classify_identityless(original, None).source_id
