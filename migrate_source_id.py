import psycopg2
import os

def migrate():
    conn = psycopg2.connect(
        dbname="alc_core",
        user="alc_admin",
        password=os.getenv("POSTGRES_PASSWORD", "14725852"),
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()

    # Verifica se a coluna source_id existe
    cur.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name='core_records' AND column_name='source_id'
    """)
    if cur.fetchone() is None:
        print("Adicionando coluna source_id...")
        cur.execute("ALTER TABLE core_records ADD COLUMN source_id TEXT;")
        print("Coluna source_id adicionada.")
    else:
        print("Coluna source_id já existe.")

    # Verifica se a constraint UNIQUE já existe
    cur.execute("""
        SELECT constraint_name
        FROM information_schema.constraint_column_usage
        WHERE table_name='core_records' AND column_name='source_id'
    """)
    if cur.fetchone() is None:
        print("Adicionando constraint UNIQUE em source_id...")
        cur.execute("ALTER TABLE core_records ADD CONSTRAINT unique_source_id UNIQUE (source_id);")
        print("Constraint UNIQUE adicionada.")
    else:
        print("Constraint UNIQUE já existe.")

    conn.commit()
    cur.close()
    conn.close()
    print("Migração concluída com sucesso!")

if __name__ == "__main__":
    migrate()