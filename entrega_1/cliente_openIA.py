from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from base import BaseCliente
from esquema import ChatMensaje, ConfiguracionLLM, RespuestaModelo


class OpenAIClient(BaseCliente):
    def __init__(self, config: ConfiguracionLLM | None = None):
        if config is None:
            config = ConfiguracionLLM(model="gpt-4o-mini", temperature=0.7, max_tokens=500)
        super().__init__(config)
        # Lee OPENAI_API_KEY de las variables de entorno (cargadas desde .env)
        self.cliente = AsyncOpenAI()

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
            proveedor="openai",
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


        
