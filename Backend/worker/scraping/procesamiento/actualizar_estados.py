"""Pasa cada convocatoria a Abierta o Cerrada según la fecha de hoy en Uruguay.

Desde Backend/:

    python worker/scraping/procesamiento/actualizar_estados.py

El worker la corre todos los días a las 7:50 (hora Uruguay), antes de los
avisos de cierre.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

BACKEND = Path(__file__).resolve().parents[3]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

load_dotenv(BACKEND / ".env")
load_dotenv(BACKEND.parent / ".env")

# Backend/.env apunta al puerto del host; dentro de Docker DB_HOST ya es "db".
if os.getenv("DB_HOST", "127.0.0.1") in ("127.0.0.1", "localhost"):
    os.environ["DB_PORT"] = os.getenv("DB_PORT_PUBLICADO", "5433")

from app.services.estado_convocatoria_service import actualizar_estados  # noqa: E402


def main():
    resultado = actualizar_estados()
    print(f"Fecha: {resultado['fecha']}")
    for cambio in resultado["abiertas"] + resultado["cerradas"]:
        print(f"{cambio['id']} | {cambio['antes']} → {cambio['estado']} | {cambio['titulo']}")
    print(
        f"Actualizadas: {len(resultado['abiertas'])} abiertas, "
        f"{len(resultado['cerradas'])} cerradas"
    )


if __name__ == "__main__":
    main()
