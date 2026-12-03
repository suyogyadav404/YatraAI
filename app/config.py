import os
from functools import lru_cache
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, SecretStr

load_dotenv()


class Settings(BaseModel):
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    llm_model: str = os.getenv("LLM_MODEL") or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    http_timeout: float = 12.0


@lru_cache
def get_settings() -> Settings:
    return Settings()


def make_llm(temperature: float = 0.3) -> ChatOpenAI:
    settings = get_settings()
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY environment variable is missing.")
    return ChatOpenAI(
        api_key=SecretStr(settings.groq_api_key),
        base_url=settings.llm_base_url,
        model=settings.llm_model,
        temperature=temperature,
    )