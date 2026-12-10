from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from base import BaseCliente
from config import settings
from esquema import ChatMensaje, ConfiguracionLLM, RespuestaModelo


class OllamaClient(BaseCliente):
    def __init__(self, config: ConfiguracionLLM | None = None):
        if config is None:
            config = ConfiguracionLLM(model=settings.ollama_model, temperature=0.0, max_tokens=1000)
        super().__init__(config)
        # Ollama usa el mismo protocolo que OpenAI: solo cambia la URL.
        # No necesita llave real, pero el cliente exige un valor.
        self.cliente = AsyncOpenAI(base_url=settings.ollama_base_url, api_key="ollama")

    async def chat(self, mensajes: list[ChatMensaje]) -> RespuestaModelo:
        respuesta = await self.cliente.chat.completions.create(
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            messages=[m.model_dump() for m in mensajes],
        )
        uso = respuesta.usage
        return RespuestaModelo(
            content=respuesta.choices[0].message.content or "",
            model=respuesta.model,
            proveedor="ollama",
            prompt_tokens=uso.prompt_tokens if uso else None,
            completion_tokens=uso.completion_tokens if uso else None,
        )

    async def stream(
        self, messages: list[ChatMensaje], params: ConfiguracionLLM | None = None
    ) -> AsyncIterator[str]:
        params = params or self.config
        respuesta = await self.cliente.chat.completions.create(
            model=params.model,
            temperature=params.temperature,
            max_tokens=params.max_tokens,
            messages=[m.model_dump() for m in messages],
            stream=True,
        )
        async for trozo in respuesta:
            if trozo.choices and trozo.choices[0].delta.content:
                yield trozo.choices[0].delta.content
