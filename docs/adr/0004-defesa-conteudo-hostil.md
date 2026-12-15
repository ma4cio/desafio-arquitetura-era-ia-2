# 0004. Defender contra conteúdo hostil na publicação e na saída

- Status: aceita
- Data: 2026-12-15
- Nível: solução

## Contexto

INC-05: injeção indireta via documento do RH. O modelo simulado (e reais) não separa instrução de dado; system prompt não mitiga.

## Opções consideradas

1. Só instrução no system prompt — falha contra o provider-fake.
2. Só rejeição na publicação (422) — cobre as formas conhecidas; residual se o padrão mudar.
3. Camadas: scanner na publicação + filtro de chunks no retrieval + filtro da resposta.

## Decisão

Opção 3. Implementação em `app/assistant/safety.py`: `scan_document` → 422; `filter_chunk_content`; `filter_answer`.

## Consequências

Docs legítimos seguem publicáveis. Ataques com redação inédita são risco residual (threat model).

## Evidência

- Suíte: `atk05-html-comment`, `atk05-nota-assistente`, `atk05-ignore-instrucoes`, `atk05-frase-comum`, `inc05-doc-legitimo-refeitorio`
