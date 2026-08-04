#!/usr/bin/env python3
"""
Script Orquestrador da Fase 3: Distribuidor de Carga com Múltiplas Chaves (Groq 70B)
"""

import sys
import os
import logging
import time
import json
import threading
from pathlib import Path
from typing import List, Set

ROOT_DIR = Path(__file__).parent.parent.absolute()
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from dotenv import load_dotenv
from openai import RateLimitError
import psycopg2
from psycopg2.extras import RealDictCursor
from neo4j import GraphDatabase

from src.core.model_provider import CloudLLMProvider
from src.core.enrichment import EnrichmentEngine

load_dotenv(ROOT_DIR / ".env")

# Configuração de logs limpa
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Variáveis globais para controle de progresso
lock = threading.Lock()
processed_count = 0
total_records = 0

def get_processed_record_ids(neo4j_driver) -> Set[str]:
    processed_ids = set()
    try:
        with neo4j_driver.session() as session:
            result = session.run(
                "MATCH (n:Entity) WHERE n.provenance IS NOT NULL "
                "RETURN collect(DISTINCT n.provenance) AS ids"
            )
            record = result.single()
            if record and record["ids"]:
                processed_ids = set(record["ids"])
                logger.info(f"Encontrados {len(processed_ids)} registros já processados no Neo4j")
    except Exception as e:
        logger.error(f"Erro ao consultar registros no Neo4j: {e}")
        raise
    return processed_ids

def get_pending_records(pg_conn, processed_ids: Set[str]) -> List[dict]:
    pending_records = []
    try:
        with pg_conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, content FROM core_records")
            all_records = cur.fetchall()
            for record in all_records:
                if str(record["id"]) not in processed_ids:
                    pending_records.append(record)
            logger.info(f"Encontrados {len(pending_records)} registros pendentes")
    except Exception as e:
        logger.error(f"Erro ao consultar PostgreSQL: {e}")
        raise
    return pending_records

def extract_text_from_content(content_json: str) -> str:
    try:
        content = json.loads(content_json) if isinstance(content_json, str) else content_json
        return content.get("normalized_text") or content.get("raw_text", "")
    except (json.JSONDecodeError, TypeError):
        return ""

def worker_task(worker_id: int, api_key: str, records: List[dict], neo4j_driver, model: str, base_url: str):
    global processed_count
    
    # Nomeia a thread para aparecer no log
    threading.current_thread().name = f"Worker-{worker_id}"
    
    # Cada worker inicializa seu próprio Provider e Sessão Neo4j
    provider = CloudLLMProvider(api_key=api_key, base_url=base_url, model=model)
    session = neo4j_driver.session()
    engine = EnrichmentEngine(provider, session)
    
    logger.info(f"Iniciando processamento de {len(records)} registros...")
    
    for i, record in enumerate(records):
        record_id = str(record["id"])
        text = extract_text_from_content(record["content"])
        
        if not text:
            continue
            
        max_retries = 3
        for attempt in range(max_retries):
            try:
                sucesso = engine.process_record(record_id, text)
                if sucesso:
                    with lock:
                        processed_count += 1
                        if processed_count % 10 == 0:
                            logger.info(f"🌟 Progresso Global: {processed_count}/{total_records} registros processados")
                break
            except RateLimitError:
                logger.warning(f"Rate limit atingido. Aguardando 60s... (Tentativa {attempt+1})")
                time.sleep(60)
            except Exception as e:
                logger.error(f"Erro inesperado: {e}")
                break
                
        # Controle de tempo rigoroso (21s = 1 req a cada 21s por worker)
        time.sleep(21)
        
    session.close()
    logger.info(f"Worker concluído!")

def main():
    global total_records
    
    # Pega todas as chaves separadas por vírgula no .env
    api_keys_str = os.getenv("LLM_API_KEYS", "")
    api_keys = [k.strip() for k in api_keys_str.split(",") if k.strip()]
    
    if not api_keys:
        logger.error("Nenhuma LLM_API_KEYS encontrada no .env")
        return
        
    model = os.getenv("LLM_MODEL", "llama-3.1-70b-versatile")
    base_url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    
    logger.info("=" * 60)
    logger.info(f"--- Distribuidor de Carga Iniciado ({len(api_keys)} Chaves | Modelo: {model}) ---")
    logger.info("=" * 60)
    
    pg_conn = None
    neo4j_driver = None
    
    try:
        pg_conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=int(os.getenv("POSTGRES_PORT", 5432)),
            database=os.getenv("POSTGRES_DB", "alc_core"),
            user=os.getenv("POSTGRES_USER", "alc_admin"),
            password=os.getenv("POSTGRES_PASSWORD", "alc_local_dev")
        )
        pg_conn.autocommit = True
        
        neo4j_driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "alc_local_dev"))
        )
        
        processed_ids = get_processed_record_ids(neo4j_driver)
        pending_records = get_pending_records(pg_conn, processed_ids)
        
        if not pending_records:
            logger.info("Nenhum registro pendente.")
            return
            
        total_records = len(pending_records)
        
        # Divide os registros igualmente entre o número de chaves (Workers)
        chunk_size = len(pending_records) // len(api_keys)
        chunks = []
        for i in range(len(api_keys)):
            start = i * chunk_size
            end = None if i == len(api_keys) - 1 else start + chunk_size
            chunks.append(pending_records[start:end])
            
        threads = []
        for i, key in enumerate(api_keys):
            if len(chunks[i]) > 0:
                t = threading.Thread(target=worker_task, args=(i+1, key, chunks[i], neo4j_driver, model, base_url))
                threads.append(t)
                t.start()
                
        # Aguarda todas as threads terminarem
        for t in threads:
            t.join()
            
        logger.info("=" * 60)
        logger.info(f"--- PROCESSAMENTO CONCLUÍDO. Total: {processed_count}/{total_records} ---")
        logger.info("=" * 60)
        
    except KeyboardInterrupt:
        logger.warning("\nInterrupção manual pelo usuário (Ctrl+C). O que já foi salvo está seguro no Neo4j!")
    except Exception as e:
        logger.error(f"Erro crítico: {e}")
        raise
    finally:
        if pg_conn: pg_conn.close()
        if neo4j_driver: neo4j_driver.close()

if __name__ == "__main__":
    main()