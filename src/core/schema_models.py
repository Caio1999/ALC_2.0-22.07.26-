from pydantic import BaseModel, model_validator
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime

# ============================================================
# CORE RECORD — já implementado, mantido sem alterações estruturais
# ============================================================

class Mention(BaseModel):
    start_char: Optional[int] = None
    end_char: Optional[int] = None
    context: str

class Entity(BaseModel):
    entity_id: str
    type: str
    name: str
    aliases: List[str] = []
    attributes: Dict[str, Any] = {}
    mentions: List[Mention] = []
    confidence: float

class Participant(BaseModel):
    entity_id: str
    role: str

class Event(BaseModel):
    event_id: str
    type: str
    start_time: datetime
    end_time: Optional[datetime] = None
    participants: List[Participant] = []
    related_entities: List[str] = []
    description: str
    confidence: float

class Relation(BaseModel):
    relation_id: str
    from_id: str
    to_id: str
    relation_type: str
    weight: float
    confidence: float
    evidence_context: str

class AIProcessingContext(BaseModel):
    model_or_service_used: Optional[str] = None
    operation_type: Optional[str] = None

class Provenance(BaseModel):
    origin_system: str
    origin_file: Optional[str] = None
    ingestion_method: str
    ingestion_timestamp: datetime
    parser_version: str
    ai_processing_context: Optional[AIProcessingContext] = None

class Content(BaseModel):
    raw_text: str
    normalized_text: str

class CoreRecord(BaseModel):
    id: str
    schema_version: str = "1.1.0"
    previous_version_id: Optional[str] = None
    # Alinhado com SCHEMA - DATA CONTRACT.json §1 (enum: active, quarantine, review_pending)
    system_status: Literal["active", "quarantine", "review_pending"] = "active"
    type: str
    source: str
    source_id: Optional[str] = None
    source_item_id: Optional[str] = None
    source_occurrence_key: Optional[str] = None
    source_state_sha256: Optional[str] = None
    record_state_sha256: Optional[str] = None
    version_reason: Optional[Literal["SOURCE_CHANGE", "PARSER_UPGRADE"]] = None
    timestamp: datetime
    content: Content
    entities: List[Entity] = []
    events: List[Event] = []
    relations: List[Relation] = []
    provenance: Provenance
    confidence: float
    version: int = 1

    @model_validator(mode="after")
    def validate_v4_shape(self) -> "CoreRecord":
        v4_values = (
            self.source_item_id,
            self.source_occurrence_key,
            self.source_state_sha256,
            self.record_state_sha256,
            self.version_reason,
        )
        if all(value is None for value in v4_values):
            return self

        if self.source_id is None or not self.source_id.startswith("alc:v1:"):
            raise ValueError("V4 CoreRecord requires an alc:v1 source_id")
        self._require_sha256(self.source_id.removeprefix("alc:v1:"), "source_id")
        self._require_sha256(self.source_state_sha256, "source_state_sha256")
        self._require_sha256(self.record_state_sha256, "record_state_sha256")

        if self.source_item_id is None:
            self._require_sha256(self.source_occurrence_key, "source_occurrence_key")
            if (
                self.version != 1
                or self.previous_version_id is not None
                or self.version_reason is not None
            ):
                raise ValueError("identityless V4 CoreRecord must be standalone version 1")
            return self

        if not self.source_item_id.strip():
            raise ValueError("source_item_id must be a non-empty string")
        if self.source_occurrence_key is not None:
            self._require_sha256(self.source_occurrence_key, "source_occurrence_key")
        if self.version == 1:
            if self.previous_version_id is not None or self.version_reason is not None:
                raise ValueError("logical V4 version 1 must not have lineage metadata")
        elif self.version >= 2:
            if self.previous_version_id is None or self.version_reason is None:
                raise ValueError("logical V4 version 2+ requires predecessor and reason")
        else:
            raise ValueError("V4 version must be a positive integer")
        return self

    @staticmethod
    def _require_sha256(value: Optional[str], field_name: str) -> None:
        if (
            not isinstance(value, str)
            or len(value) != 64
            or any(character not in "0123456789abcdef" for character in value)
        ):
            raise ValueError(f"{field_name} must be lowercase SHA-256 hex")


# ============================================================
# EVIDENCE — Blueprint §11.5 (antes ausente, adicionado nesta revisão)
# ============================================================

class Evidence(BaseModel):
    """
    Ponte formal entre um CoreRecord e uma Hypothesis. Nenhuma Hypothesis pode
    citar dados brutos diretamente — deve sempre passar por um objeto Evidence
    rastreável. Ver HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md §3, que deve usar
    exatamente esta estrutura em seus exemplos (não uma versão resumida).
    """
    id: str
    origin: str  # ex: "query_engine.by_entity", "consolidation_engine"
    core_record_id: str
    weight: float
    confidence: float
    reason: str
    supports: Optional[str] = None      # hypothesis_id que esta evidência sustenta
    contradicts: Optional[str] = None   # hypothesis_id que esta evidência contradiz
    generated_at: datetime


# ============================================================
# HYPOTHESIS — Blueprint §11.6 (antes só especificado em Markdown)
# ============================================================

class RivalHypothesis(BaseModel):
    statement: str
    why_considered: str
    why_not_preferred: str


class RevisionEntry(BaseModel):
    date: datetime
    change: str
    trigger: str


class Hypothesis(BaseModel):
    hypothesis_id: str
    created_at: datetime
    schema_version: str = "1.0"
    statement: str
    confidence_score: float
    confidence_basis: str
    supporting_evidence: List[Evidence] = []
    # Regra dura (Blueprint §11.6, HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md §4.1):
    # nenhuma Hypothesis pode existir sem rival_hypothesis preenchido.
    rival_hypothesis: RivalHypothesis
    overinterpretation_risk: Literal["low", "medium", "high"]
    overinterpretation_notes: Optional[str] = None
    limitations: List[str] = []
    revision_history: List[RevisionEntry] = []
    status: Literal["active", "revised", "rejected", "superseded"] = "active"
