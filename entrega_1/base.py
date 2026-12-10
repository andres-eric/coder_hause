from abc import ABC, abstractmethod

from esquema import ChatMensaje, ConfiguracionLLM, RespuestaModelo
from collections.abc import AsyncIterator

class BaseCliente(ABC):
    """Interfaz común para todos los proveedores de LLM."""

    def __init__(self, config: ConfiguracionLLM):
        self.config = config

    @abstractmethod
    async def chat(self, mensajes: list[ChatMensaje]) -> RespuestaModelo:
        """Envía los mensajes al modelo y devuelve una respuesta normalizada."""
        ...

    @abstractmethod
    def stream(
        self, messages: list[ChatMensaje], params: ConfiguracionLLM
    ) -> AsyncIterator[str]:
        """Devuelve la respuesta de a pedacitos (streaming)."""