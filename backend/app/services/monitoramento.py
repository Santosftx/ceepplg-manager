import re
import subprocess


def medir_conectividade(endereco_ip):
    if not endereco_ip:
        return False, None

    try:
        resultado = subprocess.run(
            ["ping", "-n", "-c", "1", "-W", "2", endereco_ip],
            capture_output=True,
            text=True,
            timeout=4,
            check=False
        )

        if resultado.returncode != 0:
            return False, None

        correspondencia = re.search(
            r"time[=<]([\d.,]+)\s*ms",
            resultado.stdout
        )

        if correspondencia:
            latencia = float(
                correspondencia.group(1).replace(",", ".")
            )
            return True, latencia

        return True, None

    except (subprocess.TimeoutExpired, OSError, ValueError):
        return False, None
