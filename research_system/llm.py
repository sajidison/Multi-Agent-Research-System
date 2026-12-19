from langchain_ollama import ChatOllama
from .config import get_settings


def get_llm() -> ChatOllama:
    settings = get_settings()
    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=settings.llm_temperature,
    )


def response_text(response: object) -> str:
    content = getattr(response, "content", response)
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        return "\\n".join(
            item.get("text", str(item)) if isinstance(item, dict) else str(item)
            for item in content
        ).strip()
    return str(content).strip()
