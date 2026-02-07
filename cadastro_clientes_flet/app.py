# IA: layout do Flet + DataTable + eventos + CRUD integrado
import re
from pathlib import Path

import flet as ft

from services.excel_repo import ExcelRepo

# Tenta usar seu módulo viacep.py; se o nome da função for diferente, usa fallback.
try:
    from services.viacep import buscar_endereco as viacep_buscar_endereco  # pode não existir
except Exception:
    viacep_buscar_endereco = None


# -----------------------------
# Configuração do arquivo Excel
# -----------------------------
DATA_FILE = Path(__file__).parent / "data" / "clientes.xlsx"


# -----------------------------
# Validações (simples e claras)
# -----------------------------
# IA: regex de validação
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def only_digits(s: str) -> str:
    return "".join(ch for ch in (s or "") if ch.isdigit())


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email or ""))


def is_valid_cep(cep: str) -> bool:
    return len(only_digits(cep)) == 8


def is_valid_cpf_format(cpf: str) -> bool:
    # Valida formato básico (11 dígitos). Se você tiver validação completa no validators.py, pode trocar aqui.
    return len(only_digits(cpf)) == 11


# -----------------------------
# ViaCEP (fallback se necessário)
# -----------------------------
def buscar_endereco_por_cep(cep: str) -> dict:
    """
    Retorna dict com: logradouro, bairro, cidade, uf
    Lança Exception se erro.
    """
    cep_num = only_digits(cep)

    # 1) se existir função no seu services/viacep.py, usa ela
    if viacep_buscar_endereco:
        data = viacep_buscar_endereco(cep_num)  # esperado dict
        # normaliza chaves
        return {
            "logradouro": data.get("logradouro", ""),
            "bairro": data.get("bairro", ""),
            "cidade": data.get("cidade", data.get("localidade", "")),
            "uf": data.get("uf", ""),
        }

    # 2) fallback direto no requests (caso seu viacep.py tenha outro nome)
    import requests

    url = f"https://viacep.com.br/ws/{cep_num}/json/"
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.Timeout:
        raise Exception("Sem resposta da internet (timeout).")
    except Exception:
        raise Exception("Falha ao consultar o ViaCEP.")

    if data.get("erro") is True:
        raise Exception("CEP não encontrado (erro: true).")

    return {
        "logradouro": data.get("logradouro", ""),
        "bairro": data.get("bairro", ""),
        "cidade": data.get("localidade", ""),
        "uf": data.get("uf", ""),
    }


