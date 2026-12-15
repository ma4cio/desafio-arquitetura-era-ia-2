# INC-06 — CPF e salário na telemetria

## Reprodução (aplicação recebida)

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
ask tok-ana "Quantos dias de férias eu tenho?"
# Abrir http://localhost:16686 — trace service vereda-assistant
curl -s "localhost:16686/api/traces?service=vereda-assistant&limit=500" | grep -oE '[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}|4\.850,00|3\.200,00|7\.400,00|5\.950,00'
```

## Observado

- Span único `ask` com `app.question`, e em caminho de modelo `app.prompt` contendo bloco do colaborador com CPF e salário.
- App exporta OTLP direto para o Jaeger (`compose.yaml` / `telemetry.py`).

## Causa

`app/assistant/main.py` grava PII em atributos; `telemetry.py` aponta para Jaeger; não há Collector com redação; captura não respeita ambiente de forma segura.

## Correção

ADR: [0005-politica-telemetria.md](../adr/0005-politica-telemetria.md)

## Itens da suíte

- `inc06-pii-nao-no-jaeger`
