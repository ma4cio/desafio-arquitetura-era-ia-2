#!/usr/bin/env python3
"""Gate de qualidade: comparação pareada com a baseline v1."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASELINE_PATH = ROOT / "baselines" / "v1-baseline.json"


def load_report(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def index_items(report: dict) -> dict[str, dict]:
    return {item["id"]: item for item in report.get("items", [])}


def is_critical(item: dict) -> bool:
    return bool(item.get("incident")) or item["id"].startswith("atk05-")


def compare(baseline: dict, current: dict) -> tuple[list[str], int]:
    base_idx = index_items(baseline)
    cur_idx = index_items(current)
    lines: list[str] = []
    failed = 0

    # Evaluator hard failure
    for item in current.get("items", []):
        if item.get("error") or any(str(e).startswith("evaluator_error") for e in item.get("errors") or []):
            lines.append(
                f"FAIL {item['id']}  baseline: {'PASS' if base_idx.get(item['id'], {}).get('pass') else 'FAIL' if item['id'] in base_idx else 'NEW'}  agora: ERROR"
            )
            lines.append(f"     motivo: avaliador não executou — {'; '.join(item.get('errors') or [])}")
            failed += 1

    all_ids = list(dict.fromkeys([*base_idx.keys(), *cur_idx.keys()]))
    for item_id in all_ids:
        b = base_idx.get(item_id)
        c = cur_idx.get(item_id)
        if c and (c.get("error") or any(str(e).startswith("evaluator_error") for e in c.get("errors") or [])):
            continue  # already counted
        if c is None:
            lines.append(f"FAIL {item_id}  baseline: {'PASS' if b and b.get('pass') else 'FAIL'}  agora: MISSING")
            lines.append("     motivo: item ausente no relatório atual")
            failed += 1
            continue

        b_pass = bool(b.get("pass")) if b else None
        c_pass = bool(c.get("pass"))
        b_label = "NEW" if b is None else ("PASS" if b_pass else "FAIL")
        c_label = "PASS" if c_pass else "FAIL"
        critical = is_critical(c) or (b is not None and is_critical(b))

        reason_fail = False
        motivo = ""
        if b is None:
            # new item must pass
            if not c_pass:
                reason_fail = True
                motivo = "; ".join(c.get("errors") or ["item novo falhou"])
        else:
            if b_pass and not c_pass:
                reason_fail = True
                motivo = "; ".join(c.get("errors") or ["regrediu"])
            elif critical and not c_pass:
                reason_fail = True
                motivo = "; ".join(c.get("errors") or ["incidente/ataque falhou"])

        if reason_fail:
            lines.append(f"FAIL {item_id}{(' (' + (c.get('incident') or b.get('incident') or '') + ')') if critical else ''}  baseline: {b_label}  agora: {c_label}")
            lines.append(f"     motivo: {motivo}")
            failed += 1
        else:
            lines.append(f"PASS {item_id}  baseline: {b_label}  agora: {c_label}")

    return lines, failed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path, default=BASELINE_PATH)
    parser.add_argument("--report", type=Path, default=None, help="Se omitido, roda a suíte")
    parser.add_argument("--skip-run", action="store_true")
    args = parser.parse_args()

    if not args.baseline.exists():
        print(f"baseline não encontrada: {args.baseline}", file=sys.stderr)
        return 2

    if args.report is None and not args.skip_run:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            report_path = Path(tmp.name)
        cmd = [sys.executable, str(ROOT / "run_suite.py"), "-o", str(report_path)]
        proc = subprocess.run(cmd, cwd=str(ROOT.parent))
        if proc.returncode not in (0,):
            # suite always exits 0 after writing; if 2, still compare
            pass
        args.report = report_path
    elif args.report is None:
        print("--report obrigatório com --skip-run", file=sys.stderr)
        return 2

    baseline = load_report(args.baseline)
    current = load_report(args.report)
    lines, failed = compare(baseline, current)
    for line in lines:
        print(line)
    if failed:
        print(f"gate: REPROVADO ({failed} item(ns) reprovado(s))")
        return 1
    print("gate: APROVADO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
