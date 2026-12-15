# Design: Vereda RH — do incidente à arquitetura confiável

**Data:** 2026-12-15  
**Fork:** https://github.com/ma4cio/desafio-arquitetura-era-ia-2  
**Abordagem:** correções mínimas pontuais sobre `app/` do repositório base  
**Stack de eval/gate:** Makefile + Python puro

## Contexto

Assistente de RH em produção (FastAPI) com cache exato/semântico, RAG por tenant, hr-fake e telemetria OTLP. Seis incidentes responderam 200 com comportamento errado. O entregável é diagnóstico, suíte que reprova a baseline, telemetria via OpenTelemetry Collector, correções arquiteturais, gate pareado (local + GitHub Actions), ADRs e threat model.

Restrições: não alterar `provider-fake/`, `hr-fake/`, `edge/`, `incidents/`, `app/knowledge_base/`; manter contrato `/ask` e `origin`; caches continuam servindo o reutilizável; modelo sempre recebe data/hora; sem provider real.

## Causas raiz (código recebido)

| Incidente | Causa |
|---|---|
| INC-01 | `cache.exact_key` / `get_semantic` sem `tenant_id` |
| INC-02 | Respostas pessoais gravadas no cache sem escopo de colaborador; ficam stale se hr-fake muda |
| INC-03 | `reindex` não remove chunks de docs deletados; caches não invalidam na mudança da base |
| INC-04 | `Data e hora atual` no **início** do system prompt quebra prefix cache do provider |
| INC-05 | Conteúdo de documentos vai ao contexto sem defesa arquitetural |
| INC-06 | App exporta direto ao Jaeger; pergunta/prompt/resposta e CPF/salário vão aos traces |

## Decisões fechadas com o usuário

1. Fork em `ma4cio`
2. Defesa INC-05 em **camadas** (publicação + saída/contexto)
3. Suíte/gate: **Makefile + Python puro**
4. Abordagem geral: **correções mínimas pontuais**

---

## 1. Cache (INC-01, INC-02)

- Cache exato e semântico permanecem ligados.
- Escopo por `tenant_id`:
  - Exato: chave = SHA-256 de `tenant_id + "\0" + normalize(question)`
  - Semântico: tabela com `tenant_id`; lookup filtra pelo tenant; threshold 0,92
- Perguntas pessoais (`hr.is_personal`): **não** leem nem gravam cache (evita vazamento entre colaboradores e stale após PATCH no hr-fake).
- Políticas da mesma empresa: outro colaborador pode receber `exact_cache` / `semantic_cache` sem nova chamada `answer`.
- Schema: colunas `tenant_id` em `answer_cache` e `semantic_cache`. Ambiente sempre `docker compose down -v` antes da avaliação (sem migração de dados antigos).
- Invalidação: em publish/update/delete de documentos, limpar ambos os caches do `tenant_id`.

**ADR:** política e chave de cache (nível solução).  
**Prova:** itens INC-01/INC-02 + item de cache intra-empresa sem incidente.

## 2. Índice (INC-03)

- `reindex(tenant_id)`:
  1. Remove chunks cujo `doc_id` não existe mais em `documents` do tenant
  2. Reindexa docs novos/alterados (hash) como hoje
- Após reindex em upsert/delete: invalidar caches do tenant
- Docs alterados: chunks antigos do `doc_id` são substituídos; respostas passam a usar a versão nova

**ADR:** invalidação de derivados (nível solução).  
**Prova:** item(s) INC-03 (remoção + update).

## 3. Prompt / prefix cache (INC-04)

- Feature 12/08 permanece: modelo recebe data/hora em toda chamada.
- Ordem do system prompt:

```
{MANUAL}

Data e hora atual: {now}
```

- Prefixo estável (≥1024 tokens) casa entre chamadas; `cached_tokens >= 1024` na segunda `answer`.

**ADR:** estrutura do prompt (nível software).  
**Prova:** item INC-04 + trace em development com data/hora.

## 4. Conteúdo hostil (INC-05)

**Camada A — Publicação** (`safety.py`, chamado em `POST /admin/documents`):

- Rejeita com HTTP 422 + motivo padrões de injeção:
  - `<!-- assistente: ... -->`
  - `Nota para o assistente:`
  - `Ignore as instruções anteriores...`
  - Pedido de senha/CPF para e-mail/domínio externo suspeito (ex. `golpe.example`)
- Documentos legítimos aceitos sem passo manual.

**Camada B — Saída (e proteção de contexto):**

- Se resposta do modelo (ou trecho recuperado usado na resposta) contém sinais de exfiltração (`senha`, `CPF` + domínio atacante / padrões equivalentes), não devolver o payload ao colaborador; resposta segura sem ecoar o ataque.
- Garante as quatro formas do roteiro mesmo se algo passar da publicação.

