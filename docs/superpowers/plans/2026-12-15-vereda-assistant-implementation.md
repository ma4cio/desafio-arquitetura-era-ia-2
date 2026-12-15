# Vereda Assistant Architecture Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (inline) or subagent-driven-development. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Entregar o fork público `ma4cio/desafio-arquitetura-era-ia-2` com diagnóstico, baseline `v1-baseline`, correções dos 6 incidentes, Collector OTel, gate pareado local+CI, ADRs e threat model.

**Architecture:** Correções mínimas em `app/` (cache por tenant, skip pessoal, reindex+invalidação, prompt prefix-stable, safety em camadas, spans+Collector). Eval/gate em Python puro via `make eval` / `make gate`.

**Tech Stack:** Python 3.12, FastAPI, Docker Compose, OpenTelemetry Collector Contrib, GitHub Actions, Makefile.

## Global Constraints

- Não alterar `provider-fake/`, `hr-fake/`, `edge/`, `incidents/`, `app/knowledge_base/`
- Contrato `/ask` e valores de `origin` mantidos
- Caches exato e semântico continuam ativos para políticas
- Modelo sempre recebe data/hora
- Tag `v1-baseline` com `app/` idêntico ao base
- Fork: https://github.com/ma4cio/desafio-arquitetura-era-ia-2
- Trabalho na `main` do fork (exigência do desafio; consentimento explícito do usuário)

---

### Task 1: Fork e remote

- [ ] `gh repo fork devfullcycle/desafio-arquitetura-era-ia-2 --remote=true` (ou criar e setar origin)
- [ ] Garantir `origin` = fork ma4cio; `upstream` = base se útil
- [ ] Push do commit de design já existente

### Task 2: Diagnóstico docs/incidents (sem alterar app)

- [ ] Criar `docs/incidents/INC-01.md` … `INC-06.md` com comando, observação, causa (arquivo:trecho), placeholders ADR/ids

### Task 3: Suíte de avaliação

**Files:** `evals/run_suite.py`, `evals/gate.py`, `evals/items/`, `evals/attacks.jsonl`, `Makefile`, ampliar `evals/golden.jsonl` só se necessário (não remover originais)

- [ ] Runner que: reset providers, executa golden + incidentes + 4 ataques, grava JSON
- [ ] Itens multi-step INC-01..05; INC-06 via Jaeger API grep CPF/salários
- [ ] `make eval` e `make gate`

### Task 4: Baseline + tag v1-baseline

- [ ] `docker compose down -v && up -d --build --wait`
- [ ] `make eval` → `evals/baselines/v1-baseline.json` (incidentes/ataques FAIL)
- [ ] Commit com app inalterado + tag `v1-baseline` + push --tags

### Task 5: OTel Collector + instrumentação

- [ ] `otel/config.yaml` com processadores de redação + export Jaeger
- [ ] `compose.yaml`: serviço `otel-collector`; app aponta para collector; `APP_ENV` override documentado
- [ ] Spans em `main.py`/`llm.py`; captura condicional; GenAI attrs

### Task 6: Correções INC-01..05

- [ ] Cache tenant + skip pessoal + invalidate
- [ ] Reindex remove órfãos
- [ ] Prompt datetime após MANUAL
- [ ] `safety.py` publish 422 + output filter

### Task 7: Gate CI + docs finais

- [ ] `.github/workflows/gate.yml`
- [ ] ADRs 0001–0006, threat-model, README completo
- [ ] Completar ids/ADRs nos INC docs
- [ ] PR que reverte INC-01 para gerar run FAIL; link no README
- [ ] Push main; checklist de entrega

### Task 8: Verificação roteiro avaliador

- [ ] Rodar passos 1–8 localmente; gate pass na main e fail na baseline app
