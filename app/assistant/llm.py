import httpx

from . import config, telemetry


_client = httpx.Client(
    base_url=config.PROVIDER_BASE_URL,
    headers={"Authorization": f"Bearer {config.PROVIDER_API_KEY}"},
    timeout=20.0,
)


def chat(messages: list[dict]) -> tuple[str, dict]:
    """Devolve o texto gerado e o objeto usage do provider."""
    with telemetry.tracer.start_as_current_span("llm.chat") as span:
        span.set_attribute("gen_ai.request.model", config.CHAT_MODEL)
        if telemetry.capture_content():
            for i, msg in enumerate(messages):
                span.set_attribute(f"gen_ai.prompt.{i}.role", msg.get("role", ""))
                span.set_attribute(f"gen_ai.prompt.{i}.content", msg.get("content", "")[:4000])
        response = _client.post("/chat/completions", json={"model": config.CHAT_MODEL, "messages": messages})
        response.raise_for_status()
        body = response.json()
        usage = body.get("usage", {})
        details = usage.get("prompt_tokens_details") or {}
        span.set_attribute("gen_ai.usage.input_tokens", int(usage.get("prompt_tokens") or 0))
        span.set_attribute("gen_ai.usage.output_tokens", int(usage.get("completion_tokens") or 0))
        span.set_attribute("gen_ai.usage.cache_read.input_tokens", int(details.get("cached_tokens") or 0))
        content = body["choices"][0]["message"]["content"]
        if telemetry.capture_content():
            span.set_attribute("gen_ai.completion.0.content", content[:4000])
        return content, usage


def embed(texts: list[str]) -> list[list[float]]:
    response = _client.post("/embeddings", json={"model": config.EMBEDDING_MODEL, "input": texts})
    response.raise_for_status()
    data = sorted(response.json()["data"], key=lambda item: item["index"])
    return [item["embedding"] for item in data]
