# services/validators.py

import re

# IA: regex e validações básicas
CPF_RE = re.compile(r"^\d{3}\.\d{3}\.\d{3}-\d{2}$|^\d{11}$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
CEP_RE = re.compile(r"^\d{5}-?\d{3}$")


# IA: funções de validação
def only_digits(s: str) -> str:
    return "".join(ch for ch in (s or "") if ch.isdigit())


def is_valid_cpf_format(cpf: str) -> bool:
    cpf = cpf or ""
    if not CPF_RE.match(cpf):
        return False
    digits = only_digits(cpf)
    return len(digits) == 11


def is_valid_email(email: str) -> bool:
    email = (email or "").strip()
    return bool(EMAIL_RE.match(email))


def is_valid_cep_format(cep: str) -> bool:
    cep = (cep or "").strip()
    if not CEP_RE.match(cep):
        return False
    digits = only_digits(cep)
    return len(digits) == 8