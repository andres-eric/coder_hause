from typing import Literal, Optional
from pydantic import BaseModel, Field




class ChatMensaje(BaseModel):

    role: Literal["user", "assistant", "system"]
    content: str= Field(..., description="contenido del mensaje")


class ConfiguracionLLM(BaseModel):
    model: str = Field(..., description="modelo de llm")
    temperature: float = Field(..., description="temperatura del modelo")
    max_tokens: int = Field(..., description="tokens maximos")

    
class RespuestaModelo(BaseModel):
    content: str
    model: str
    proveedor: Literal["openai", "anthropic", "ollama"]
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None

