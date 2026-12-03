"""
Script de ingestão V4 dos Diários OCR (iDailyDiary).

Uso:
python -m src.ingest_idailydiary raw/idailydiary
"""
from __future__ import annotations

import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.db_connection import DBConnection
from src.core.db_persister import DBPersister
from src.parser.idailydiary_parser import IDailyDiaryParser
from src.parser.source_adapters import v4_persist_request

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main(raw_path: str) -> None:
    logger.info("Iniciando ingestão V4 do iDailyDiary a partir de: %s", raw_path)
    parser = IDailyDiaryParser()
    adapted = parser.build_v4_records(
        raw_path, ingestion_timestamp=datetime.now(timezone.utc)
    )
    if not adapted:
        logger.warning("Nenhum registro extraído do iDailyDiary. Abortando.")
        return

    logger.info("Total de registros V4 extraídos do iDailyDiary: %d", len(adapted))
    try:
        with DBConnection() as db:
            persister = DBPersister(db)
            success = persister.persist_v4(
                [v4_persist_request(record) for record in adapted]
            )
        if success:
            logger.info("Ingestão do iDailyDiary concluída com sucesso.")
        else:
            logger.error("Falha na persistência V4 do iDailyDiary.")
            sys.exit(1)
    except Exception:
        logger.exception("Erro fatal durante a ingestão do iDailyDiary.")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python -m src.ingest_idailydiary <caminho_para_raw_idailydiary>")
        sys.exit(1)
    main(sys.argv[1])
