import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser.chatgpt_parser import ChatGPTParser
from src.core.db_connection import DBConnection
from src.core.db_persister import DBPersister
from src.parser.source_adapters import v4_persist_request

def ingest_chatgpt(zip_path: str) -> bool:
    parser = ChatGPTParser()
    from datetime import datetime, timezone

    adapted = parser.build_v4_records(
        zip_path, ingestion_timestamp=datetime.now(timezone.utc)
    )

    if not adapted:
        print("Nenhum registro encontrado no ZIP.")
        return False

    print(f"Parseou {len(adapted)} mensagens V4. Conectando aos bancos...")

    with DBConnection() as db:
        persister = DBPersister(db)
        success = persister.persist_v4(
            [v4_persist_request(record) for record in adapted]
        )

    if success:
        print(f"✔ {len(adapted)} mensagens V4 processadas.")
    else:
        print("✘ Falha na persistência. Rollback realizado.")

    return success

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("zip", help="Caminho para o arquivo ZIP do ChatGPT")
    args = parser.parse_args()
    ingest_chatgpt(args.zip)
