# src/core/enrichment.py
import json
import logging
import re
from typing import Dict, List
from .model_provider import CloudLLMProvider

logger = logging.getLogger(__name__)

CANONICAL_ENTITY_TYPES = {"PERSON", "PROJECT", "ORGANIZATION", "TOOL", "HARDWARE_COMPONENT", "CONCEPT", "PLACE", "MEDICATION", "OBJECT"}
CANONICAL_RELATION_TYPES = {"ASSOCIATED_WITH", "PART_OF", "CREATED_BY", "USED_BY", "MENTIONED_IN", "CAUSES", "RELATES_TO", "ASSEMBLED_WITH", "LOCATED_INSIDE", "DRIVEN_BY"}

ENRICHMENT_SYSTEM_PROMPT = """
Você é um motor de extração de conhecimento restrito. Sua tarefa é extrair Entidades e Relações do texto fornecido e retornar EXCLUSIVAMENTE um objeto JSON.

REGRAS ESTABELECIDAS:
1. Tipos de Entidade permitidos (mantém originais, mas apenas estes 9 canônicos de ONTOLOGY.md §2):
   PERSON, PROJECT, ORGANIZATION, TOOL, HARDWARE_COMPONENT, CONCEPT, PLACE, MEDICATION, OBJECT

2. Tipos de Relação permitidos (mantém originais, mas apenas estes 10 canônicos de ONTOLOGY.md §4):
   Gerais: ASSOCIATED_WITH, PART_OF, CREATED_BY, USED_BY, MENTIONED_IN, CAUSES, RELATES_TO
   Físico-espaciais: ASSEMBLED_WITH, LOCATED_INSIDE, DRIVEN_BY
3. Para cada item, classifique `is_inference` (true para deduzido, false para literal/observação) e forneça `evidence_text` (o trecho exato do texto original que justifica a extração). O valor de `confidence` deve ser entre 0.0 e 1.0.

FORMATO DE SAÍDA (JSON estrito):
{
  "entities": [
    {"name": "string", "type": "string (da lista)", "is_inference": boolean, "confidence": float, "evidence_text": "string"}
  ],
  "relations": [
    {"source_name": "string (deve corresponder a um name de entidade extraída)", "target_name": "string", "type": "string (da lista)", "is_inference": boolean, "confidence": float, "evidence_text": "string"}
  ]
}
"""

class EnrichmentEngine:
    def __init__(self, provider: CloudLLMProvider, neo4j_session):
        self.provider = provider
        self.db = neo4j_session

    def process_record(self, record_id: str, text: str) -> bool:
        try:
            raw_response = self.provider.complete(
                prompt=f"TEXTO A PROCESSAR:\n{text}",
                system_prompt=ENRICHMENT_SYSTEM_PROMPT,
                response_format="json"
            )
            data = json.loads(raw_response)
            self._persist_to_neo4j(record_id, data.get("entities", []), data.get("relations", []))
            return True
        except json.JSONDecodeError:
            logger.error(f"Falha ao decodificar JSON para o registro {record_id}")
            return False
        except Exception as e:
            logger.error(f"Erro no enriquecimento do registro {record_id}: {e}")
            return False

    def _persist_to_neo4j(self, record_id: str, entities: List[Dict], relations: List[Dict]):
        # Inicia transação explícita no Neo4j para garantir rollback em caso de erro (PARSER_SPEC §19)
        tx = self.db.begin_transaction()
        
        try:
            # 1. Persistir Entidades (MERGE por name + type para evitar duplicação - Blueprint §5.3)
            for ent in entities:
                confidence = float(ent.get('confidence', 0.0))
                
                # REGRA DURA: < 0.5 não permitido para entidades críticas (PARSER_SPECIFICATION.md §13)
                if confidence < 0.5:
                    logger.warning(f"Entidade '{ent.get('name')}' descartada por confidence < 0.5")
                    continue

                query_entity = """
                MERGE (e:Entity {name: $name, type: $type})
                ON CREATE SET 
                    e.id = randomUUID(),
                    e.confidence = $confidence,
                    e.is_inference = $is_inference,
                    e.evidence_text = $evidence_text,
                    e.provenance = $record_id
                ON MATCH SET
                    e.confidence = CASE WHEN $confidence > e.confidence THEN $confidence ELSE e.confidence END
                """
                tx.run(query_entity, 
                    name=ent['name'], 
                    type=ent['type'], 
                    confidence=confidence, 
                    is_inference=ent.get('is_inference', True), 
                    evidence_text=ent.get('evidence_text', ''),
                    record_id=record_id
                )

            # 2. Persistir Relações (Sanitizando o tipo para evitar injeção no Cypher)
            for rel in relations:
                confidence = float(rel.get('confidence', 0.0))
                
                # REGRA DURA: < 0.5 não permitido
                if confidence < 0.5:
                    logger.warning(f"Relação '{rel.get('type')}' descartada por confidence < 0.5")
                    continue

                raw_type = rel['type'].upper().strip()
                # Sanitiza: permite apenas letras maiúsculas e underscore
                safe_rel_type = re.sub(r'[^A-Z_]', '', raw_type)
                
                if not safe_rel_type:
                    continue # Pula relações inválidas

                query_relation = f"""
                MATCH (src:Entity {{name: $source_name}})
                MATCH (tgt:Entity {{name: $target_name}})
                MERGE (src)-[r:{safe_rel_type}]->(tgt)
                ON CREATE SET 
                    r.id = randomUUID(),
                    r.confidence = $confidence,
                    r.is_inference = $is_inference,
                    r.evidence_text = $evidence_text,
                    r.provenance = $record_id
                """
                tx.run(query_relation, 
                    source_name=rel['source_name'], 
                    target_name=rel['target_name'],
                    confidence=confidence, 
                    is_inference=rel.get('is_inference', True),
                    evidence_text=rel.get('evidence_text', ''),
                    record_id=record_id
                )
            
            # Se tudo ocorreu bem, commita a transação
            tx.commit()
            
        except Exception as e:
            # Em caso de qualquer erro, faz rollback para manter consistência (PARSER_SPEC §19)
            logger.error(f"Erro ao persistir no Neo4j. Realizando rollback. Detalhe: {e}")
            tx.rollback()
            raise