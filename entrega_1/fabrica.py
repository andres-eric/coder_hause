from typing import Optional

from base import BaseCliente
from cliente_anthropic import AnthropicClient
from cliente_ollama import OllamaClient
from esquema import ConfiguracionLLM
from cliente_openIA import OpenAIClient


class Fabrica:
    """Crea instancias de clientes LLM según el tipo."""

    def crear(self, proveedor: str, config: Optional[ConfiguracionLLM] = None) -> BaseCliente:
        if proveedor == "openai":
            return OpenAIClient(config)
        elif proveedor in ("anthropic", "claude"):
            return AnthropicClient(config)
        elif proveedor == "ollama":
            return OllamaClient(config)
        else:
            raise ValueError(f"Proveedor desconocido: {proveedor}")
