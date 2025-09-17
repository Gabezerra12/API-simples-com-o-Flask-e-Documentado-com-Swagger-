from flask import Flask, request, jsonify
import threading
from flasgger import Swagger

app = Flask(__name__)

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "API Simples - Usuários",
        "description": "API simples para criar, listar, buscar, atualizar e deletar usuários",
        "version": "1.0.0"
    },
    "basePath": "/"
}
Swagger(app, template=swagger_template) 

usuarios = []
id_atual = 1
_id_lock = threading.Lock()

def gerar_id():
    global id_atual
    with _id_lock:
        atual = id_atual
        id_atual += 1
        return atual

# Helper: valida email simples
def validar_email(email: str) -> bool:
    if not email:
        return False
    email = email.strip()
    if "@" not in email:
        return False
    domain = email.split("@")[-1]
    return "." in domain

# Helper: encontra usuário por id
def _encontrar_usuario(user_id):
    return next((u for u in usuarios if u["id"] == user_id), None)

@app.route("/", methods=["GET"])
def home():
    """
    Rota home
    ---
    responses:
      200:
        description: API ativa
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: API ativa. Use /users para operar.
    """
    return jsonify({"mensagem": "API ativa. Use /users para operar."}), 200

@app.route("/users", methods=["POST"])
def criar_usuario():
    """
    Cria um novo usuário
    ---
    tags:
      - Usuários
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: user
        description: Objeto JSON com os dados do usuário
        required: true
        schema:
          type: object
          required:
            - nome
            - email
          properties:
            nome:
              type: string
              example: João Silva
            email:
              type: string
              example: joao@email.com
    responses:
      201:
        description: Usuário criado com sucesso
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            nome:
              type: string
              example: João Silva
            email:
              type: string
              example: joao@email.com
      400:
        description: Requisição inválida
        schema:
          type: object
          properties:
            erro:
              type: string
              example: Campos 'nome' e 'email' são obrigatórios
    """
    dados = request.get_json(silent=True)
    if dados is None:
        return jsonify({"erro": "JSON inválido ou ausente"}), 400

    nome = (dados.get("nome") or "").strip()
    email = (dados.get("email") or "").strip().lower()

    if not nome or not email:
        return jsonify({"erro": "Campos 'nome' e 'email' são obrigatórios"}), 400

    if not validar_email(email):
        return jsonify({"erro": "Email inválido"}), 400

    if any(u.get("email") == email for u in usuarios):
        return jsonify({"erro": "E-mail já cadastrado"}), 400

    novo_usuario = {
        "id": gerar_id(),
        "nome": nome,
        "email": email
    }
    usuarios.append(novo_usuario)
    return jsonify(novo_usuario), 201

@app.route("/users", methods=["GET"])
def listar_usuarios():
    """
    Lista todos os usuários
    ---
    tags:
      - Usuários
    responses:
      200:
        description: Lista de usuários
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
                example: 1
              nome:
                type: string
                example: João Silva
              email:
                type: string
                example: joao@email.com
    """
    return jsonify(usuarios), 200

@app.route("/users/<int:user_id>", methods=["GET"])
def buscar_usuario(user_id):
    """
    Busca usuário por ID
    ---
    tags:
      - Usuários
    parameters:
      - in: path
        name: user_id
        type: integer
        required: true
        description: ID do usuário
    responses:
      200:
        description: Usuário encontrado
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            nome:
              type: string
              example: João Silva
            email:
              type: string
              example: joao@email.com
      404:
        description: Usuário não encontrado
        schema:
          type: object
          properties:
            erro:
              type: string
              example: Usuário não encontrado
    """
    usuario = _encontrar_usuario(user_id)
    if usuario:
        return jsonify(usuario), 200
    return jsonify({"erro": "Usuário não encontrado"}), 404

@app.route("/users/<int:user_id>", methods=["PUT"])
def atualizar_usuario(user_id):
    """
    Atualiza usuário por ID
    ---
    tags:
      - Usuários
    consumes:
      - application/json
    parameters:
      - in: path
        name: user_id
        type: integer
        required: true
        description: ID do usuário
      - in: body
        name: user
        description: Campos a atualizar (nome e/ou email)
        required: true
        schema:
          type: object
          properties:
            nome:
              type: string
              example: João Atualizado
            email:
              type: string
              example: novo@email.com
    responses:
      200:
        description: Usuário atualizado
        schema:
          type: object
      400:
        description: Requisição inválida
        schema:
          type: object
      404:
        description: Usuário não encontrado
        schema:
          type: object
    """
    dados = request.get_json(silent=True)
    if dados is None:
        return jsonify({"erro": "JSON inválido ou ausente"}), 400

    if not any(k in dados for k in ("nome", "email")):
        return jsonify({"erro": "É necessário informar ao menos 'nome' ou 'email'"}), 400

    usuario = _encontrar_usuario(user_id)
    if not usuario:
        return jsonify({"erro": "Usuário não encontrado"}), 404

    if "email" in dados:
        novo_email = (dados.get("email") or "").strip().lower()
        if not validar_email(novo_email):
            return jsonify({"erro": "Email inválido"}), 400
        if any(u.get("email") == novo_email and u["id"] != user_id for u in usuarios):
            return jsonify({"erro": "E-mail já cadastrado por outro usuário"}), 400
        usuario["email"] = novo_email

    if "nome" in dados:
        novo_nome = (dados.get("nome") or "").strip()
        if not novo_nome:
            return jsonify({"erro": "Nome inválido"}), 400
        usuario["nome"] = novo_nome

    return jsonify(usuario), 200

@app.route("/users/<int:user_id>", methods=["DELETE"])
def deletar_usuario(user_id):
    """
    Deleta usuário por ID
    ---
    tags:
      - Usuários
    parameters:
      - in: path
        name: user_id
        type: integer
        required: true
        description: ID do usuário
    responses:
      200:
        description: Usuário excluído com sucesso
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: Usuário excluído com sucesso
      404:
        description: Usuário não encontrado
        schema:
          type: object
    """
    idx = next((i for i, u in enumerate(usuarios) if u["id"] == user_id), None)
    if idx is not None:
        usuarios.pop(idx)
        return jsonify({"mensagem": "Usuário excluído com sucesso"}), 200
    return jsonify({"erro": "Usuário não encontrado"}), 404

if __name__ == "__main__":
    app.run(debug=True)