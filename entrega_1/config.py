from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Ruta absoluta al .env, para que funcione sin importar desde qué carpeta se ejecute
ENV_FILE = Path(__file__).parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    # Ollama expone una API compatible con OpenAI en el puerto 11434
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "qwen2.5:latest"

    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6-luna"

    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-haiku-5-5"


settings = Settings()
