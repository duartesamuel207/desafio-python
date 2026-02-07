from pathlib import Path
from openpyxl import Workbook, load_workbook


HEADERS = [
    "id", "nome", "cpf", "email", "telefone",
    "cep", "logradouro", "bairro", "cidade", "uf",
    "numero", "complemento"
]

# IA: classe ExcelRepo com CRUD em Excel (openpyxl)
class ExcelRepo:

    def __init__(self, file_path: str):
        self.path = Path(file_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

        if not self.path.exists():
            wb = Workbook()
            ws = wb.active
            ws.append(HEADERS)
            wb.save(self.path)

    def _open(self):
        wb = load_workbook(self.path)
        return wb, wb.active

    def list_all(self):
        wb, ws = self._open()
        rows = list(ws.iter_rows(min_row=2, values_only=True))
        wb.close()
        return [dict(zip(HEADERS, r)) for r in rows if r[0] is not None]

    def create(self, cliente):
        wb, ws = self._open()
        next_id = ws.max_row
        cliente["id"] = next_id
        ws.append([cliente.get(h, "") for h in HEADERS])
        wb.save(self.path)
        wb.close()
        return next_id

    def update(self, cliente_id, cliente):
        wb, ws = self._open()
        for row in ws.iter_rows(min_row=2):
            if row[0].value == cliente_id:
                for i, h in enumerate(HEADERS):
                    row[i].value = cliente.get(h, "")
                break
        wb.save(self.path)
        wb.close()

    def delete(self, cliente_id):
        wb, ws = self._open()
        for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if row[0] == cliente_id:
                ws.delete_rows(idx)
                break
        wb.save(self.path)
        wb.close()