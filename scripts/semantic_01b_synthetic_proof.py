"""Run G-MVP-SEMANTIC-01B only against a disposable PostgreSQL database."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import psycopg2

# Running this file by path makes its directory sys.path[0], not the project root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.semantic.embedding import (
    DerivedEmbeddingRepository,
    LocalE5Encoder,
    normalized_text_sha256,
    vector_literal,
)


RECORDS = (
    ("00000000-0000-0000-0000-000000000301", "walking", "I walk beside a quiet river outdoors each morning."),
    ("00000000-0000-0000-0000-000000000302", "control", "The database migration creates a unique index for rows."),
    (
        "00000000-0000-0000-0000-000000000303",
        "window",
        " ".join(["deterministic tokenizer window"] * 180),
    ),
)


def require_rejected(connection, sql, params, label):
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
        connection.rollback()
    except psycopg2.Error:
        connection.rollback()
        return
    raise AssertionError(f"V3 accepted {label}")


def insert_synthetic_core_records(connection):
    sql = """
        INSERT INTO public.core_records (
            id, schema_version, type, source, source_id, timestamp, content, provenance
        ) VALUES (%s, '1.1.0', 'observation', 'synthetic-semantic-01b', %s,
                  '2026-01-01T00:00:00+00'::timestamptz, %s::jsonb,
                  '{"origin_system":"synthetic"}'::jsonb)
        ON CONFLICT (id) DO NOTHING
    """
    with connection.cursor() as cursor:
        for record_id, source_id, text in RECORDS:
            cursor.execute(
                sql,
                (record_id, source_id, json.dumps({"raw_text": text, "normalized_text": text})),
            )


def scalar(connection, sql, params=()):
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone()[0]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dsn", required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--model-cache-dir")
    source.add_argument("--model-path")
    args = parser.parse_args()

    encoder = (
        LocalE5Encoder.acquire(args.model_cache_dir)
        if args.model_cache_dir is not None
        else LocalE5Encoder(args.model_path)
    )
    spec = encoder.build_spec()
    connection = psycopg2.connect(args.dsn)
    try:
        insert_synthetic_core_records(connection)
        repository = DerivedEmbeddingRepository(connection)
        first_inserted = 0
        expected_chunks = 0
        for record_id, _source_id, text in RECORDS:
            _spec, chunks, inserted = repository.persist_record_embeddings(
                core_record_id=record_id, normalized_text=text, encoder=encoder
            )
            first_inserted += inserted
            expected_chunks += len(chunks)
        connection.commit()

        repeat_encoder = LocalE5Encoder(encoder.model_path)
        assert repeat_encoder.build_spec() == spec
        rerun_inserted = 0
        for record_id, _source_id, text in RECORDS:
            _spec, _chunks, inserted = repository.persist_record_embeddings(
                core_record_id=record_id, normalized_text=text, encoder=repeat_encoder
            )
            rerun_inserted += inserted
        connection.commit()

        assert first_inserted == expected_chunks
        assert rerun_inserted == 0
        assert scalar(
            connection,
            "SELECT COUNT(*) FROM public.embedding_specs WHERE embedding_spec_id = %s",
            (spec.embedding_spec_id,),
        ) == 1
        assert scalar(
            connection,
            "SELECT COUNT(*) FROM public.core_record_embeddings WHERE embedding_spec_id = %s",
            (spec.embedding_spec_id,),
        ) == expected_chunks
        assert scalar(
            connection,
            "SELECT bool_and(vector_dims(embedding) = 384) FROM public.core_record_embeddings WHERE embedding_spec_id = %s",
            (spec.embedding_spec_id,),
        )
        assert scalar(
            connection,
            """
            SELECT bool_and(token_start = chunk_index * (s.chunk_size_tokens - s.overlap_tokens)
                            AND token_end > token_start
                            AND token_end <= token_start + s.chunk_size_tokens)
            FROM public.core_record_embeddings e
            JOIN public.embedding_specs s USING (embedding_spec_id)
            WHERE e.embedding_spec_id = %s
            """,
            (spec.embedding_spec_id,),
        )
        assert scalar(
            connection,
            """
            SELECT bool_and(e.normalized_text_sha256 = encode(digest(convert_to(r.content ->> 'normalized_text', 'UTF8'), 'sha256'), 'hex'))
            FROM public.core_record_embeddings e
            JOIN public.core_records r ON r.id = e.core_record_id
            WHERE e.embedding_spec_id = %s
            """,
            (spec.embedding_spec_id,),
        )

        window_chunks = encoder.chunk_text(RECORDS[2][2])
        assert len(window_chunks) > 1
        assert window_chunks == encoder.chunk_text(RECORDS[2][2])

        query = encoder.encode_query("Which text is about walking outside beside a river?")
        query_repeat = repeat_encoder.encode_query(
            "Which text is about walking outside beside a river?"
        )
        assert query.dtype == np.float32
        assert np.array_equal(query, query_repeat)
        assert np.allclose(query, query_repeat, rtol=0.0, atol=1e-6)
        rows_sql = """
            SELECT r.source_id, 1 - (e.embedding <=> %s::vector) AS score
            FROM public.core_record_embeddings e
            JOIN public.core_records r ON r.id = e.core_record_id
            WHERE e.embedding_spec_id = %s AND r.source_id IN ('walking', 'control')
            ORDER BY score DESC
        """
        with connection.cursor() as cursor:
            cursor.execute(rows_sql, (vector_literal(query), spec.embedding_spec_id))
            scores = dict(cursor.fetchall())
        assert scores["walking"] > scores["control"]

        record_id = RECORDS[0][0]
        text_hash = normalized_text_sha256(RECORDS[0][2])
        require_rejected(
            connection,
            "INSERT INTO public.core_record_embeddings VALUES (%s, %s, 1, 192, 193, %s, '[0.1,0.2]'::vector)",
            (record_id, spec.embedding_spec_id, text_hash),
            "wrong vector dimension",
        )
        require_rejected(
            connection,
            "INSERT INTO public.core_record_embeddings VALUES (%s, %s, 98, 0, 1, %s, %s::vector)",
            (record_id, spec.embedding_spec_id, "a" * 64, vector_literal(query)),
            "wrong normalized text hash",
        )
        require_rejected(
            connection,
            "INSERT INTO public.core_record_embeddings VALUES (%s, %s, 97, 1, 2, %s, %s::vector)",
            (record_id, spec.embedding_spec_id, text_hash, vector_literal(query)),
            "invalid chunk offset",
        )
        require_rejected(
            connection,
            "UPDATE public.embedding_specs SET model_id = 'changed' WHERE embedding_spec_id = %s",
            (spec.embedding_spec_id,),
            "embedding spec mutation",
        )
        try:
            repository.persist_spec(
                replace(spec, overlap_tokens=spec.chunk_size_tokens)
            )
            connection.rollback()
        except psycopg2.Error:
            connection.rollback()
        else:
            raise AssertionError("V3 accepted overlap equal to chunk size")

        print(f"MODEL_ID={spec.model_id}")
        print(f"MODEL_REVISION={spec.model_revision}")
        print(f"MODEL_ARTIFACT_MANIFEST_SHA256={spec.model_artifact_manifest_sha256}")
        print(f"EMBEDDING_SPEC_ID={spec.embedding_spec_id}")
        print(f"DIMENSION={spec.dimension}")
        print(f"CHUNKS={expected_chunks}")
        print(f"RERUN_INSERTED={rerun_inserted}")
        print(f"VECTOR_PROOF=walking:{scores['walking']:.8f};control:{scores['control']:.8f}")
        print("SYNTHETIC_DB_PROOF=PASS")
        return 0
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main())
