from flask import Flask, jsonify, request

app = Flask(__name__)
ITENS = {}

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "aluno_id": "aluno-2170"}), 200

@app.route("/itens/<item_id>", methods=["PUT"])
def upsert_item(item_id):
    dados = request.get_json(silent=True) or {}
    if "nome" not in dados:
        return jsonify({"erro": "campo 'nome' obrigatorio"}), 400
    ITENS[item_id] = {"id": item_id, "nome": dados["nome"]}
    return jsonify(ITENS[item_id]), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
