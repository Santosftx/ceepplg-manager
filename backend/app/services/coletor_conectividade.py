
import time
from datetime import datetime, timezone

from app.database.connection import SessionLocal
from app.models.computador import Computador
from app.models.historico_monitoramento import HistoricoMonitoramento
from app.services.monitoramento import medir_conectividade


def executar_coleta():
    banco = SessionLocal()

    try:
        computadores = banco.query(Computador).filter(
            Computador.endereco_ip.isnot(None)
        ).all()

        for computador in computadores:
            sucesso, latencia = medir_conectividade(
                computador.endereco_ip
            )

            registro = HistoricoMonitoramento(
                computador_id=computador.id,
                data_hora=datetime.now(timezone.utc).replace(
                    tzinfo=None
                ),
                ping_sucesso=sucesso,
                latencia_ms=latencia,
                ram_disponivel_gb=None
            )

            banco.add(registro)

        banco.commit()
        print(
            f"Coleta concluída: {len(computadores)} computadores.",
            flush=True
        )

    except Exception:
        banco.rollback()
        raise

    finally:
        banco.close()


if __name__ == "__main__":
    while True:
        executar_coleta()
        time.sleep(60)
