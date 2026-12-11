# PetCare API (FastAPI)

API REST da clínica veterinária PetCare, com tutores e pets. Qualquer pessoa pode consultar; apenas funcionários autenticados (token Bearer) podem cadastrar, alterar e excluir.

## Integrantes

- João Pedro de Gusmão Silva

## Como rodar

Requisitos: Python 3.10+ e MySQL em execução em `localhost`.

1. Criar o banco e os dados de exemplo:
   ```bash
   mysql -u root -p < banco.sql
   ```
2. Criar o ambiente virtual e instalar as dependências:
   ```bash
   python -m venv .venv
   # Linux/macOS
   source .venv/bin/activate
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1

   pip install -r requirements.txt
   ```
3. Informar a senha do MySQL do usuário `root` pela variável de ambiente `DB_PASSWORD` (se o `root` não tiver senha, pode pular este passo):
   ```bash
   # Linux/macOS
   export DB_PASSWORD="sua-senha"
   # Windows (PowerShell)
   $env:DB_PASSWORD="sua-senha"
   ```
4. Iniciar a API:
   ```bash
   fastapi dev main.py
   ```
5. A API fica em http://127.0.0.1:8000 e a documentação automática em http://127.0.0.1:8000/docs (o botão **Authorize** aceita o token do login).
6. Para testar, execute o arquivo `requisicoes.http` na ordem (o logout fica por último).

## Usuário de teste

- **E-mail:** `funcionario@petcare.com`
- **Senha:** `PetCare@123`

## Rotas

| Método | Rota | Token | Sucesso | Erros |
|---|---|---|---|---|
| POST | /login | não | 200 | 401, 422 |
| POST | /logout | sim | 204 | 401 |
| GET | /tutores | não | 200 (`total` e lista) | — |
| GET | /tutores/{id} | não | 200 | 404 |
| GET | /tutores/{id}/pets | não | 200 | 404 |
| POST | /tutores | sim | 201 | 401, 409, 422 |
| PUT | /tutores/{id} | sim | 200 | 401, 404, 409, 422 |
| DELETE | /tutores/{id} | sim | 204 | 401, 404, 409 |
| GET | /pets?especie= | não | 200 | 422 |
| GET | /pets/{id} | não | 200 (com nome do tutor) | 404 |
| POST | /pets | sim | 201 | 401, 422 |
| PUT | /pets/{id} | sim | 200 | 401, 404, 422 |
| DELETE | /pets/{id} | sim | 204 | 401, 404 |

## Segurança

- Senhas guardadas apenas como hash `bcrypt`; a senha nunca aparece nas respostas.
- Token aleatório (`secrets.token_hex(32)`, 64 caracteres), salvo na tabela `tokens` com validade de 2 horas.
- Sem cabeçalho `Authorization`: 401 "Token não informado". Token inexistente ou expirado: 401 "Token inválido ou expirado".
- O logout apaga o token do banco; depois disso ele passa a dar 401.
- Login com e-mail ou senha errados retorna sempre a mesma mensagem.
- Todo SQL usa `%s` com os valores separados em `cursor.execute(sql, valores)`; nenhum valor do cliente é concatenado ao SQL. Não há ORM.

## Regra para excluir tutores

Um tutor **que possui pets não pode ser excluído**: a API responde **409** ("Não é possível excluir um tutor que possui pets cadastrados"). Para excluí-lo, primeiro é preciso excluir ou transferir os pets. Essa regra é reforçada no banco pela chave estrangeira `ON DELETE RESTRICT`.

## PHP x Python (FastAPI)

Na versão em PHP era preciso montar à mão o roteador (ler método e URL, decidir qual função chamar), converter o corpo JSON, validar cada campo com `if` e montar manualmente as respostas e os códigos de status. No FastAPI, isso vem pronto: os decoradores (`@app.get`, `@app.post`...) fazem o roteamento, os modelos Pydantic validam o corpo (tamanho de texto, `EmailStr`, `Literal`, `Field(gt=0, le=200)`, data não futura) e respondem 422 automaticamente, e a verificação do token ficou numa única função usada com `Depends`. Ainda ganhamos a documentação interativa em `/docs`, com o botão Authorize para testar as rotas protegidas. O resultado é bem menos código e menos chance de erro; o preço é depender do framework e entender bem conceitos como injeção de dependências e tipagem. A parte de SQL, de transações (`commit`/`rollback`) e de tradução dos erros do MySQL (1062 → 409, 1452 → 422) continuou praticamente igual nas duas versões.s
