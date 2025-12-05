from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import bd
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Permite requisições do frontend

@app.route('/api/cadastrar-usuario', methods=['POST'])
def cadastrar_usuario():
    try:
        # Recebe os dados do formulário
        dados = request.get_json()
        print(dados)
        bd.cadastro_bd(dados["nome"],dados["email"],dados["senha"],dados["papel_usuario"])
        # retorna uma resposta de sucesso, exibindo no console do browser
        return jsonify({"success": True, "message": "Cadastro efetuado com sucesso!"})
    except Exception as e:
        print(f"Erro ao efetuar cadastro: {e}")
        return jsonify({"success": False, "message": "Erro ao efetuar cadastro."}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        dados = request.get_json()
        consulta = bd.login_db(dados["email"],dados["senha"])
        if consulta != False:
            print("Usuário cadastrado.")
        else:
            print("Usuário não encontrado.")
        return jsonify({"success": True, "message": "Login efetuado com sucesso!"})
    except Exception as e:
        print(f"Erro ao efetuar login: {e}")
        return jsonify({"success": False, "message": "Erro ao efetuar login."}), 500

### ACOMPANHAMENTOS
@app.route('/api/acompanhamentos', methods=['GET'])
def acompanhamento():
    email = request.args.get('email')
    return jsonify(bd.acompanhamento_db(email))

@app.route('/api/novo_acompanhamento', methods=['POST'])
def novo_acompanhamento():
    try:
        # Recebe os dados do formulário
        dados = request.get_json()
        print(dados)
        bd.novo_pedido(dados["municipio"],dados["uf"],dados["user"])
        # retorna uma resposta de sucesso, exibindo no console do browser
        return jsonify({"success": True, "message": "Cadastro efetuado com sucesso!"})
    except Exception as e:
        print(f"Erro ao efetuar cadastro: {e}")
        return jsonify({"success": False, "message": "Erro ao efetuar cadastro."}), 500

@app.route('/api/atualizar-status', methods=['PUT'])
def atualizar_status():
    try:
        # recebe os dados para atualização
        dados = request.get_json()
        print(dados)
        id_pedido = dados["id_pedido"]

        print(id_pedido)
        
        if not id_pedido:
            return jsonify({"success": False, "message": "ID do pedido não fornecido."}), 400
        
        # chama a função do banco para atualizar o status
        bd.atualizar_status_pedido(id_pedido)
        
        return jsonify({"success": True, "message": "Status atualizado com sucesso!"})
    except Exception as e:
        print(f"Erro ao atualizar status: {e}")
        return jsonify({"success": False, "message": "Erro ao atualizar status."}), 500

@app.route('/api/deletar-pedido/<int:id_pedido>', methods=['DELETE'])
def deletar_pedido(id_pedido):
    try:
        print(f"Recebendo solicitação para deletar pedido ID: {id_pedido}")
        
        if not id_pedido:
            return jsonify({"success": False, "message": "ID do pedido não fornecido."}), 400
        
        # Chama a função do banco para deletar o pedido
        resultado = bd.deletar_pedido_db(id_pedido)
        
        if resultado:
            return jsonify({"success": True, "message": "Pedido deletado com sucesso!"})
        else:
            return jsonify({"success": False, "message": "Não foi possível deletar o pedido."}), 400
            
    except Exception as e:
        print(f"Erro ao deletar pedido: {e}")
        return jsonify({"success": False, "message": "Erro ao deletar pedido."}), 500

# OU esta versão alternativa que recebe JSON:
@app.route('/api/deletar-pedido', methods=['DELETE'])
def deletar_pedido_json():
    try:
        dados = request.get_json()
        print(f"Dados recebidos para deletar: {dados}")
        
        if not dados or "id_pedido" not in dados:
            return jsonify({"success": False, "message": "ID do pedido não fornecido."}), 400
        
        id_pedido = dados["id_pedido"]
        
        # Chama a função do banco para deletar o pedido
        resultado = bd.deletar_pedido_db(id_pedido)
        
        if resultado:
            return jsonify({"success": True, "message": "Pedido deletado com sucesso!"})
        else:
            return jsonify({"success": False, "message": "Não foi possível deletar o pedido."}), 400
            
    except Exception as e:
        print(f"Erro ao deletar pedido: {e}")
        return jsonify({"success": False, "message": "Erro ao deletar pedido."}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5500)