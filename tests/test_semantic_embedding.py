import json
import os
import shutil
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from sentence_transformers import SentenceTransformer

from src.semantic.embedding import (
    CHUNKING_ALGORITHM_VERSION,
    CHUNK_SIZE_TOKENS,
    DETERMINISM_CONFIG,
    EMBEDDING_ALGORITHM_VERSION,
    EXPECTED_MODEL_ARTIFACT_MANIFEST_SHA256,
    MATERIAL_ARTIFACTS,
    MODEL_ID,
    MODEL_REVISION,
    OVERLAP_TOKENS,
    PASSAGE_PREFIX,
    QUERY_PREFIX,
    EmbeddingSpec,
    LocalE5Encoder,
    ModelIdentityError,
    deterministic_artifact_manifest,
    material_artifact_paths,
    normalized_text_sha256,
    vector_literal,
)


def make_spec(**changes):
    values = dict(
        model_id=MODEL_ID, model_revision=MODEL_REVISION,
        model_artifact_manifest_sha256="a" * 64, tokenizer_id=MODEL_ID,
        tokenizer_revision=MODEL_REVISION, dimension=384,
        chunk_size_tokens=CHUNK_SIZE_TOKENS, overlap_tokens=OVERLAP_TOKENS,
        query_prefix=QUERY_PREFIX, passage_prefix=PASSAGE_PREFIX,
        normalize_embeddings=True, max_sequence_length=512, pooling_method="mean",
        encoder_implementation="sentence-transformers", encoder_implementation_version="5.6.0",
        python_version="3.12.10", sentence_transformers_version="5.6.0",
        transformers_version="4.52.3", torch_version="2.7.0+cpu",
        inference_device="cpu", inference_dtype="float32", deterministic_algorithms=True,
        determinism_config=DETERMINISM_CONFIG,
        embedding_algorithm_version=EMBEDDING_ALGORITHM_VERSION,
        chunking_algorithm_version=CHUNKING_ALGORITHM_VERSION,
    )
    values.update(changes)
    return EmbeddingSpec(**values)


def write_material_fixture(root: Path, *, reverse_order: bool = False) -> None:
    for relative in reversed(MATERIAL_ARTIFACTS) if reverse_order else MATERIAL_ARTIFACTS:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(relative.encode("utf-8"))


def copy_material_snapshot(source: Path, destination: Path) -> None:
    for relative in MATERIAL_ARTIFACTS:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / relative, target)


def model_snapshot_path() -> Path:
    value = os.getenv("ALC_SEMANTIC_MODEL_PATH")
    if not value:
        pytest.skip("ALC_SEMANTIC_MODEL_PATH is required for local-model integration tests")
    return Path(value)


def test_spec_id_is_stable_and_canonicalizes_utf8_octets():
    spec = make_spec(query_prefix="query: á")
    assert spec.embedding_spec_id == make_spec(query_prefix="query: á").embedding_spec_id
    assert "query_prefix:9:query: á\n" in spec.canonical_payload_v1()


def test_every_v3_material_spec_field_changes_identity():
    spec = make_spec()
    for name in spec._FIELD_ORDER:
        value = getattr(spec, name)
        changed = not value if isinstance(value, bool) else value + 1 if isinstance(value, int) else value + "-changed"
        assert replace(spec, **{name: changed}).embedding_spec_id != spec.embedding_spec_id


def test_material_manifest_is_portable_and_ignores_nonmaterial_files(tmp_path):
    first, second = tmp_path / "cache-a", tmp_path / "cache-b"
    write_material_fixture(first)
    write_material_fixture(second, reverse_order=True)
    os.utime(second / MATERIAL_ARTIFACTS[0], (1, 1))
    assert deterministic_artifact_manifest(first)[1] == deterministic_artifact_manifest(second)[1]

    for name in ("README.md", ".lock", ".gitattributes", "evaluation/result.json", "onnx/model.onnx"):
        path = second / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("ignored", encoding="utf-8")
    assert deterministic_artifact_manifest(first)[1] == deterministic_artifact_manifest(second)[1]

    (second / MATERIAL_ARTIFACTS[0]).write_bytes(b"changed material")
    assert deterministic_artifact_manifest(first)[1] != deterministic_artifact_manifest(second)[1]
    (second / MATERIAL_ARTIFACTS[-1]).unlink()
    with pytest.raises(ModelIdentityError, match="missing required material"):
        material_artifact_paths(second)