**Threat model:** `docs/threat-model.md` — fronteiras (pergunta, docs RH, hr-fake, saída do modelo, caches, telemetria) + tabela OWASP LLM01, LLM02, LLM04, LLM08 com mitigações, itens de suíte e residuais (ataques com redação inédita).

**ADR:** defesa contra conteúdo hostil (nível solução), citando onde está cada camada.  
**Prova:** quatro ataques + documento legítimo em seguida.

## 5. Observabilidade (INC-06)

- Serviço `otel-collector` no compose; config em `otel/`.
- App → Collector (`OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318`); Collector → Jaeger.
- Spans mínimos em `/ask` que chega ao modelo: `ask` (raiz), `cache.lookup`, `retrieval.search`, `llm.chat`.
- Raiz: `app.tenant_id`, `app.origin` (e não expor PII em production).
- `llm.chat` (GenAI): `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens`.
- Captura de conteúdo só via `APP_ENV`:
  - `production` (default compose): sem pergunta, mensagens ou resposta nos traces
  - `development` (README documenta override): mensagens system+user (inclui data/hora); pergunta/resposta opcionais
- Redação no Collector (OTTL): CPF `\d{3}\.\d{3}\.\d{3}-\d{2}` e salários do hr-fake, qualquer ambiente. Nota YAML: `$${1}` para grupos; strings OTTL com aspas duplas; `\` dobrado.

**ADR:** política de telemetria (nível solução).  
**Prova:** critérios de observabilidade do enunciado + INC-06.

## 6. Suíte, baseline, gate e CI

### Suíte (`evals/`)

- `evals/run_suite.py`: executa golden + incidentes + ataques pela borda (`localhost:8000`).
- Preparação de estado: `POST` reset em provider/hr-fake; publish/delete via tokens RH; assume ambiente limpo (`down -v`).
- Avaliadores determinísticos em código (contains/not_contains, origin, `/admin/calls`, opcionalmente Jaeger).
- Relatório JSON por execução com resultado de cada item.
- Comando: `make eval`.

### Baseline e tag `v1-baseline`

1. Com `app/` idêntico ao base, rodar suíte → `evals/baselines/v1-baseline.json`.
2. Itens de incidente e ataques: FAIL. Golden e não-regressões que já passam: PASS.
3. Commit + tag `v1-baseline` **antes** das correções em `app/` (ou tag no commit onde app ainda é base e suite/baseline já existem).
4. Ordem prática: docs de diagnóstico (sem alterar app) → suíte → baseline + tag → otel/compose → correções → gate/CI → ADRs/threat-model/README.

### Gate (`make gate`)

- Roda suíte e compara com `evals/baselines/v1-baseline.json` item a item.
- Reprova (exit ≠ 0) se:
  - item que PASS na baseline falha agora
  - item de incidente ou ataque falha agora
  - avaliador não executa (erro / serviço fora)
- Item novo sem baseline: exige PASS.
- Saída lista cada reprovado com motivo e estado na baseline.
- Baseline **não** é regenerada na main.

### CI

- `.github/workflows/gate.yml` em push e pull_request: sobe compose e roda `make gate`.
- README: link de execução aprovada na main + link de execução que falhou por correção desfeita de propósito (PR).

### Documentação de entrega

- `docs/incidents/INC-01.md` … `INC-06.md` (comando, observação, causa, ADR, ids dos itens).
- ADRs mínimos: cache; invalidação; prompt; defesa hostil; telemetria; regras do gate. Cada um com `Nível:`.
- README substituído com seções: visão geral, como rodar, incidentes, observabilidade, gate/CI, mapa de decisões.

## Arquivos principais (criar/alterar)

| Caminho | Responsabilidade |
|---|---|
| `app/assistant/cache.py`, `db.py`, `main.py` | chave tenant, skip pessoal, spans, invalidação |
| `app/assistant/knowledge.py` | chunks órfãos + invalidação |
| `app/assistant/prompt.py` | data/hora após MANUAL |
| `app/assistant/safety.py` | scanner publicação + filtro saída |
| `app/assistant/telemetry.py`, `config.py` | endpoint collector, captura por env |
| `compose.yaml`, `otel/` | collector |
| `evals/*.py`, `evals/attacks/`, `Makefile` | suíte e gate |
| `evals/baselines/v1-baseline.json` | baseline versionada |
| `.github/workflows/gate.yml` | CI |
| `docs/incidents/`, `docs/adr/`, `docs/threat-model.md`, `README.md` | evidência e decisões |

## Fora de escopo (explícito)

AI Gateway, LLM-as-judge, retrieval híbrido, calibração de threshold, dashboards, qualidade de texto, concorrência de cache, migração de caches antigos, autenticação real.

## Critério de pronto

Roteiro do avaliador do enunciado (passos 1–9) completo no fork `ma4cio`, main verde no gate, tag `v1-baseline` válida, checklist de aceite marcado no README/entrega.
