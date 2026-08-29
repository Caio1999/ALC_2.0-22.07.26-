import sys
import os
# Adiciona o diretório pai (raiz do projeto) ao sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser.daylio_parser import DaylioParser
from src.core.db_connection import DBConnection
from src.core.db_persister import DBPersister
from src.parser.source_adapters import v4_persist_request

def ingest_daylio(csv_path: str) -> bool:
    parser = DaylioParser()
    from datetime import datetime, timezone

    adapted = parser.build_v4_records(
        csv_path, ingestion_timestamp=datetime.now(timezone.utc)
    )

    if not adapted:
        print("Nenhum registro encontrado no CSV.")
        return False

    print(f"Parseou {len(adapted)} registros V4. Conectando aos bancos...")

    with DBConnection() as db:
        persister = DBPersister(db)
        success = persister.persist_v4(
            [v4_persist_request(record) for record in adapted]
        )

    if success:
        print(f"✔ {len(adapted)} registros V4 processados.")
    else:
        print("✘ Falha na persistência. Nenhum registro foi salvo (rollback).")

    return success

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", help="Caminho para o arquivo CSV do Daylio")
    args = parser.parse_args()
    ingest_daylio(args.csv)