def test_normalized_text_hash_and_float32_vector_literal():
    assert normalized_text_sha256("synthetic") == "b3cc0475bb78a5026098858e9889acf666d31062d513d303314eca31d36e72f2"
    assert vector_literal(np.array([0.1, 0.2], dtype=np.float32)) == "[0.100000001,0.200000003]"


def test_prefix_policy_is_not_interchangeable(monkeypatch):
    encoder = object.__new__(LocalE5Encoder)
    seen = []
    monkeypatch.setattr(encoder, "_encode", lambda texts: seen.extend(texts) or np.zeros((len(texts), 384), dtype=np.float32))
    encoder.encode_query("find it")
    encoder.encode_passages(["store it"])
    assert seen == ["query: find it", "passage: store it"]


def test_chunk_windows_follow_reference_tokens_and_exclude_encoder_tokens():
    class Tokenizer:
        def encode(self, text, **kwargs):
            if kwargs["add_special_tokens"]:
                return [999, 998, *range(500), 997]
            if not text:
                return []
            if text.startswith("0 "):
                return list(range(17))
            return list(range(500))

        def decode(self, ids, **_kwargs):
            return " ".join(str(token) for token in ids)

    encoder = object.__new__(LocalE5Encoder)
    encoder.tokenizer = Tokenizer()
    encoder.model = type("Model", (), {"max_seq_length": 512})()
    chunks = encoder.chunk_text("synthetic")
    assert [(chunk.token_start, chunk.token_end) for chunk in chunks] == [(0, 256), (192, 448), (384, 500)]
    assert chunks == encoder.chunk_text("synthetic")
    assert encoder.passage_input(chunks[0].text).startswith(PASSAGE_PREFIX)
    assert encoder.encoder_token_count(chunks[0].text) == 503
    assert encoder.reference_token_ids(chunks[0].text) != list(range(256))
    assert encoder.chunk_text("") == []


def test_minimal_material_snapshot_loads_offline_and_other_384_snapshot_is_rejected(tmp_path):
    source = model_snapshot_path()
    minimal = tmp_path / "minimal"
    copy_material_snapshot(source, minimal)
    encoder = LocalE5Encoder(minimal)
    assert encoder.artifact_manifest_sha256 == EXPECTED_MODEL_ARTIFACT_MANIFEST_SHA256
    assert encoder.model.get_embedding_dimension() == 384

    other = tmp_path / "other-384"
    copy_material_snapshot(source, other)
    pooling_path = other / "1_Pooling" / "config.json"
    pooling = json.loads(pooling_path.read_text(encoding="utf-8"))
    pooling["pooling_mode_mean_tokens"] = False
    pooling_path.write_text(json.dumps(pooling), encoding="utf-8")
    raw_other = SentenceTransformer(str(other), device="cpu", local_files_only=True, backend="torch")
    assert raw_other.get_embedding_dimension() == 384
    with pytest.raises(ModelIdentityError, match="does not match pinned"):
        LocalE5Encoder(other)


def test_real_chunk_contract_has_bounded_prefixed_inputs_and_retokenization_is_not_offset_basis():
    encoder = LocalE5Encoder(model_snapshot_path())
    text = "deterministic tokenizer window " * 180
    reference = encoder.reference_token_ids(text)
    chunks = encoder.chunk_text(text)
    assert chunks[0].token_start == 0
    assert chunks[0].token_end == CHUNK_SIZE_TOKENS
    for chunk in chunks:
        expected = encoder.tokenizer.decode(reference[chunk.token_start:chunk.token_end], skip_special_tokens=True, clean_up_tokenization_spaces=False)
        assert chunk.text == expected
        assert encoder.passage_input(chunk.text).startswith(PASSAGE_PREFIX)
        assert encoder.encoder_token_count(chunk.text) <= encoder.model.max_seq_length
    # decode -> re-tokenize is intentionally not an offset invariant.  It may
    # equal the reference for this input, while the mocked test proves a valid
    # divergence cannot alter persisted reference offsets.
