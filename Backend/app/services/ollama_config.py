import os


def ollama_client_kwargs(**extra) -> dict:
    """Opciones del cliente HTTP de Ollama para ChatOllama(client_kwargs=...).

    En la nube, Ollama está detrás de Cloudflare Tunnel + WAF, que exige el header
    x-internal-key (OLLAMA_INTERNAL_KEY). Sin esa variable (on-premise) no se manda nada.
    Se lee al llamarla, después de load_dotenv().
    """
    kwargs = dict(extra)
    clave = os.getenv("OLLAMA_INTERNAL_KEY")
    if clave:
        kwargs["headers"] = {"x-internal-key": clave}
    return kwargs
