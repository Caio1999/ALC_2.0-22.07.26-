from __future__ import annotations

import json
import os
from datetime import datetime, timezone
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


def row_to_dict(row):
    return {
        "source": row[0],
        "count": row[1],
    }


def main():
    load_dotenv()

    snapshot_dir = Path("snapshot")
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    generated_at = datetime.now(timezone.utc)

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM corerecords;")
            total_records = cur.fetchone()[0]

            cur.execute("SELECT COUNT(DISTINCT source_id) FROM corerecords;")
            distinct_source_ids = cur.fetchone()[0]

            cur.execute(
                """
                SELECT source, COUNT(*)
                FROM corerecords
                GROUP BY source
                ORDER BY source;
                """
            )
            by_source = [row_to_dict(row) for row in cur.fetchall()]

            min_timestamp = None
            max_timestamp = None

            try:
                cur.execute(
                    """
                    SELECT MIN(timestamp), MAX(timestamp)
                    FROM corerecords;
                    """
                )
                min_timestamp, max_timestamp = cur.fetchone()
            except Exception:
                conn.rollback()

    payload = {
        "generated_at": generated_at.isoformat(),
        "baseline": {
            "total_records": total_records,
            "distinct_source_ids": distinct_source_ids,
            "by_source": by_source,
            "min_timestamp": min_timestamp.isoformat() if min_timestamp else None,
            "max_timestamp": max_timestamp.isoformat() if max_timestamp else None,
        },
    }

    output_path = snapshot_dir / f"core_baseline_{generated_at.strftime('%Y%m%d_%H%M%S')}.json"
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"OK baseline salvo em {output_path}")


if __name__ == "__main__":
    main()
