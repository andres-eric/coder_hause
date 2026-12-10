# Primera entrega: cliente multi-proveedor de LLM

Programa en Python que envía mensajes a un modelo de lenguaje y muestra la respuesta, completa o en streaming. El mismo código funciona con tres proveedores:

| Proveedor | Dónde corre | ¿Necesita llave? | Costo |
|---|---|---|---|
| **Ollama** | En tu computador | No | Gratis |
| **OpenAI** | En la nube | Sí (`OPENAI_API_KEY`) | Pago por uso |
| **Anthropic (Claude)** | En la nube | Sí (`ANTHROPIC_API_KEY`) | Pago por uso |

## Estructura

```
entrega_1/
├── main.py               # Punto de entrada: elige proveedor, arma mensajes y muestra la respuesta
├── fabrica.py            # Crea el cliente según el nombre del proveedor
├── base.py               # Clase abstracta BaseCliente: todo cliente debe tener chat() y stream()
├── cliente_ollama.py     # Cliente para Ollama (local)
├── cliente_openIA.py     # Cliente para OpenAI
├── cliente_anthropic.py  # Cliente para Claude (Anthropic)
├── esquema.py            # Modelos Pydantic: ChatMensaje, ConfiguracionLLM, RespuestaModelo
├── config.py             # Lee la configuración del archivo .env
├── requirements.txt      # Dependencias
└── .env.example          # Plantilla de variables de entorno
```

## Instalación

1. Instala Python 3.10 o superior.
2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Copia la plantilla de configuración y complétala:
   ```bash
   cp .env.example .env
   ```
   Para usar solo Ollama no necesitas poner ninguna llave.

> ⚠️ **Nunca subas el archivo `.env` al repositorio.** Ya está excluido en `.gitignore`.

### Si vas a usar Ollama

1. Instala Ollama desde [ollama.com](https://ollama.com).
2. Descarga un modelo:
   ```bash
   ollama pull qwen2.5
   ```
3. Comprueba que Ollama esté corriendo (normalmente arranca solo):
   ```bash
   ollama list
   ```

## Uso

Ejecuta el programa:

```bash
python main.py
```

Salida de ejemplo, en modo streaming:

```
==================================================
Probando (stream): OllamaClient (qwen2.5:latest)
==================================================
Respuesta: La entropía es un concepto fundamental en la física...
```

### Cambiar de proveedor

En `main.py`, cambia el texto que recibe la fábrica:

```python
cliente = Fabrica().crear("ollama")     # Ollama (local, gratis)
cliente = Fabrica().crear("openai")     # OpenAI
cliente = Fabrica().crear("claude")     # Anthropic (también acepta "anthropic")
```

### Cambiar la pregunta

En `main.py`, edita la lista `mensajes`:

```python
mensajes = [
    ChatMensaje(role="system", content="Eres un asistente útil que responde en español."),
    ChatMensaje(role="user", content="¿Qué es la entropía?"),
]
```

- `system`: instrucciones de comportamiento para el modelo.
- `user`: la pregunta.

### Respuesta completa o en streaming

```python
await proveedor_stream(cliente, mensajes)  # el texto aparece a medida que se genera
await proveedor(cliente, mensajes)         # la respuesta llega de una vez, con conteo de tokens
```

### Cambiar de modelo

Sin tocar el código, agrega la variable al `.env`:

```
OLLAMA_MODEL=llama3.1:latest
OPENAI_MODEL=gpt-4o-mini
ANTHROPIC_MODEL=claude-haiku-5-5
```

O pásale una configuración a la fábrica desde `main.py`:

```python
from esquema import ConfiguracionLLM

config = ConfiguracionLLM(model="gemma3:12b", temperature=0.7, max_tokens=500)
cliente = Fabrica().crear("ollama", config)
```

## Flujo del programa

```
main.py ──► fabrica.py ──► cliente_*.py ──► API del proveedor
   ▲                          │ hereda de base.py         │
   │                          │ lee config.py             │
   └──── respuesta (completa o en trozos) ◄───────────────┘
```

1. `main.py` carga el `.env` y le pide un cliente a la fábrica.
2. La fábrica crea el cliente del proveedor elegido.
3. El cliente se configura con `config.py`: URL, modelo y llave.
4. `main.py` arma los mensajes con `ChatMensaje`, que valida los roles.
5. Se llama a `chat()` o a `stream()` y se imprime la respuesta.

## Diferencias entre proveedores

- **Ollama** usa el mismo protocolo que OpenAI, así que su cliente es el de OpenAI apuntando a `http://localhost:11434/v1`.
- **Anthropic** recibe las instrucciones `system` aparte de los mensajes. El cliente las separa automáticamente con `_separar_system()`. Tampoco acepta `temperature` en los modelos actuales, así que ese valor no se envía.

## Errores comunes

| Error | Causa | Solución |
|---|---|---|
| `No module named 'openai'` (o `anthropic`) | Faltan dependencias | `pip install -r requirements.txt` |
| `Error code: 429 - no credits` | La cuenta de OpenAI no tiene saldo | Recargar créditos o usar Ollama |
| `Connection error` con Ollama | Ollama no está corriendo | Abrir Ollama o ejecutar `ollama serve` |
| `model not found` | El modelo no está descargado | `ollama pull <modelo>` |
| `Missing credentials` / `401` | Falta la llave en el `.env` | Agregar `OPENAI_API_KEY` o `ANTHROPIC_API_KEY` |
