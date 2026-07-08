import sys
import os
# Adiciona o diretório pai (raiz do projeto) ao sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser.daylio_parser import DaylioParser
from src.core.db_connection import DBConnection
from src.core.db_persister import DBPersister

def ingest_daylio(csv_path: str) -> bool:
    parser = DaylioParser()
    records = parser.parse(csv_path)

    if not records:
        print("Nenhum registro encontrado no CSV.")
        return False

    print(f"Parseou {len(records)} registros. Conectando aos bancos...")

    with DBConnection() as db:
        persister = DBPersister(db)
        success = persister.persist(records)

    if success:
        print(f"✔ {len(records)} registros processados.")
    else:
        print("✘ Falha na persistência. Nenhum registro foi salvo (rollback).")

    return success

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", help="Caminho para o arquivo CSV do Daylio")
    args = parser.parse_args()
    ingest_daylio(args.csv)