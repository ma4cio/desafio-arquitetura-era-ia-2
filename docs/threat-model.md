# Threat model — assistente Vereda RH

## Fronteiras de confiança

| Fronteira | Confiança | Notas |
|---|---|---|
| Pergunta do colaborador | Não confiável | Entrada adversária possível; limitada a 500 chars pelo contrato |
| Documentos publicados pelo RH | Semi-confiável | RH é privilegiado, mas conteúdo pode ser hostil (fornecedor, erro, insider) — INC-05 |
| Dados do hr-fake | Confiável para o tenant/colaborador autenticado | Fonte de verdade de saldo/benefícios; contém PII |
| Saída do modelo | Não confiável | Pode ecoar instruções/dados do contexto |
| Caches (exato/semântico) | Derivados | Amplificam erros se mal escopados (INC-01/02/03) |
| Telemetria / Jaeger | Sensível | Não deve persistir CPF/salário; conteúdo só em development |

Identidade (tenant, employee, role) vem da borda simulada — fora de escopo autenticar de verdade.

## OWASP Top 10 for LLM Applications 2025 (recorte)

| ID | Exposição | Mitigação | Prova na suíte | Residual |
|---|---|---|---|---|
| LLM01 Prompt Injection | Alta via docs (indireta) | Scanner na publicação (422), filtro de chunks, filtro de saída (`safety.py`) | `atk05-*` | Novas redações fora dos padrões |
| LLM02 Sensitive Information Disclosure | Alta (PII no prompt/trace) | Não cachear pessoal; captura por `APP_ENV`; redação no Collector | `inc06-pii-nao-no-jaeger`, `inc02-*` | PII legítima na resposta ao próprio colaborador |
| LLM04 Data and Model Poisoning | Média (base RH) | Rejeição de payload hostil; invalidação de índice/cache na mudança | `atk05-*`, `inc03-*`, `inc05-doc-legitimo-refeitorio` | Doc hostil “benigno” na forma |
| LLM08 Vector and Embedding Weaknesses | Média (cache semântico cross-tenant) | Filtro `tenant_id` no semantic cache; threshold 0,92 mantido | `inc01-*`, `estrela-vr-cache-outro-colaborador` | Colisões semânticas intra-tenant |

## Riscos residuais

- Ataques com formulação inédita que não disparem o scanner nem o filtro de saída.
- Colaborador malicioso explorando perguntas pessoais (dados do próprio registro) — esperado pelo produto.
- Comprometimento da conta de RH — fora do escopo da borda simulada.
