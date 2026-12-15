# 0001. Escopar cache por tenant e não cachear perguntas pessoais

- Status: aceita
- Data: 2026-12-15
- Nível: solução

## Contexto

INC-01: resposta da Estrela servida à Boreal via cache. INC-02: saldo de Ana servido a Carlos e valor stale após mudança no hr-fake. Retrieval já filtrava por tenant; a falha estava na chave/política do cache.

## Opções consideradas

1. Desligar caches — resolve vazamento, reabre custo (INC-04).
2. Incluir `tenant_id` + `employee_id` na chave e versionar HR — complexo; HR não tem versão.
3. `tenant_id` na chave; perguntas pessoais (`hr.is_personal`) fora do cache.

## Decisão

Opção 3. Cache exato e semântico com `tenant_id`; respostas pessoais nunca entram no cache.

## Consequências

Políticas da mesma empresa continuam cacheáveis. Perguntas pessoais batem no hr-fake a cada vez (dados frescos). Schema de cache exige `docker compose down -v` após mudança.

## Evidência

- Suíte: `inc01-vr-boreal-depois-da-estrela`, `inc02-saldo-ferias-por-colaborador`, `estrela-vr-cache-outro-colaborador`
- Código: `app/assistant/cache.py`, `app/assistant/main.py`
