import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser.chatgpt_parser import ChatGPTParser
from src.core.db_connection import DBConnection
from src.core.db_persister import DBPersister

def ingest_chatgpt(zip_path: str) -> bool:
    parser = ChatGPTParser()
    records = parser.parse(zip_path)

    if not records:
        print("Nenhum registro encontrado no ZIP.")
        return False

    print(f"Parseou {len(records)} mensagens. Conectando aos bancos...")

    with DBConnection() as db:
        persister = DBPersister(db)
        success = persister.persist(records)

    if success:
        print(f"✔ {len(records)} mensagens processadas.")
    else:
        print("✘ Falha na persistência. Rollback realizado.")

    return success

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("zip", help="Caminho para o arquivo ZIP do ChatGPT")
    args = parser.parse_args()
    ingest_chatgpt(args.zip)