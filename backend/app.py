from flask import Flask, jsonify, request
from flask_cors import CORS
import database
import json

app = Flask(__name__)
CORS(app)

@app.route("/tarefas", methods=['GET'])
def listar_tarefas():
    nome = request.args.get("nome")
    tags = request.args.get("tags")

    tarefas = database.buscar_tarefas(nome=nome, tags=tags)

    return jsonify(tarefas)
    #return jsonify({"nome": "jhon", "idade": 21})

@app.route("/tarefas", methods=['POST'])
def guardar_tarefas():
    dados = request.get_json()

    try:
        tags_json = json.dumps(dados.get('tags', []))

        nova_tarefa = (
            dados['nome'], 
            dados.get('descricao', ''), 
            dados['data'], 
            tags_json, 
            int(dados.get('concluida', False))
        )

        database.salvar_tarefas([nova_tarefa])
        return jsonify({"mensagem": "Tarefa salva com sucesso"}), 201

    except Exception as erro:
        return jsonify({"Erro": str(erro)}), 400

@app.route("/tarefas/<int:id>", methods=['POST'])
def alterar_estado(id):
    try:
        sucesso =  database.alterar_estado_tarefa(id)
        if sucesso:
            return jsonify({"mensagem": "Estado alterado como sucesso"}), 200
        else:
            return jsonify({"falha": "Não foi possível alterar estado da tarefa"}), 500

    except Exception as erro:
        return jsonify({"erro": str(erro)}), 400

@app.route("/tarefas/<int:id>", methods=['DELETE'])
def apagar_tarefa(id: int):
    try:
        sucesso = database.excluir_tarefa(id)
        if sucesso:
            return jsonify({"mensagem": "Tarefa excluida com sucesso"}), 200
        else:
            return jsonify({"falha": "Erro ao excluir tarefa"}), 500
    except Exception as erro:
        return jsonify({"erro": str(erro)}), 400

if __name__ == '__main__':
    database.create_tabel()
    app.run(debug=True, port=5000)