from collections.abc import AsyncIterator

from anthropic import AsyncAnthropic

from base import BaseCliente
from config import settings
from esquema import ChatMensaje, ConfiguracionLLM, RespuestaModelo


class AnthropicClient(BaseCliente):
    """Cliente para los modelos Claude de Anthropic."""

    def __init__(self, config: ConfiguracionLLM | None = None):
        if config is None:
            # temperature se guarda por compatibilidad con el esquema,
            # pero no se envía: los modelos Claude actuales la rechazan.
            config = ConfiguracionLLM(model=settings.anthropic_model, temperature=1.0, max_tokens=1000)
        super().__init__(config)

        # Si ANTHROPIC_API_KEY está en el .env se usa esa llave;
        # si no, el SDK busca credenciales por su cuenta (p. ej. `ant auth login`).
        if settings.anthropic_api_key:
            self.cliente = AsyncAnthropic(api_key=settings.anthropic_api_key.get_secret_value())
        else:
            self.cliente = AsyncAnthropic()

    @staticmethod
    def _separar_system(mensajes: list[ChatMensaje]) -> tuple[str | None, list[dict]]:
        """Anthropic recibe las instrucciones 'system' aparte, no dentro de la lista."""
        system = "\n\n".join(m.content for m in mensajes if m.role == "system") or None
        resto = [m.model_dump() for m in mensajes if m.role != "system"]
        return system, resto

    def _argumentos(self, mensajes: list[ChatMensaje], params: ConfiguracionLLM) -> dict:
        system, resto = self._separar_system(mensajes)
        args = {"model": params.model, "max_tokens": params.max_tokens, "messages": resto}
        if system:
            args["system"] = system
        return args

    async def chat(self, mensajes: list[ChatMensaje]) -> RespuestaModelo:
        respuesta = await self.cliente.messages.create(**self._argumentos(mensajes, self.config))

        if respuesta.stop_reason == "refusal":
            raise RuntimeError("Claude declinó responder esta solicitud.")

        # La respuesta llega en bloques; nos quedamos solo con los de texto
        texto = "".join(b.text for b in respuesta.content if b.type == "text")
        return RespuestaModelo(
            content=texto,
            model=respuesta.model,
            proveedor="anthropic",
            prompt_tokens=respuesta.usage.input_tokens,
            completion_tokens=respuesta.usage.output_tokens,
        )

    async def stream(
        self, messages: list[ChatMensaje], params: ConfiguracionLLM | None = None
    ) -> AsyncIterator[str]:
        params = params or self.config
        async with self.cliente.messages.stream(**self._argumentos(messages, params)) as flujo:
            async for trozo in flujo.text_stream:
                yield trozo
