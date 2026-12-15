# 0003. Colocar data/hora após o prefixo estável do system prompt

- Status: aceita
- Data: 2026-12-15
- Nível: software

## Contexto

INC-04: fatura subiu após a feature de 12/08 que injeta data/hora no system prompt. Prompt caching do provider é match de prefixo (≥1024 tokens).

## Opções consideradas

1. Remover data/hora — quebra a feature de produto.
2. Mandar data/hora só na mensagem user — muda o contrato implícito do prompt.
3. Manter data/hora no system, **depois** do MANUAL estável.

## Decisão

Opção 3.

## Consequências

Segunda chamada `answer` consecutiva obtém `cached_tokens >= 1024`. Modelo continua ciente da data/hora.

## Evidência

- Suíte: `inc04-prefix-cache-provider`
- `/admin/calls` e trace em development (`gen_ai.prompt.0.content` / `app.prompt.system`)
- Código: `app/assistant/prompt.py`
