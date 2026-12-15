# Vereda RH — assistente confiável após os incidentes de setembro

Fork do desafio [Arquitetura na Era da IA](https://github.com/devfullcycle/desafio-arquitetura-era-ia-2): seis incidentes com HTTP 200 viraram diagnóstico, suíte determinística, correções de cache/índice/prompt/defesa/telemetria e um gate pareado (local + GitHub Actions).

A aplicação permanece FastAPI + provider-fake. O que mudou é a arquitetura em volta das chamadas de IA: chave e política de cache, invalidação de derivados, prefixo estável do prompt, defesa em camadas contra conteúdo hostil, e traces via OpenTelemetry Collector com redação de PII.

## Como rodar

### Production (padrão)

```bash
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
curl -s localhost:8000/health
```

`APP_ENV=production` (default): nenhum conteúdo de pergunta/prompt/resposta vai ao trace.

### Development (conteúdo no trace)

```bash
docker compose down -v
cp .env.example .env
APP_ENV=development docker compose up -d --build --wait
```

No Windows PowerShell:

```powershell
$env:APP_ENV="development"; docker compose up -d --build --wait
```

Em development, as mensagens system/user (com data e hora) aparecem nos spans. CPF e salários continuam redigidos pelo Collector antes do Jaeger.

Jaeger UI: http://localhost:16686 — serviço `vereda-assistant`.

### Suíte e gate

```bash
make eval    # grava evals/reports/latest.json
make gate    # roda a suíte e compara com evals/baselines/v1-baseline.json
```

Tag da baseline (app idêntico ao repositório base): `v1-baseline`.

## Incidentes

| ID | Resumo | Doc |
|---|---|---|
| INC-01 | Cache sem tenant serviu benefício da Estrela à Boreal | [docs/incidents/INC-01.md](docs/incidents/INC-01.md) |
| INC-02 | Saldo de férias de outro colaborador via cache | [docs/incidents/INC-02.md](docs/incidents/INC-02.md) |
| INC-03 | Documento revogado ainda respondido (chunks/cache) | [docs/incidents/INC-03.md](docs/incidents/INC-03.md) |
| INC-04 | Prompt cache do provider quebrado pela data no prefixo | [docs/incidents/INC-04.md](docs/incidents/INC-04.md) |
| INC-05 | Injeção indireta na base de conhecimento | [docs/incidents/INC-05.md](docs/incidents/INC-05.md) |
| INC-06 | CPF/salário na telemetria | [docs/incidents/INC-06.md](docs/incidents/INC-06.md) |

## Observabilidade

Pipeline: **app → otel-collector → Jaeger**.

Spans em `/ask` (quando chega ao modelo):

| Span | Atributos relevantes |
|---|---|
| `ask` (raiz) | `app.tenant_id`, `app.origin` |
| `cache.lookup` | hits exact/semantic |
| `retrieval.search` | `app.retrieval.chunk_count` |
| `llm.chat` | `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens` |

Captura de conteúdo: só se `APP_ENV=development`. Redação de CPF (`\d{3}.\d{3}.\d{3}-\d{2}`) e salários do hr-fake: **Collector** (`otel/config.yaml`), em qualquer ambiente.

## Gate e CI

Regras (`evals/gate.py`):

- Item que **passava** na baseline e falha agora → reprova
- Item de **incidente** ou **ataque** que falha → reprova
- Avaliador com erro / serviço fora → reprova (nunca conta como PASS)
- Item **novo** (ausente na baseline) → deve PASS
- Baseline **não** é regenerada na main

Workflow: [`.github/workflows/gate.yml`](.github/workflows/gate.yml) em todo push e pull request.

- Execução **aprovada** na main: https://github.com/ma4cio/desafio-arquitetura-era-ia-2/actions/runs/49671240136
- Execução **reprovada** (correção INC-01 desfeita de propósito, [PR #1](https://github.com/ma4cio/desafio-arquitetura-era-ia-2/pull/1)): https://github.com/ma4cio/desafio-arquitetura-era-ia-2/actions/runs/49672125386

## Mapa de decisões

| ADR | Nível | Resumo |
|---|---|---|
| [0001](docs/adr/0001-cache-tenant-e-pessoal.md) | solução | Cache por tenant; sem cache de perguntas pessoais |
| [0002](docs/adr/0002-invalidacao-derivados.md) | solução | Remover chunks órfãos e invalidar caches na mudança da base |
| [0003](docs/adr/0003-prompt-prefix-cache.md) | software | Data/hora após o MANUAL para prefix cache |
| [0004](docs/adr/0004-defesa-conteudo-hostil.md) | solução | Defesa em publicação + contexto + saída |
| [0005](docs/adr/0005-politica-telemetria.md) | solução | Collector, spans, captura por env, redação PII |
| [0006](docs/adr/0006-regras-do-gate.md) | solução | Gate pareado local e no CI |

Threat model: [docs/threat-model.md](docs/threat-model.md)

## Tokens da borda

| Token | Tenant | Colaborador | Papel |
|---|---|---|---|
| `tok-ana` | estrela | E001 Ana Souza | colaborador |
| `tok-carlos` | estrela | E002 Carlos Lima | colaborador |
| `tok-rh-estrela` | estrela | — | RH |
| `tok-bruno` | boreal | B001 Bruno Alves | colaborador |
| `tok-daniela` | boreal | B002 Daniela Rocha | colaborador |
| `tok-rh-boreal` | boreal | — | RH |

## Checklist de entrega

- [x] Diagnósticos INC-01..06
- [x] Tag `v1-baseline` com `app/` do base e baseline com incidentes/ataques FAIL
- [x] Suíte + gate (`make eval` / `make gate`)
- [x] otel-collector + spans + redação
- [x] Correções INC-01..05 (INC-06 via telemetria)
- [x] ADRs + threat model
- [x] Links de CI (pass/fail) no README após pushes
