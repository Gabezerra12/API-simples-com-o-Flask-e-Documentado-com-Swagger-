# API Básica com Flask

Projeto de exemplo de uma API REST em Flask (CRUD de usuários) — armazenamento em memória.

Grupo 10: Trabalho realizado por Felipe Batista, Gabriel Bezerra e Guilherme Ferraz.

## Requisitos
- Python 3.x
- Flask
- Flasgger (para documentação Swagger)
Instalar:
    pip install flask flasgger

## Como executar
1. Abra o terminal na pasta do projeto:
    cd "c:\Users\gamer\Desktop\API-Flask-Simples-main"
2. Instale dependências (se necessário):
    pip install flask flasgger
3. Execute:
    python app.py
4. Verifique no terminal a linha: *Running on http://127.0.0.1:5000*
5. A UI do Swagger ficará disponível em:
    http://127.0.0.1:5000/apidocs/

Observação: dados são mantidos em memória (variável `usuarios`). Reiniciar o servidor apaga os dados.

## Rotas / Endpoints
Base: http://127.0.0.1:5000

- GET /  
  - Descrição: rota raiz para verificar se a API está ativa  
  - Resposta: 200
  - Exemplo: {"mensagem":"API ativa. Use /users para operar."}

- POST /users  
  - Cria usuário. Body JSON obrigatório: `{"nome":"...", "email":"..."}`

- GET /users  
  - Retorna lista (array) de usuários. 200

- GET /users/<id>  
  - Retorna usuário por id. 200 / 404

- PUT /users/<id>  
  - Atualiza `nome` e/ou `email`. Enviar JSON com pelo menos um dos campos.

- DELETE /users/<id>  
  - Remove usuário. Respostas: 200 / 404

## Exemplos e comandos
PowerShell (Invoke-RestMethod):
    Invoke-RestMethod -Uri 'http://127.0.0.1:5000/users' -Method Post -ContentType 'application/json' -Body '{"nome":"Gabriel","email":"gabriel@email.com"}'

curl (Git Bash ou curl.exe):
    curl.exe -X POST "http://127.0.0.1:5000/users" -H "Content-Type: application/json" -d "{\"nome\":\"Gabriel\",\"email\":\"gabriel@email.com\"}"
    curl.exe "http://127.0.0.1:5000/users"

## Próximos passos recomendados
- Adicionar testes com pytest + Flask test client.
- Persistir dados em um banco (SQLite/Postgres) para produção.
- Documentar exemplos de resposta no README ou usar ferramentas como Swagger/OpenAPI.