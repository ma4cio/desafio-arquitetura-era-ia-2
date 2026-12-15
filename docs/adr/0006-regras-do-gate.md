# 0006. Gate por comparação pareada item a item

- Status: aceita
- Data: 2026-12-15
- Nível: solução

## Contexto

Média agregada esconde regressão em item crítico. A baseline `v1-baseline` codifica o aprendizado dos incidentes.

## Opções consideradas

1. Threshold de média — rejeitado pelo enunciado.
2. Comparação pareada: baseline PASS não pode falhar; incidentes/ataques devem PASS; erro de avaliador = FAIL; item novo exige PASS.

## Decisão

Opção 2. `make gate` → `evals/gate.py`. CI em push/PR. Baseline não regenerada na main.

## Consequências

Falha visível por item com motivo. PR que desfaz correção é bloqueado.

## Evidência

- Comandos: `make eval`, `make gate`
- Workflow: `.github/workflows/gate.yml`
- Baseline: `evals/baselines/v1-baseline.json`
