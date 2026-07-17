from neo4j import GraphDatabase
import os

class ConsolidationEngine:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def consolidate_entities(self):
        """
        Encontra entidades duplicadas (mesmo nome e tipo) e as funde 
        em um único nó canônico usando APOC.
        """
        query = """
        MATCH (e:Entity)
        // Agrupa por nome (minúsculo) e tipo
        WITH toLower(e.name) as norm_name, e.type as ent_type, collect(e) as nodes
        WHERE size(nodes) > 1
        
        // Seleciona o primeiro nó do grupo como o canônico (aquele que vai sobreviver)
        WITH nodes[0] as canonical, nodes[1..] as duplicates, ent_type, norm_name
        
        UNWIND duplicates as dup
        // Usa APOC para fundir o nó duplicado no canônico
        // mergeRels: true -> move todas as relações do duplicado para o canônico
        // properties: 'discard' -> mantém apenas as propriedades do nó canônico
        CALL apoc.refactor.mergeNodes([canonical, dup], {properties: 'discard', mergeRels: true}) YIELD node
        
        RETURN count(dup) as merged_count
        """
        
        with self.driver.session() as session:
            result = session.run(query)
            record = result.single()
            if record and record['merged_count'] > 0:
                print(f"✅ {record['merged_count']} entidades duplicadas foram fundidas em nós canônicos.")
            else:
                print("✅ Nenhuma entidade duplicada encontrada. O grafo já está consolidado.")

if __name__ == "__main__":
    # Carrega credenciais (padrão do seu docker-compose)
    uri = "bolt://localhost:7687"
    user = "neo4j"
    password = os.getenv("NEO4J_PASSWORD", "alc_local_dev")
    
    print("Iniciando Motor de Consolidação...")
    engine = ConsolidationEngine(uri, user, password)
    try:
        engine.consolidate_entities()
    finally:
        engine.close()