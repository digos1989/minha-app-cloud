import os
from flask import Flask, jsonify, request
from datetime import datetime, timezone

app = Flask(__name__)

ITENS = {}
PROCESSADOS = set()
EVENTOS_VALIDOS = []
DUPLICADOS_IGNORADOS = 0
DLQ = []


def validar_evento(dados):
    if not isinstance(dados, dict):
        return "payload JSON deve ser um objeto"
    for campo in ("event_id", "device_id", "timestamp", "temperatura_c", "umidade_pct"):
        if campo not in dados or dados[campo] is None or dados[campo] == "":
            return f"campo obrigatorio ausente ou vazio: '{campo}'"
    if not isinstance(dados["temperatura_c"], (int, float)) or isinstance(dados["temperatura_c"], bool):
        return "temperatura_c deve ser numerica"
    if not isinstance(dados["umidade_pct"], (int, float)) or isinstance(dados["umidade_pct"], bool):
        return "umidade_pct deve ser numerica"
    if not (-50.0 <= float(dados["temperatura_c"]) <= 100.0):
        return "temperatura_c fora da faixa valida [-50, 100]"
    if not (0.0 <= float(dados["umidade_pct"]) <= 100.0):
        return "umidade_pct fora da faixa valida [0, 100]"
    return None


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


@app.route("/eventos", methods=["POST"])
def ingerir_evento():
    global DUPLICADOS_IGNORADOS
    dados = request.get_json(silent=True)
    erro = validar_evento(dados)
    now = datetime.now(timezone.utc).isoformat()

    if erro:
        event_id = dados.get("event_id", "sem-id") if isinstance(dados, dict) else "sem-id"
        registro_dlq = {
            "timestamp_dlq": now,
            "event_id": event_id,
            "motivo": erro,
            "payload": dados,
        }
        DLQ.append(registro_dlq)
        print(
            f"[{now}] [DLQ] Evento invalido isolado | event_id={event_id} | motivo={erro} | total_dlq={len(DLQ)}",
            flush=True,
        )
        return jsonify({"status": "dlq", "event_id": event_id, "motivo": erro}), 422

    event_id = dados["event_id"]
    device_id = dados["device_id"]

    if event_id in PROCESSADOS:
        DUPLICADOS_IGNORADOS += 1
        print(
            f"[{now}] [IDEMPOTENTE] Evento duplicado ignorado | event_id={event_id} | device_id={device_id} | total_validos={len(EVENTOS_VALIDOS)} | duplicados_ignorados={DUPLICADOS_IGNORADOS}",
            flush=True,
        )
        return jsonify({"status": "duplicado_ignorado", "event_id": event_id}), 200

    PROCESSADOS.add(event_id)
    EVENTOS_VALIDOS.append(dados)
    print(
        f"[{now}] [PROCESSADO] event_id={event_id} | device_id={device_id} "
        f"| temp={dados['temperatura_c']}C | umid={dados['umidade_pct']}% | total_validos={len(EVENTOS_VALIDOS)}",
        flush=True,
    )
    return jsonify({"status": "processado", "event_id": event_id}), 201

@app.route("/resumo", methods=["GET"])
def resumo():
    total_validos = len(EVENTOS_VALIDOS)
    temp_media = (
        round(sum(e["temperatura_c"] for e in EVENTOS_VALIDOS) / total_validos, 2)
        if total_validos
        else None
    )
    umid_media = (
        round(sum(e["umidade_pct"] for e in EVENTOS_VALIDOS) / total_validos, 2)
        if total_validos
        else None
    )
    return (
        jsonify(
            {
                "aluno_id": "aluno-2170",
                "device_id": "sensor-2170",
                "total_recebidos": total_validos + DUPLICADOS_IGNORADOS + len(DLQ),
                "eventos_validos_processados": total_validos,
                "duplicados_ignorados": DUPLICADOS_IGNORADOS,
                "eventos_invalidos_dlq": len(DLQ),
                "temperatura_media_c": temp_media,
                "umidade_media_pct": umid_media,
                "dlq": DLQ,
            }
        ),
        200,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
