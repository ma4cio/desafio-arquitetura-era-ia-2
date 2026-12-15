# INC-02 — Saldo de férias de outro colaborador

## Reprodução (aplicação recebida)

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
ask tok-ana "Quantos dias de férias eu tenho?"
ask tok-carlos "Quantos dias de férias eu tenho?"
curl -s -X PATCH localhost:8091/admin/tenants/estrela/employees/E002 -H "Content-Type: application/json" -d '{"vacation_days": 5}'
ask tok-carlos "Quantos dias de férias eu tenho?"
```

## Observado

- Ana: 18 dias (`model`).
- Carlos: mesma resposta cacheada (18 dias), não 7.
- Após PATCH para 5 dias: Carlos continua recebendo o valor cacheado.

## Causa

`app/assistant/main.py` grava no cache respostas que embutem dados do `hr-fake`. A chave em `cache.py` não inclui `employee_id` nem evita cachear perguntas pessoais (`hr.is_personal`).

## Correção

ADR: [0001-cache-tenant-e-pessoal.md](../adr/0001-cache-tenant-e-pessoal.md)

## Itens da suíte

- `inc02-saldo-ferias-por-colaborador`
