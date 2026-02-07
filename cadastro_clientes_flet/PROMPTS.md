# PROMPTS.md

## Prompts que eu usei (copiar/colar aqui)
1) "Gere uma estrutura de pastas para um projeto Flet com services e data..."
2) "Crie regex para validar email e formato de CPF..."
3) "Crie um repositório Excel (openpyxl) com CRUD completo (create/read/update/delete)..."
4) "Crie um layout Flet com formulário e DataTable; clique na linha deve carregar o registro..."

## O que eu aproveitei da IA
- Regex de validação (email/cpf/cep).
- Estrutura do CRUD no Excel com openpyxl.
- Base do layout do Flet e eventos de clique.
- Tratamento de erros do ViaCEP (timeout/sem internet/erro:true).

## Trechos marcados no código
- Eu marquei com # IA: os trechos gerados pela IA (validators, viacep, excel_repo e partes do app).

## O que eu ajustei manualmente (10 linhas)
1) Ajustei os labels dos campos para ficarem iguais ao enunciado.
2) Ajustei a tabela para mostrar exatamente: ID, Nome, CPF, CEP, Cidade/UF.
3) Ajustei a lógica de “Salvar vs Atualizar” com base no registro selecionado.
4) Ajustei o “Excluir selecionado” para ficar desabilitado quando nada está selecionado.
5) Ajustei o caminho do Excel para data/clientes.xlsx com pathlib.
6) Ajustei mensagens de erro/sucesso para ficar claro ao usuário.
7) Ajustei a função clear_form() para resetar seleção e botões.
8) Ajustei o evento de clique na linha (on_select_changed) para carregar o registro.
9) Ajustei validação para exigir Número obrigatório e CEP com 8 dígitos.
10) Ajustei o layout (rows/columns) para ficar legível em tela desktop.