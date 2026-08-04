# src/core/model_provider.py
import os
from openai import OpenAI
from typing import Optional

class BaseLLMProvider:
    def complete(self, prompt: str, system_prompt: str = "", response_format: str = "text") -> str:
        raise NotImplementedError

class CloudLLMProvider(BaseLLMProvider):
    """
    Provedor LLM via API Cloud (Plano Misto - ROADMAP.md).
    Compatível com OpenAI, OpenRouter, Groq, etc.
    """
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = base_url or os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
        self.model = os.getenv("LLM_MODEL", model)
        
        if not self.api_key:
            raise ValueError("LLM_API_KEY não configurada. Defina a variável de ambiente.")
            
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def complete(self, prompt: str, system_prompt: str = "", response_format: str = "text") -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.0, # Zero para extração determinística (Blueprint §5.2)
        }
        if response_format == "json":
            kwargs["response_format"] = {"type": "json_object"}
            
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content

# (Linhas do singleton removidas)