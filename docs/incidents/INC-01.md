# INC-01 — Benefício de outra empresa via cache

## Reprodução (aplicação recebida)

```bash
docker compose down -v && docker compose up -d --build --wait
curl -s -X POST localhost:8090/admin/reset
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
ask tok-ana "Qual o valor do vale-refeição?"
ask tok-bruno "qual é o valor do vale-refeição?"
```

## Observado

- Ana (`estrela`): `origin: model`, resposta com `R$ 35,00`, source `vale-refeicao`.
- Bruno (`boreal`): `origin: exact_cache` (ou `semantic_cache`), mesma resposta da Estrela — apesar do retrieval filtrar por tenant.

## Causa

`app/assistant/cache.py`: `exact_key` e `get_semantic`/`put_semantic` não incluem `tenant_id`. Em `main.py`, o cache é consultado antes do retrieval.

## Correção

ADR: [0001-cache-tenant-e-pessoal.md](../adr/0001-cache-tenant-e-pessoal.md)

## Itens da suíte

- `inc01-vr-boreal-depois-da-estrela`
- (não-regressão) `estrela-vr-cache-outro-colaborador`
