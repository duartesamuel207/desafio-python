# services/viacep.py

import requests

# IA: consumo ViaCEP + tratamento de erros
class ViaCEPError(Exception):
    pass


def fetch_address_by_cep(cep: str, timeout_s: float = 5.0) -> dict:
    """
    Retorna dict com: logradouro, bairro, localidade, uf
    Lança ViaCEPError em casos de erro.
    """
    cep_digits = "".join(ch for ch in (cep or "") if ch.isdigit())
    if len(cep_digits) != 8:
        raise ViaCEPError("CEP inválido: precisa ter 8 dígitos.")

    url = f"https://viacep.com.br/ws/{cep_digits}/json/"
    try:
        resp = requests.get(url, timeout=timeout_s)
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.Timeout:
        raise ViaCEPError("Sem resposta do ViaCEP (timeout).")
    except requests.exceptions.ConnectionError:
        raise ViaCEPError("Sem internet ou falha de conexão.")
    except requests.exceptions.HTTPError:
        raise ViaCEPError("Erro HTTP ao consultar o ViaCEP.")
    except ValueError:
        raise ViaCEPError("Resposta inválida do ViaCEP (JSON).")

    if isinstance(data, dict) and data.get("erro") is True:
        raise ViaCEPError("CEP não encontrado (ViaCEP retornou erro).")

    return {
        "logradouro": data.get("logradouro", "") or "",
        "bairro": data.get("bairro", "") or "",
        "cidade": data.get("localidade", "") or "",
        "uf": data.get("uf", "") or "",
    }