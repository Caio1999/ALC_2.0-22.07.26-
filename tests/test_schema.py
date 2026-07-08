# Destino real: tests/test_schema.py (substitui scripts/test_schema.py — ver
# BLUEPRINT.md §18.1 item 3 e ROADMAP.md Fase 0).
#
# Requer pytest: pip install pytest (ou adicionar a requirements/dev).
# Rodar com: pytest tests/test_schema.py -v

import uuid
from datetime import datetime

import pytest
from pydantic import ValidationError

from src.core.schema_models import (
    CoreRecord,
    Content,
    Provenance,
    Evidence,
    Hypothesis,
    RivalHypothesis,
)


def make_core_record(**overrides) -> CoreRecord:
    defaults = dict(
        id=str(uuid.uuid4()),
        type="observation",
        source="daylio",
        timestamp=datetime.now(),
        content=Content(raw_text="teste", normalized_text="teste"),
        provenance=Provenance(
            origin_system="daylio",
            ingestion_method="manual_upload",
            ingestion_timestamp=datetime.now(),
            parser_version="v0.1.0",
        ),
        confidence=1.0,
    )
    defaults.update(overrides)
    return CoreRecord(**defaults)


def test_core_record_valid_minimal():
    record = make_core_record()
    assert record.system_status == "active"
    assert record.version == 1
    assert record.previous_version_id is None


def test_core_record_rejects_invalid_system_status():
    with pytest.raises(ValidationError):
        make_core_record(system_status="deleted")


def test_core_record_versioning_chain():
    original = make_core_record()
    revised = make_core_record(previous_version_id=original.id, version=2)
    assert revised.previous_version_id == original.id
    assert revised.version == 2


def test_evidence_requires_core_record_id():
    evidence = Evidence(
        id=str(uuid.uuid4()),
        origin="query_engine.by_entity",
        core_record_id=str(uuid.uuid4()),
        weight=0.8,
        confidence=0.9,
        reason="Mencao direta no texto original",
        generated_at=datetime.now(),
    )
    assert evidence.core_record_id
    assert 0.0 <= evidence.confidence <= 1.0


def test_hypothesis_rejects_missing_rival_hypothesis():
    # Regra dura do Blueprint §11.6: rival_hypothesis e obrigatorio.
    with pytest.raises(ValidationError):
        Hypothesis(
            hypothesis_id=str(uuid.uuid4()),
            created_at=datetime.now(),
            statement="Padrao X ocorre em periodos de estresse",
            confidence_score=0.6,
            confidence_basis="3 CoreRecords convergentes",
            overinterpretation_risk="medium",
        )


def test_hypothesis_valid_with_rival():
    hypothesis = Hypothesis(
        hypothesis_id=str(uuid.uuid4()),
        created_at=datetime.now(),
        statement="Padrao X ocorre em periodos de estresse",
        confidence_score=0.6,
        confidence_basis="3 CoreRecords convergentes em 2 fontes distintas",
        rival_hypothesis=RivalHypothesis(
            statement="Padrao X e coincidencia temporal, sem relacao causal",
            why_considered="Baixo volume de dados (n=3)",
            why_not_preferred="Recorrencia em fontes independentes (Daylio + ChatGPT)",
        ),
        overinterpretation_risk="medium",
    )
    assert hypothesis.status == "active"
    assert hypothesis.rival_hypothesis.statement
