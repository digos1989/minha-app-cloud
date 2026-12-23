# Arquivo: simulador_iot.py
import json
import random
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone

DEVICE_ID = "sensor-2170"
API_URL = "http://localhost:8080/eventos"


def gerar_evento():
    return {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperatura_c": round(random.uniform(18.0, 42.0), 2),
        "umidade_pct": round(random.uniform(30.0, 85.0), 1),
    }


def enviar_evento(rotulo, evento):
    body = json.dumps(evento).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json", "X-Aluno-ID": "aluno-2170"},
        method="POST",
    )
    now = datetime.now(timezone.utc).isoformat()
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            resp_body = resp.read().decode("utf-8")
            print(f"[{now}] [INGESTAO] {rotulo} | HTTP {resp.status} | "
            f"payload={json.dumps(evento)} | resposta={resp_body}", flush=True)
    except urllib.error.HTTPError as e:
        resp_body = e.read().decode("utf-8")
        print(f"[{now}] [INGESTAO] {rotulo} | HTTP {e.code} | "
        f"payload={json.dumps(evento)} | resposta={resp_body}", flush=True)


if __name__ == "__main__":
    eventos_validos = [gerar_evento() for _ in range(5)]

    # 5 eventos validos
    for i, ev in enumerate(eventos_validos, start=1):
        enviar_evento(f"VALIDO-{i}", ev)
        time.sleep(0.5)

    # 1 evento duplicado proposital (mesmo event_id do primeiro evento)
    duplicado = dict(eventos_validos[0])
    enviar_evento("DUPLICADO-PROPOSITAL", duplicado)
    time.sleep(0.5)

    # 1 evento invalido proposital (temperatura nao numerica e umidade ausente)
    invalido = {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperatura_c": "ERRO_SENSOR",
    }
    enviar_evento("INVALIDO-PROPOSITAL", invalido)
