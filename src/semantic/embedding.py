"""Pinned, local derived embeddings compatible with the immutable V3 contract.

This module has no Core reader and no canonical database endpoint. A caller
must supply both text and an open PostgreSQL connection, keeping real-Core use
behind its own authorization gate.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import platform
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import torch
from huggingface_hub import snapshot_download
from sentence_transformers import SentenceTransformer


MODEL_ID = "intfloat/multilingual-e5-small"
MODEL_REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "
CHUNK_SIZE_TOKENS = 256
OVERLAP_TOKENS = 64
DETERMINISM_CONFIG = (
    "torch.use_deterministic_algorithms=true;warn_only=false;"
    "torch.set_num_threads=1;device=cpu;model.eval=true"
)
EMBEDDING_ALGORITHM_VERSION = "sentence-transformers-e5-encode/v1"
CHUNKING_ALGORITHM_VERSION = "reference-token-window/v2"

# Exact torch-backend material. Cache metadata, readmes, evaluation results and
# redundant torch/ONNX/OpenVINO formats do not participate in model identity.
MATERIAL_ARTIFACTS = tuple(
    sorted(
        (
            "1_Pooling/config.json",
            "config.json",
            "model.safetensors",
            "modules.json",
            "sentence_bert_config.json",
            "special_tokens_map.json",
            "tokenizer.json",
            "tokenizer_config.json",
        )
    )
)
EXPECTED_MODEL_ARTIFACT_MANIFEST_SHA256 = "b61c0dea1d7e8925e6bd8e1ccd46218eea8b09d96160f9971f63bd8b35a80d8b"


class ModelIdentityError(ValueError):
    """The local bytes are not the pinned, material model artifact set."""


@dataclass(frozen=True)
class EmbeddingSpec:
    """The full permanent V3 embedding_specs payload, except created_at."""

    model_id: str
    model_revision: str
    model_artifact_manifest_sha256: str
    tokenizer_id: str
    tokenizer_revision: str
    dimension: int
    chunk_size_tokens: int
    overlap_tokens: int
    query_prefix: str
    passage_prefix: str
    normalize_embeddings: bool
    max_sequence_length: int
    pooling_method: str
    encoder_implementation: str
    encoder_implementation_version: str
    python_version: str
    sentence_transformers_version: str
    transformers_version: str
    torch_version: str
    inference_device: str
    inference_dtype: str
    deterministic_algorithms: bool
    determinism_config: str
    embedding_algorithm_version: str
    chunking_algorithm_version: str
    spec_format_version: int = 1

    _FIELD_ORDER = (
        "spec_format_version", "model_id", "model_revision",
        "model_artifact_manifest_sha256", "tokenizer_id", "tokenizer_revision",
        "dimension", "chunk_size_tokens", "overlap_tokens", "query_prefix",
        "passage_prefix", "normalize_embeddings", "max_sequence_length",
        "pooling_method", "encoder_implementation", "encoder_implementation_version",
        "python_version", "sentence_transformers_version", "transformers_version",
        "torch_version", "inference_device", "inference_dtype",
        "deterministic_algorithms", "determinism_config", "embedding_algorithm_version",
        "chunking_algorithm_version",
    )

    def canonical_payload_v1(self) -> str:
        values = asdict(self)
        payload = "alc.embedding-spec/v1\n"
        for name in self._FIELD_ORDER:
            value = values[name]
            text = "true" if value is True else "false" if value is False else str(value)
            payload += f"{name}:{len(text.encode('utf-8'))}:{text}\n"
        return payload

    @property
    def embedding_spec_id(self) -> str:
        return hashlib.sha256(self.canonical_payload_v1().encode("utf-8")).hexdigest()

    def database_values(self) -> dict[str, Any]:
        values = asdict(self)
        values["embedding_spec_id"] = self.embedding_spec_id
        return values


@dataclass(frozen=True)
class TextChunk:
    """Reference-token window; offsets exclude prefix and special tokens."""

    chunk_index: int
    token_start: int
    token_end: int
    text: str


def configure_deterministic_cpu() -> None:
    """Apply the controls recorded in every generated embedding spec."""
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True, warn_only=False)


def _manifest_field(name: str, value: str) -> str:
    return f"{name}:{len(value.encode('utf-8'))}:{value}\n"


def material_artifact_paths(model_path: str | Path) -> tuple[Path, ...]:
    """Return exactly the declared material artifact set or fail closed."""
    root = Path(model_path).resolve()
    if not root.is_dir():
        raise ModelIdentityError("model artifact root is not a directory")
    paths = tuple(root / relative for relative in MATERIAL_ARTIFACTS)
    missing = [path.relative_to(root).as_posix() for path in paths if not path.is_file()]
    if missing:
        raise ModelIdentityError("missing required material artifacts: " + ", ".join(missing))
    return paths


def deterministic_artifact_manifest(model_path: str | Path) -> tuple[str, str]:
    """Canonical manifest for material torch-backend artifacts only.

    It is independent of cache root, symlink target, mtime, traversal order and
    every file outside MATERIAL_ARTIFACTS.
    """
    root = Path(model_path).resolve()
    rows = ["alc.model-artifact-manifest/v1\n"]
    for artifact in material_artifact_paths(root):
        relative = artifact.relative_to(root).as_posix()
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        rows.extend((
            _manifest_field("path", relative),
            _manifest_field("size", str(artifact.stat().st_size)),
            _manifest_field("sha256", digest),
        ))
    manifest = "".join(rows)
    return manifest, hashlib.sha256(manifest.encode("utf-8")).hexdigest()


def validate_pinned_model_material(model_path: str | Path) -> tuple[str, str]:
    """Authenticate an acquired/copy-tested directory by its material bytes."""
    manifest, manifest_sha256 = deterministic_artifact_manifest(model_path)
    if manifest_sha256 != EXPECTED_MODEL_ARTIFACT_MANIFEST_SHA256:
        raise ModelIdentityError(
            "model material manifest does not match pinned "
            f"{MODEL_ID}@{MODEL_REVISION}"
        )
    return manifest, manifest_sha256


def acquire_pinned_model(cache_dir: str | Path | None = None) -> Path:
    """Resolve only pinned repo + revision, then authenticate local bytes."""
    snapshot = snapshot_download(
        repo_id=MODEL_ID,
        revision=MODEL_REVISION,
        allow_patterns=list(MATERIAL_ARTIFACTS),
        cache_dir=str(cache_dir) if cache_dir is not None else None,
    )
    path = Path(snapshot)
    validate_pinned_model_material(path)
    return path


class LocalE5Encoder:
    """Pinned multilingual-e5-small torch encoder with explicit V3 offsets."""

    def __init__(self, model_path: str | Path):
        configure_deterministic_cpu()
        self.model_path = Path(model_path).resolve()
        self._manifest, self._manifest_sha256 = validate_pinned_model_material(
            self.model_path
        )
        self.model = SentenceTransformer(
            str(self.model_path), device="cpu", local_files_only=True, backend="torch"
        )
        self.model.eval()
        self.model.max_seq_length = min(self.model.max_seq_length, 512)
        self.tokenizer = self.model.tokenizer
        dimension = self.model.get_embedding_dimension()
        if dimension != 384:
            raise ModelIdentityError(f"pinned model dimension must be 384, got {dimension}")
        if self.model.max_seq_length < CHUNK_SIZE_TOKENS:
            raise ModelIdentityError("model max sequence length cannot satisfy chunk policy")

    @classmethod
    def acquire(cls, cache_dir: str | Path | None = None) -> "LocalE5Encoder":
        """Operational route: resolve repo + immutable revision before local use."""
        return cls(acquire_pinned_model(cache_dir))

    @property
    def artifact_manifest_sha256(self) -> str:
        return self._manifest_sha256

    @property
    def artifact_manifest(self) -> str:
        return self._manifest

    def build_spec(self) -> EmbeddingSpec:
        return EmbeddingSpec(
            model_id=MODEL_ID, model_revision=MODEL_REVISION,
            model_artifact_manifest_sha256=self.artifact_manifest_sha256,
            tokenizer_id=MODEL_ID, tokenizer_revision=MODEL_REVISION,
            dimension=384, chunk_size_tokens=CHUNK_SIZE_TOKENS,
            overlap_tokens=OVERLAP_TOKENS, query_prefix=QUERY_PREFIX,
            passage_prefix=PASSAGE_PREFIX, normalize_embeddings=True,
            max_sequence_length=self.model.max_seq_length, pooling_method="mean",
            encoder_implementation="sentence-transformers",
            encoder_implementation_version=importlib.metadata.version("sentence-transformers"),
            python_version=platform.python_version(),
            sentence_transformers_version=importlib.metadata.version("sentence-transformers"),
            transformers_version=importlib.metadata.version("transformers"),
            torch_version=torch.__version__, inference_device="cpu",
            inference_dtype="float32", deterministic_algorithms=True,
            determinism_config=DETERMINISM_CONFIG,
            embedding_algorithm_version=EMBEDDING_ALGORITHM_VERSION,
            chunking_algorithm_version=CHUNKING_ALGORITHM_VERSION,
        )

    def reference_token_ids(self, normalized_text: str) -> list[int]:
        """Tokenization for offsets: normalized_text only, no special tokens."""
        if not isinstance(normalized_text, str):
            raise TypeError("normalized_text must be a string")
        return self.tokenizer.encode(
            normalized_text, add_special_tokens=False, truncation=False, verbose=False
        )

    def chunk_text(self, normalized_text: str) -> list[TextChunk]:
        """Window reference tokens and deterministically decode each passage."""
        token_ids = self.reference_token_ids(normalized_text)
        stride = CHUNK_SIZE_TOKENS - OVERLAP_TOKENS
        chunks: list[TextChunk] = []
        for chunk_index, token_start in enumerate(range(0, len(token_ids), stride)):
            token_end = min(token_start + CHUNK_SIZE_TOKENS, len(token_ids))
            if token_start == token_end:
                break
            decoded = self.tokenizer.decode(
                token_ids[token_start:token_end], skip_special_tokens=True,
                clean_up_tokenization_spaces=False,
            )
            chunk = TextChunk(chunk_index, token_start, token_end, decoded)
            if self.encoder_token_count(chunk.text) > self.model.max_seq_length:
                raise ModelIdentityError("prefixed chunk exceeds model max sequence length")
            chunks.append(chunk)
            if token_end == len(token_ids):
                break
        return chunks

    @staticmethod
    def passage_input(decoded_window: str) -> str:
        return PASSAGE_PREFIX + decoded_window

    def encoder_token_count(self, decoded_window: str) -> int:
        """Actual encoder token count; it is deliberately not the V3 offset basis."""
        return len(self.tokenizer.encode(
            self.passage_input(decoded_window), add_special_tokens=True
        ))

    def encode_passages(self, passages: Sequence[str]) -> np.ndarray:
        return self._encode([self.passage_input(passage) for passage in passages])

    def encode_query(self, query: str) -> np.ndarray:
        return self._encode([QUERY_PREFIX + query])[0]

    def _encode(self, prefixed_texts: Sequence[str]) -> np.ndarray:
        vectors = self.model.encode(
            list(prefixed_texts), convert_to_numpy=True, normalize_embeddings=True,
            precision="float32", show_progress_bar=False,
        )
        vectors = np.asarray(vectors, dtype=np.float32)
        if vectors.ndim != 2 or vectors.shape[1] != 384:
            raise ModelIdentityError("encoder output must be float32 with dimension 384")
        return vectors


def normalized_text_sha256(normalized_text: str) -> str:
    if not isinstance(normalized_text, str):
        raise TypeError("normalized_text must be a string")
    return hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()


def vector_literal(vector: np.ndarray) -> str:
    values = np.asarray(vector, dtype=np.float32)
    if values.ndim != 1:
        raise ValueError("vector must be one-dimensional")
    return "[" + ",".join(format(float(value), ".9g") for value in values) + "]"


class DerivedEmbeddingRepository:
    """Minimal writer for an explicitly supplied derived V3 spec and chunks."""

    def __init__(self, connection: Any):
        self.connection = connection

    def persist_spec(self, spec: EmbeddingSpec) -> bool:
        values = spec.database_values()
        columns = tuple(values)
        sql = (
            f"INSERT INTO public.embedding_specs ({', '.join(columns)}) "
            f"VALUES ({', '.join('%(' + name + ')s' for name in columns)}) "
            "ON CONFLICT (embedding_spec_id) DO NOTHING"
        )
        with self.connection.cursor() as cursor:
            cursor.execute(sql, values)
            return cursor.rowcount == 1

    def persist_chunks(
        self, *, core_record_id: str, spec: EmbeddingSpec, normalized_text: str,
        chunks: Sequence[TextChunk], vectors: np.ndarray,
    ) -> int:
        if len(chunks) != len(vectors):
            raise ValueError("each chunk must have exactly one vector")
        text_hash = normalized_text_sha256(normalized_text)
        inserted = 0
        sql = """
            INSERT INTO public.core_record_embeddings (
                core_record_id, embedding_spec_id, chunk_index, token_start,
                token_end, normalized_text_sha256, embedding
            ) VALUES (%s, %s, %s, %s, %s, %s, %s::vector)
            ON CONFLICT (core_record_id, embedding_spec_id, chunk_index) DO NOTHING
        """
        with self.connection.cursor() as cursor:
            for chunk, vector in zip(chunks, vectors, strict=True):
                cursor.execute(sql, (
                    core_record_id, spec.embedding_spec_id, chunk.chunk_index,
                    chunk.token_start, chunk.token_end, text_hash, vector_literal(vector),
                ))
                inserted += cursor.rowcount
        return inserted

    def persist_record_embeddings(
        self, *, core_record_id: str, normalized_text: str, encoder: LocalE5Encoder
    ) -> tuple[EmbeddingSpec, list[TextChunk], int]:
        spec = encoder.build_spec()
        self.persist_spec(spec)
        chunks = encoder.chunk_text(normalized_text)
        vectors = encoder.encode_passages([chunk.text for chunk in chunks]) if chunks else np.empty(
            (0, spec.dimension), dtype=np.float32
        )
        inserted = self.persist_chunks(
            core_record_id=core_record_id, spec=spec, normalized_text=normalized_text,
            chunks=chunks, vectors=vectors,
        )
        return spec, chunks, inserted
