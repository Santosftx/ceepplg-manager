

import json
import os
import platform
import shutil
import socket
import ssl
import urllib.error
import urllib.request
import time

import psutil

from pathlib import Path


def carregar_configuracao():
    caminho = Path(
        os.getenv(
            "TRACKER_CONFIG_PATH",
            r"C:\ProgramData\TrackerPLG\agent.conf"
        )
    )

    if not caminho.is_file():
        return

    with caminho.open("r", encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            linha = linha.strip()

            if not linha or linha.startswith("#"):
                continue

            nome, separador, valor = linha.partition("=")

            if separador and nome.strip().startswith("TRACKER_"):
                os.environ.setdefault(nome.strip(), valor.strip())


carregar_configuracao()

API_URL = os.getenv(
    "TRACKER_API_URL",
    "https://10.0.11.230/api/agentes/heartbeat"
)


def coletar_informacoes():
    disco = shutil.disk_usage("C:\\")
    memoria = psutil.virtual_memory()

    return {
        "computador": socket.gethostname(),
        "laboratorio": os.getenv("TRACKER_LABORATORIO", "LAB-TESTE"),
        "sistema_operacional": (
            f"{platform.system()} {platform.release()}"
        ),
        "cpu_percentual": psutil.cpu_percent(interval=1),
        "ram_percentual": memoria.percent,
        "ram_total_gb": round(memoria.total / (1024 ** 3), 2),
        "ram_disponivel_gb": round(memoria.available / (1024 ** 3), 2),
        "disco_total_gb": round(disco.total / (1024 ** 3), 2),
        "disco_usado_gb": round(disco.used / (1024 ** 3), 2),
        "disco_livre_gb": round(disco.free / (1024 ** 3), 2),
        "sessao_ativa": True
    }


def enviar_informacoes(dados):
    chave = os.getenv("TRACKER_AGENT_KEY")
    certificado = os.getenv("TRACKER_CERT_PATH")

    if not chave or not certificado:
        print("Configure TRACKER_AGENT_KEY e TRACKER_CERT_PATH.")
        return

    contexto = ssl.create_default_context(cafile=certificado)

    requisicao = urllib.request.Request(
        API_URL,
        data=json.dumps(dados).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Tracker-Agent-Key": chave
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            requisicao, context=contexto, timeout=10
        ) as resposta:
            print("HTTP:", resposta.status)
            print(resposta.read().decode("utf-8"))
    except urllib.error.HTTPError as erro:
        print("Erro HTTP:", erro.code)
    except (urllib.error.URLError, TimeoutError, OSError) as erro:
        print("Falha na comunicação:", type(erro).__name__)


if __name__ == "__main__":
    print("=== TRACKER AGENT ===")

    automatico = os.getenv("TRACKER_AUTO", "0") == "1"

    try:
        while True:
            dados = coletar_informacoes()
            enviar_informacoes(dados)

            if not automatico:
                break

            print("Próxima coleta em 60 segundos...")
            time.sleep(60)

    except KeyboardInterrupt:
        print("\nMonitoramento encerrado.")