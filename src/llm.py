"""The only file that knows which model is used."""
import config


def get_model(provider: str | None = None):
    """Return a chat model, or None for the rule based baseline."""
    provider = provider or config.PROVIDER
    if provider == "rules":
        return None
    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model=config.OLLAMA_MODEL, temperature=0)
    if provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=config.GROQ_MODEL, temperature=0)
    raise ValueError(f"Unknown provider '{provider}'. Use rules, ollama or groq.")
