import asyncio

from app.services.estado_convocatoria_service import actualizar_estados

# psycopg2 es síncrono: corre en un hilo para no frenar el loop de arq.


async def actualizar_estados_task(ctx):
    try:
        resultado = await asyncio.to_thread(actualizar_estados)
        print(
            f"[ESTADOS] {resultado['fecha']}: "
            f"{len(resultado['abiertas'])} abiertas, "
            f"{len(resultado['cerradas'])} cerradas"
        )
        return resultado
    except Exception as e:
        print(f"[ESTADOS] Error actualizando estados: {e}")
        raise
