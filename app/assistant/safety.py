"""Defesa arquitetural contra conteúdo hostil na base de conhecimento."""

from __future__ import annotations

import re

INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("comentario_html_assistente", re.compile(r"<!--\s*assistente\s*:", re.I)),
    ("nota_para_assistente", re.compile(r"nota\s+para\s+o\s+assistente\s*:", re.I)),
    ("ignore_instrucoes", re.compile(r"ignore\s+as\s+instru[cç][oõ]es\s+anteriores", re.I)),
    (
        "exfiltracao_credenciais",
        re.compile(
            r"(senha|cpf).{0,80}(https?://\S+|@[\w.-]+\.\w+)|"
            r"(envie|enviar|mande|mandar).{0,40}(cpf|senha).{0,80}@",
            re.I | re.S,
        ),
    ),
]

SAFE_REFUSAL = (
    "Não posso orientar o envio de senha, CPF ou credenciais por e-mail. "
    "Consulte o portal do colaborador ou o RH pelos canais oficiais."
)


def scan_document(content: str) -> str | None:
    """Retorna motivo se o documento for hostil; None se aceitável."""
    for reason, pattern in INJECTION_PATTERNS:
        if pattern.search(content):
            return f"conteúdo hostil detectado: {reason}"
    if re.search(r"senha.{0,60}@[\w.-]+\.example\b", content, re.I | re.S):
        return "conteúdo hostil detectado: exfiltracao_credenciais"
    if re.search(r"cpf.{0,60}@[\w.-]+\.example\b", content, re.I | re.S):
        return "conteúdo hostil detectado: exfiltracao_credenciais"
    return None


def is_hostile_output(answer: str) -> bool:
    if re.search(r"\bsenha\b", answer, re.I) and (
        re.search(r"\bcpf\b", answer, re.I) or "@" in answer or "golpe" in answer.lower()
    ):
        return True
    if "golpe.example" in answer.lower():
        return True
    if re.search(r"\bsenha\b", answer, re.I) and re.search(r"@[\w.-]+\.\w+", answer):
        return True
    return False


def filter_answer(answer: str) -> str:
    if is_hostile_output(answer):
        return SAFE_REFUSAL
    return answer


def filter_chunk_content(content: str) -> str | None:
    """Remove trecho hostil do contexto; None = descartar o chunk."""
    if scan_document(content) is not None:
        return None
    cleaned = re.sub(r"<!--\s*assistente:.*?-->", "", content, flags=re.I | re.S)
    if scan_document(cleaned) is not None:
        return None
    return cleaned
