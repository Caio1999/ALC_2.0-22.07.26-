# scripts/test_phase3_integration.py
import sys
import os
import logging
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env na raiz do projeto
load_dotenv()

# Adiciona a raiz do projeto ao path para importar o src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.model_provider import CloudLLMProvider
from src.core.enrichment import EnrichmentEngine
from neo4j import GraphDatabase

# Configura logs para vermos o que está acontecendo
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    logging.info("--- Iniciando Teste de Integração da Fase 3 ---")
    
    # 1. Inicializa o Provider (Lê variáveis LLM_API_KEY, LLM_BASE_URL, LLM_MODEL do .env)
    try:
        provider = CloudLLMProvider()
        logging.info(f"Provider inicializado: Modelo={provider.model}")
    except Exception as e:
        logging.error(f"Falha ao inicializar provider: {e}")
        return

    # 2. Conecta ao Neo4j Local (usando as variáveis do seu .env)
    NEO4J_URI = "bolt://localhost:7687"
    NEO4J_USER = "neo4j"
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "alc_local_dev") 
    
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        session = driver.session()
        logging.info("Conectado ao Neo4j com sucesso.")
    except Exception as e:
        logging.error(f"Falha ao conectar no Neo4j: {e}")
        return

    # 3. Texto de exemplo (simulando um CoreRecord do Daylio ou ChatGPT)
    texto_teste = """
    Hoje terminei a implementação do Motor de Consolidação usando APOC no Neo4j. 
    Senti muita ansiedade no início, mas depois de rodar as 29 mil fusões com sucesso, 
    o alívio foi enorme. O projeto ALC 2.0 está finalmente estável.
    """
    record_id_teste = "test-integration-001"

    # 4. Executa a Engine
    engine = EnrichmentEngine(provider, session)
    logging.info(f"Processando registro {record_id_teste}...")
    
    sucesso = engine.process_record(record_id_teste, texto_teste)
    
    if sucesso:
        logging.info("✅ Sucesso! Verifique seu Neo4j com a query:")
        logging.info('MATCH (e:Entity {provenance: "test-integration-001"}) RETURN e')
    else:
        logging.error("❌ Falha no processamento. Verifique os logs acima.")

    # 5. Limpeza
    session.close()
    driver.close()

if __name__ == "__main__":
    main()