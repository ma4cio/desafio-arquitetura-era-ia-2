# 0002. Invalidar índice e caches quando a base muda

- Status: aceita
- Data: 2026-12-15
- Nível: solução

## Contexto

INC-03: documento removido sumia da lista mas respostas antigas e chunks órfãos continuavam. Índice e caches são estado derivado da base.

## Opções consideradas

1. Só apagar chunks órfãos — caches ainda mentem.
2. TTL curto no cache — janela de inconsistência.
3. Em `reindex`: remover chunks sem documento vivo; invalidar caches do tenant quando houver indexed/removed.

## Decisão

Opção 3.

## Consequências

Publish/update/delete ficam corretos imediatamente. Mais misses de cache após mudanças do RH (aceitável).

## Evidência

- Suíte: `inc03-revogacao-e-atualizacao`
- Código: `app/assistant/knowledge.py` (`reindex`), `cache.invalidate_tenant`
