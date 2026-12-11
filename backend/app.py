from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
from backend import database
import json
import logging
from logging.handlers import RotatingFileHandler
from backend.paths import LOGS_DIR

# Criando o app
app = Flask(__name__)
app.json.ensure_ascii = False
CORS(app, origins=["http://127.0.0.1:5500", "http://localhost:5500"])

# Configurando caminho do log
LOG_PATH = LOGS_DIR / 'personal_tracker.log'

# Configurando o logger
app.logger.setLevel(logging.INFO)
handler = RotatingFileHandler(LOG_PATH, maxBytes=100000, backupCount=3, encoding='utf-8')
formato = logging.Formatter('[%(asctime)s] %(levelname)s em %(module)s: %(message)s', datefmt='%d/%m/%Y %H:%M:%S')
handler.setFormatter(formato)
app.logger.addHandler(handler)

# Rotas e funções
@app.route("/tarefas", methods=['GET'])
def listar_tarefas():
    try:
        nome_raw = request.args.get("nome")
        tags_raw = request.args.get("tags")
        
        nome = (nome_raw or "").strip()
        tags = (tags_raw or "").strip()
                
        tarefas = database.buscar_tarefas(nome=nome, tags=tags)

        if tarefas is False:
            app.logger.error("GET /tarefas: Falha no banco de dados")
            return jsonify({"erro": "Erro ao buscar tarefa"}), 500
        return jsonify(tarefas), 200
    
    except Exception:
        app.logger.exception('GET /tarefas: Não foi possível buscar as tarefas no servidor')
        return jsonify({"erro": "Erro ao buscar tarefas no banco de dados"}), 500
    

@app.route("/tarefas", methods=['POST'])
def guardar_tarefas():
    try:
        # Pega e valida a request
        dados = request.get_json(silent=True)

        if dados is None:
            app.logger.warning("POST /tarefas: Body ausente")
            return jsonify({"erro": "Body inválido: verifique Content-Type e formato JSON"}), 400
                
        if not isinstance(dados, dict):
            app.logger.warning("POST /tarefas: Body não é JSON válido")
            return jsonify({"erro": "Body deve ser um objeto JSON"}), 400

        if "nome" not in dados.keys() or "data" not in dados.keys():
            return jsonify({"erro": "Body inválido: body deve conter 'nome' e 'data'"}), 400
        
        # Validação do nome
        nome_raw = dados.get("nome", "") 
        if not isinstance(nome_raw, str):
            return jsonify({"erro": "'nome' deve ser uma string"}), 400
        
        nome = nome_raw.strip()
        if not nome:
            return jsonify({"erro": "campo 'nome' é obrigatório"}), 400

        if len(nome) > 200:
            return jsonify({"erro": "'nome' não pode ter mais que 200 caracteres"}), 400
        
        # Validação da descrição
        descricao_raw = dados.get("descricao", "")
        if not isinstance(descricao_raw, str):
            return jsonify({"erro": "'descricao' deve ser uma string"}), 400

        descricao = descricao_raw.strip()
        if len(descricao) > 200:
            return jsonify({"erro": "'descrição' não pode ter mais que 200 caracteres"}), 400

        # validação da data
        data_raw = dados.get("data", "")
        if not isinstance(data_raw, str):
            return jsonify({"erro": "'data' deve ser uma string"}), 400

        data = (data_raw or "").strip()
        if not data:
            return jsonify({"erro": "campo 'data' é obrigatório"}), 400

        try:
            datetime.strptime(data, "%Y-%m-%d")
        except ValueError:
            return jsonify({"erro": "'data' deve estar no formato 'YYYY-MM-DD'"}), 400
        
        # Transforma as tags em string
        tags = dados.get("tags", [])
        if not isinstance(tags, list):
            return jsonify({"erro": "'tags' deve ser uma lista"}), 400
        if not all(isinstance(t, str) for t in tags):
            return jsonify({"erro": "cada item de 'tags' deve ser uma string"}), 400
            
        tags_json = json.dumps(tags)

        # Status 
        concluida_raw = dados.get("concluida", False)
        if not isinstance(concluida_raw, bool):
            return jsonify({"erro": "'concluida' deve ser um booleano"}), 400
        concluida = int(concluida_raw)

        # Cria a tupla
        nova_tarefa = (
            nome, 
            descricao, 
            data, 
            tags_json, 
            concluida
        )

        # Chama o database e retorna o resultado
        if not database.salvar_tarefas([nova_tarefa]):
            app.logger.error("POST /tarefas: Os dados não foram salvos")
            return jsonify({"erro": "erro ao salvar tarefa no banco de dados"}), 500

        return jsonify({"mensagem": "Tarefa salva com sucesso"}), 201
    
    except Exception:
        app.logger.exception("POST /tarefas: Erro ao tentar salvar dados")
        return jsonify({"erro": "Erro interno ao processar requisição"}), 500


@app.route("/tarefas/<int:id>", methods=['POST'])
def alterar_estado(id):
    try:
        status_operacao =  database.alterar_estado_tarefa(id)

        if status_operacao is None:
            return jsonify({"falha": f"Nenhuma tarefa de id {id} encontrada."}), 404
        elif status_operacao is False:
            return jsonify({"erro": "Erro ao alterar estado da tarefa no banco de dados"}), 500
        else:
            return jsonify({"mensagem": f"Estado da tarefa de id {id} alterado com sucesso."}), 200
        
    except Exception:
        app.logger.exception("POST /tarefas/<int:id>: Erro ao tentar atualizar dados no banco de dados")
        return jsonify({"erro": f"Erro ao tentar atualizar dados no banco de dados"}), 500

        
@app.route("/tarefas/<int:id>", methods=['DELETE'])
def apagar_tarefa(id: int):
    try:
        status_operacao = database.excluir_tarefa(id)

        if status_operacao is None:
            return jsonify({"falha": f"Nenhuma tarefa de id {id} encontrada."}), 404
        elif status_operacao is False:
            return jsonify({"erro": "Erro ao excluir tarefa no banco de dados"}), 500
        else:
            return jsonify({"mensagem": "Tarefa excluida com sucesso"}), 200

    except Exception:
        app.logger.exception("POST /tarefas/<int:id>: Erro ao tentar apagar dados do banco de dados")
        return jsonify({"erro": "Erro ao tentar apagar tarefa do banco de dados"}), 500


if __name__ == '__main__':
    database.create_tabel()
    app.run(debug=True, port=5000)