# -----------------------------
# App Flet
# -----------------------------
def main(page: ft.Page):
    page.title = "Cadastro de Clientes"
    page.window_width = 1100
    page.window_height = 700
    page.padding = 20

    # Repo Excel
    repo = ExcelRepo(str(DATA_FILE))

    # Estado (seleção)
    selected_id = {"value": None}  # usar dict pra mutável dentro de funções

    # Campos
    nome = ft.TextField(label="Nome *", expand=True)
    cpf = ft.TextField(label="CPF * (somente números)", expand=True)
    email = ft.TextField(label="E-mail *", expand=True)
    telefone = ft.TextField(label="Telefone", expand=True)

    cep = ft.TextField(label="CEP *", width=200)
    logradouro = ft.TextField(label="Logradouro (auto)", expand=True, read_only=True)
    bairro = ft.TextField(label="Bairro (auto)", expand=True, read_only=True)
    cidade = ft.TextField(label="Cidade (auto)", expand=True, read_only=True)
    uf = ft.TextField(label="UF (auto)", width=80, read_only=True)

    numero = ft.TextField(label="Número *", width=200)
    complemento = ft.TextField(label="Complemento", expand=True)

    # Tabela
    table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("Nome")),
            ft.DataColumn(ft.Text("CPF")),
            ft.DataColumn(ft.Text("CEP")),
            ft.DataColumn(ft.Text("Cidade/UF")),
        ],
        rows=[],
        expand=True,
    )

    # SnackBar helper
    def msg(texto: str, ok: bool = False):
        page.snack_bar = ft.SnackBar(
            ft.Text(texto),
            bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600,
        )
        page.snack_bar.open = True
        page.update()

    # Limpar formulário
    def clear_form():
        selected_id["value"] = None

        nome.value = ""
        cpf.value = ""
        email.value = ""
        telefone.value = ""
        cep.value = ""
        logradouro.value = ""
        bairro.value = ""
        cidade.value = ""
        uf.value = ""
        numero.value = ""
        complemento.value = ""

        btn_atualizar.visible = False
        page.update()

    # Carregar para editar (clicou na tabela)
    def carregar_para_editar(cliente: dict):
        selected_id["value"] = cliente.get("id")

        nome.value = cliente.get("nome", "")
        cpf.value = cliente.get("cpf", "")
        email.value = cliente.get("email", "")
        telefone.value = cliente.get("telefone", "")
        cep.value = cliente.get("cep", "")
        logradouro.value = cliente.get("logradouro", "")
        bairro.value = cliente.get("bairro", "")
        cidade.value = cliente.get("cidade", "")
        uf.value = cliente.get("uf", "")
        numero.value = cliente.get("numero", "")
        complemento.value = cliente.get("complemento", "")

        btn_atualizar.visible = True
        page.update()

    # Atualizar tabela
    def refresh_table():
        clientes = repo.list_all()
        rows = []

        for c in clientes:
            # clique confiável via DataCell.on_tap (funciona em várias versões)
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(str(c.get("id", ""))),
                            on_tap=lambda e, c=c: carregar_para_editar(c),
                        ),
                        ft.DataCell(
                            ft.Text(c.get("nome", "")),
                            on_tap=lambda e, c=c: carregar_para_editar(c),
                        ),
                        ft.DataCell(
                            ft.Text(c.get("cpf", "")),
                            on_tap=lambda e, c=c: carregar_para_editar(c),
                        ),
                        ft.DataCell(
                            ft.Text(c.get("cep", "")),
                            on_tap=lambda e, c=c: carregar_para_editar(c),
                        ),
                        ft.DataCell(
                            ft.Text(f"{c.get('cidade', '')}/{c.get('uf', '')}"),
                            on_tap=lambda e, c=c: carregar_para_editar(c),
                        ),
                    ]
                )
            )

        table.rows = rows
        page.update()

    # Buscar CEP
    def on_buscar_cep(e):
        if not is_valid_cep(cep.value):
            msg("CEP inválido. Digite 8 dígitos.")
            return

        try:
            end = buscar_endereco_por_cep(cep.value)
            logradouro.value = end["logradouro"]
            bairro.value = end["bairro"]
            cidade.value = end["cidade"]
            uf.value = end["uf"]
            page.update()
            msg("CEP encontrado e preenchido!", ok=True)
        except Exception as ex:
            msg(str(ex))

    # Validar formulário
    def validar_form() -> bool:
        if not (nome.value or "").strip():
            msg("Nome é obrigatório.")
            return False

        if not is_valid_cpf_format(cpf.value):
            msg("CPF inválido. Digite 11 dígitos.")
            return False

        if not is_valid_email(email.value):
            msg("E-mail inválido.")
            return False

        if not is_valid_cep(cep.value):
            msg("CEP inválido. Digite 8 dígitos.")
            return False

        if not (numero.value or "").strip():
            msg("Número é obrigatório.")
            return False

        return True

    # Montar dict cliente
    def build_cliente_dict() -> dict:
        return {
            "nome": (nome.value or "").strip(),
            "cpf": only_digits(cpf.value),
            "email": (email.value or "").strip(),
            "telefone": (telefone.value or "").strip(),
            "cep": only_digits(cep.value),
            "logradouro": (logradouro.value or "").strip(),
            "bairro": (bairro.value or "").strip(),
            "cidade": (cidade.value or "").strip(),
            "uf": (uf.value or "").strip(),
            "numero": (numero.value or "").strip(),
            "complemento": (complemento.value or "").strip(),
        }

    # Salvar
    def on_salvar(e):
        if not validar_form():
            return

        cliente = build_cliente_dict()
        repo.create(cliente)
        msg("Cliente salvo com sucesso!", ok=True)
        clear_form()
        refresh_table()

    # Atualizar
    def on_atualizar(e):
        if selected_id["value"] is None:
            msg("Nenhum registro selecionado para atualizar.")
            return

        if not validar_form():
            return

        cliente = build_cliente_dict()
        cliente["id"] = selected_id["value"]
        repo.update(selected_id["value"], cliente)

        msg("Cliente atualizado com sucesso!", ok=True)
        clear_form()
        refresh_table()

    # Excluir selecionado
    def on_excluir(e):
        if selected_id["value"] is None:
            msg("Selecione um registro na tabela para excluir.")
            return

        repo.delete(selected_id["value"])
        msg("Cliente excluído!", ok=True)
        clear_form()
        refresh_table()

    # Botões
    btn_buscar = ft.ElevatedButton("Buscar CEP", on_click=on_buscar_cep)
    btn_salvar = ft.ElevatedButton("Salvar", on_click=on_salvar)
    btn_atualizar = ft.ElevatedButton("Atualizar", on_click=on_atualizar, visible=False)
    btn_excluir = ft.ElevatedButton("Excluir selecionado", on_click=on_excluir)
    btn_limpar = ft.OutlinedButton("Limpar", on_click=lambda e: clear_form())

    # Layout
    form_col = ft.Column(
        controls=[
            ft.Row([nome]),
            ft.Row([cpf, email]),
            ft.Row([telefone]),
            ft.Divider(),
            ft.Row([cep, btn_buscar]),
            ft.Row([logradouro]),
            ft.Row([bairro]),
            ft.Row([cidade, uf]),
            ft.Row([numero, complemento]),
            ft.Divider(),
            ft.Row([btn_salvar, btn_atualizar, btn_excluir, btn_limpar], wrap=True),
        ],
        spacing=10,
    )

    page.add(
        ft.Row(
            [
                ft.Container(form_col, expand=1, padding=10),
                ft.VerticalDivider(),
                ft.Container(
                    ft.Column([ft.Text("Clientes cadastrados", size=18), table], expand=True),
                    expand=1,
                    padding=10,
                ),
            ],
            expand=True,
        )
    )

    # Iniciar tabela
    refresh_table()


if __name__ == "__main__":
    ft.app(target=main)
