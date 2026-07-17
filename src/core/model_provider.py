import os
import json
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod

class BaseLLMProvider(ABC):
    """Interface abstrata para provedores de LLM (Plano Misto)."""
    
    @abstractmethod
    def extract_entities_and_relations(self, text: str) -> List[Dict[str, Any]]:
        """Recebe um texto, devolve JSON com entidades e relações extraídas."""
        pass

class CloudLLMProvider(BaseLLMProvider):
    """Implementação usando uma API Cloud (ex: Groq, OpenAI)."""
    
    def __init__(self):
        # Aqui no futuro carregamos a API Key do .env
        # self.api_key = os.getenv("LLM_API_KEY")
        pass

    def extract_entities_and_relations(self, text: str) -> List[Dict[str, Any]]:
        # Placeholder por enquanto. Na Fase 3, aqui entra a chamada HTTP.
        raise NotImplementedError("Ainda não implementado. Aguardando Fase 3.")

# Instância singleton para usar no projeto
# (Mudaremos isso para injeção de dependência depois, se necessário)
model_provider = CloudLLMProvider()