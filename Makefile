.PHONY: eval gate up down reset

up:
	docker compose up -d --build --wait

down:
	docker compose down -v

reset:
	curl -s -X POST localhost:8090/admin/reset
	curl -s -X POST localhost:8091/admin/reset

eval:
	python evals/run_suite.py -o evals/reports/latest.json

gate:
	python evals/gate.py
