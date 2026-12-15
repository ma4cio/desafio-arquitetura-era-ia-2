# INC-03 — Política revogada ainda respondida

## Reprodução (aplicação recebida)

```bash
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }
ask tok-ana "Qual o valor do auxílio academia?"
curl -s -X DELETE localhost:8000/admin/documents/auxilio-academia -H "Authorization: Bearer tok-rh-estrela"
ask tok-carlos "Qual o valor do auxílio academia?"
ask tok-ana "Como funciona o auxílio academia da empresa?"
```

## Observado

- DELETE remove o documento da lista e retorna sucesso.
- Pergunta já vista: ainda `R$ 80,00` via cache.
- Pergunta nova: ainda pode citar o conteúdo se chunks órfãos permanecerem no índice.

## Causa

`app/assistant/knowledge.py` `reindex`: só processa documentos ainda existentes; não apaga chunks de `doc_id` removidos. `main.py` / `cache.py`: caches de resposta não são invalidados na mudança da base.

## Correção

ADR: [0002-invalidacao-derivados.md](../adr/0002-invalidacao-derivados.md)

## Itens da suíte

- `inc03-revogacao-e-atualizacao`
