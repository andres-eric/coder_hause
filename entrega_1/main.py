import asyncio

from dotenv import load_dotenv

from base import BaseCliente
from esquema import ChatMensaje, RespuestaModelo
from fabrica import Fabrica


async def proveedor(cliente: BaseCliente, mensajes: list[ChatMensaje]) -> RespuestaModelo | None:
    nombre_proveedor = cliente.__class__.__name__

    print(f"\n{'=' * 50}")
    print(f"Probando: {nombre_proveedor} ({cliente.config.model})")
    print(f"{'=' * 50}")

    try:
        respuesta = await cliente.chat(mensajes)
    except Exception as e:
        print(f"Error con {nombre_proveedor}: {e}")
        return None

    print(f"Respuesta: {respuesta.content}")
    print(f"Tokens -> prompt: {respuesta.prompt_tokens}, completion: {respuesta.completion_tokens}")
    return respuesta



async def proveedor_stream(cliente: BaseCliente, mensajes: list[ChatMensaje]) -> str | None:
    """Muestra la respuesta a medida que el modelo la va generando."""
    nombre_proveedor = cliente.__class__.__name__

    print(f"\n{'=' * 50}")
    print(f"Probando (stream): {nombre_proveedor} ({cliente.config.model})")
    print(f"{'=' * 50}")

    texto = ""
    print("Respuesta: ", end="", flush=True)
    try:
        async for trozo in cliente.stream(mensajes, cliente.config):
            print(trozo, end="", flush=True)  
            texto += trozo
    except Exception as e:
        print(f"\nError con {nombre_proveedor}: {e}")
        return None

    print()  
    return texto


async def main():

    load_dotenv()

   
    cliente = Fabrica().crear("ollama")
    mensajes = [
        ChatMensaje(role="system", content="Eres un asistente útil que responde en español."),
        ChatMensaje(role="user", content="qe es halo"),
    ]

    await proveedor_stream(cliente, mensajes)


if __name__ == "__main__":
    asyncio.run(main())
