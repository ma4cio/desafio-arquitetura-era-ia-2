# 0005. Collector no meio, captura por ambiente e redação de PII

- Status: aceita
- Data: 2026-12-15
- Nível: solução

## Contexto

INC-06: CPF e salário no Jaeger. Suporte precisa de contexto em development; DPO exige que PII não vaze.

## Opções consideradas

1. Redigir só na aplicação — falha se alguém reintroduzir atributo amanhã.
2. Só Collector — app ainda decide o que captura.
3. App: captura condicionada a `APP_ENV`; Collector: redação OTTL de CPF/salários antes do Jaeger.

## Decisão

Opção 3. Spans por etapa (`cache.lookup`, `retrieval.search`, `llm.chat`) com GenAI attrs no span do modelo.

## Consequências

App exporta para `otel-collector`; Jaeger UI em `:16686`. Production sem conteúdo; development com mensagens (data/hora visível).

## Evidência

- Suíte: `inc06-pii-nao-no-jaeger`
- `otel/config.yaml`, `compose.yaml`, `app/assistant/telemetry.py`, `llm.py`, `main.py`
