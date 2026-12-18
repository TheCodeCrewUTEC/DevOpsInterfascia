"""Estado de una convocatoria según si hoy cae en su rango de fechas.

Abierta solo cuando hay apertura y cierre y hoy está entre las dos, inclusive.
Si el cierre ya pasó, queda Cerrada aunque falte la apertura. Sin fecha de
cierre no se abre: muchas convocatorias viejas solo tienen la de apertura.
"""

from datetime import date, datetime

from app.database.connection import get_connection
from app.services.deteccion_alertas_service import hoy_uruguay

ABIERTA = "Abierta"
CERRADA = "Cerrada"


def _fecha(valor) -> date | None:
    if valor is None or valor == "":
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor)[:10])
    except ValueError:
        return None


def estado_por_fechas(fecha_apertura, fecha_cierre, hoy: date) -> str | None:
    """Abierta si hoy está en el rango, Cerrada si el cierre ya pasó, None si no hay que cambiar."""

    apertura = _fecha(fecha_apertura)
    cierre = _fecha(fecha_cierre)

    if cierre is not None and hoy > cierre:
        return CERRADA

    if apertura is not None and cierre is not None and apertura <= hoy <= cierre:
        return ABIERTA

    return None


def mismo_estado(actual, nuevo: str) -> bool:
    texto = " ".join(str(actual or "").split()).lower()
    if nuevo == ABIERTA:
        return texto == "abierta"
    if nuevo == CERRADA:
        return texto.startswith("cerrad")
    return False


def actualizar_estados(hoy: date | None = None) -> dict:
    """Compara cada convocatoria con hoy y guarda Abierta o Cerrada cuando corresponde."""

    hoy = hoy or hoy_uruguay()
    abiertas = []
    cerradas = []
    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, titulo, estado, fecha_apertura, fecha_cierre
                    FROM convocatoria
                    WHERE fecha_apertura IS NOT NULL
                       OR fecha_cierre IS NOT NULL
                    ORDER BY id
                    """
                )
                for convocatoria_id, titulo, estado, apertura, cierre in cur.fetchall():
                    nuevo = estado_por_fechas(apertura, cierre, hoy)
                    if nuevo is None or mismo_estado(estado, nuevo):
                        continue
                    cur.execute(
                        """
                        UPDATE convocatoria
                        SET estado = %s
                        WHERE id = %s
                        """,
                        (nuevo, convocatoria_id),
                    )
                    cambio = {
                        "id": convocatoria_id,
                        "titulo": titulo,
                        "antes": estado,
                        "estado": nuevo,
                    }
                    if nuevo == ABIERTA:
                        abiertas.append(cambio)
                    else:
                        cerradas.append(cambio)
    finally:
        conn.close()

    return {
        "fecha": hoy.isoformat(),
        "abiertas": abiertas,
        "cerradas": cerradas,
    }
