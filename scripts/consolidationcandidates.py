from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

import psycopg2
from dotenv import load_dotenv


def get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Variavel obrigatoria ausente: {name}")
    return value


def get_conn():
    return psycopg2.connect(
        host=get_env("POSTGRES_HOST", "localhost"),
        port=get_env("POSTGRES_PORT", "5432"),
        dbname=get_env("POSTGRES_DB"),
        user=get_env("POSTGRES_USER"),
        password=get_env("POSTGRES_PASSWORD"),
    )


def normalize_text(text: str | None) -> str:
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def similarity(a: str | None, b: str | None) -> float:
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()


def main():
    load_dotenv()

    snapshot_dir = Path("snapshot")
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, source, source_id, title, content, timestamp
                FROM corerecords
                ORDER BY timestamp NULLS LAST, id;
                """
            )
            rows = cur.fetchall()

    records = [
        {
            "id": row[0],
            "source": row[1],
            "source_id": row[2],
            "title": row[3] or "",
            "content": row[4] or "",
            "timestamp": row[5].isoformat() if row[5] else None,
        }
        for row in rows
    ]

    candidates = []

    for i in range(len(records)):
        a = records[i]

        for j in range(i + 1, len(records)):
            b = records[j]

            if a["source"] == b["source"]:
                continue

            title_score = similarity(a["title"], b["title"])
            content_score = similarity(a["content"][:500], b["content"][:500])

            confidence = max(title_score, content_score)

            if title_score >= 0.92 or content_score >= 0.95:
                candidates.append(
                    {
                        "record_a": a["id"],
                        "record_b": b["id"],
                        "source_a": a["source"],
                        "source_b": b["source"],
                        "source_id_a": a["source_id"],
                        "source_id_b": b["source_id"],
                        "title_score": round(title_score, 4),
                        "content_score": round(content_score, 4),
                        "confidence": round(confidence, 4),
                        "decision": "candidate_only",
                    }
                )

    generated_at = datetime.now(timezone.utc)
    output_path = snapshot_dir / f"consolidation_candidates_{generated_at.strftime('%Y%m%d_%H%M%S')}.json"
    output_path.write_text(json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"OK candidatos salvos em {output_path}")
    print(f"OK total de candidatos: {len(candidates)}")


if __name__ == "__main__":
    main()
