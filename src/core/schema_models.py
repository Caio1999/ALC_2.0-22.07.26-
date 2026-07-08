from pydantic import BaseModel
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
    timestamp: datetime
    content: Content
    entities: List[Entity] = []
    events: List[Event] = []
    relations: List[Relation] = []
    provenance: Provenance
    confidence: float
    version: int = 1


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
