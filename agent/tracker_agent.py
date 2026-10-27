
import platform
import socket
import shutil
from datetime import datetime

import psutil


def coletar_informacoes():
    nome_pc = socket.gethostname()
    sistema = platform.system()
    versao = platform.release()

    disco = shutil.disk_usage("C:\\")
    memoria = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=1)

    return {
        "computador": nome_pc,
        "sistema": sistema,
        "versao": versao,
        "cpu_percentual": cpu,
        "ram_percentual": memoria.percent,
        "ram_total_gb": round(memoria.total / (1024 ** 3), 2),
        "disco_total_gb": round(disco.total / (1024 ** 3), 2),
        "disco_usado_gb": round(disco.used / (1024 ** 3), 2),
        "disco_livre_gb": round(disco.free / (1024 ** 3), 2),
        "horario": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    }


if __name__ == "__main__":
    print("=== TRACKER AGENT ===")

    dados = coletar_informacoes()

    for chave, valor in dados.items():
        print(f"{chave}: {valor}")
