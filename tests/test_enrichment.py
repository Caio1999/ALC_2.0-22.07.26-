# tests/test_enrichment.py
import pytest
from unittest.mock import MagicMock, patch
from src.core.enrichment import EnrichmentEngine
import json

@pytest.fixture
def engine():
    # Cria um provider e uma sessão Neo4j falsos (mocks)
    mock_provider = MagicMock()
    mock_session = MagicMock()
    mock_tx = MagicMock()
    mock_session.begin_transaction.return_value = mock_tx
    
    return EnrichmentEngine(mock_provider, mock_session), mock_provider, mock_tx

def test_process_record_success(engine):
    eng, mock_provider, mock_tx = engine
    
    # Simula a resposta da API LLM com uma entidade boa e uma ruim (confidence < 0.5)
    mock_response = {
        "entities": [
            {"name": "Caio", "type": "PERSON", "is_inference": False, "confidence": 0.9, "evidence_text": "eu"},
            {"name": "Coisa Ruim", "type": "CONCEPT", "is_inference": True, "confidence": 0.3, "evidence_text": "lixo"}
        ],
        "relations": []
    }
    mock_provider.complete.return_value = json.dumps(mock_response)
    
    # Executa
    result = eng.process_record("rec-123", "texto de teste")
    
    # Afirmações
    assert result == True
    mock_tx.commit.assert_called_once()
    mock_tx.rollback.assert_not_called()
    
    # Deve ter rodado a query do Neo4j apenas 1 vez (ignorou a entidade com 0.3)
    assert mock_tx.run.call_count == 1

def test_process_record_neo4j_failure(engine):
    eng, mock_provider, mock_tx = engine
    
    # Simula uma resposta válida do LLM
    mock_provider.complete.return_value = json.dumps({
        "entities": [{"name": "Caio", "type": "PERSON", "is_inference": False, "confidence": 0.9, "evidence_text": "eu"}],
        "relations": []
    })
    
    # Força o Neo4j a lançar um erro ao tentar rodar a query
    mock_tx.run.side_effect = Exception("Neo4j Connection Lost")
    
    # Executa
    result = eng.process_record("rec-123", "texto de teste")
    
    # Afirmações
    assert result == False
    # O rollback DEVE ser chamado em caso de falha (PARSER_SPEC §19)
    mock_tx.rollback.assert_called_once()
    mock_tx.commit.assert_not_called()