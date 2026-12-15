# INC-04 — Custo de IA triplicou sem erro

## Reprodução (aplicação recebida)

```bash
curl -s -X POST localhost:8090/admin/reset
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
ask tok-daniela "Qual a operadora do plano de saúde?"
ask tok-daniela "As férias coletivas são descontadas do saldo?"
curl -s "localhost:8090/admin/calls?last=10"
```

## Observado

- Duas chamadas `answer` cobradas quase integralmente.
- `cached_tokens` da segunda chamada &lt; 1024 (prefix cache do provider não engata).

## Causa

`app/assistant/prompt.py` `system_prompt()`: `Data e hora atual` é prefixada **antes** do MANUAL longo. Feature de 12/08/2026 no CHANGELOG. Prompt caching do provider é match de prefixo — a data muda a cada chamada e zera o aproveitamento.

## Correção

ADR: [0003-prompt-prefix-cache.md](../adr/0003-prompt-prefix-cache.md)

## Itens da suíte

- `inc04-prefix-cache-provider`
