"""Ingesta local de una ficha real de ANDE, sin red y sin Qwen.

El listado sale de ande_convocatorias_v1.html. El detalle de Bienes Públicos
Sectoriales 2026 sale del HTML guardado. Cada enlace a PDF o DOCX de esa ficha
se convierte con el mismo DocumentConverter de SpiderDocumentos, leyendo el
archivo local cuyo nombre coincide con el de la URL. Los chunks y embeddings
los escribe embedding.procesar_fondo.
"""

import importlib.util
import os
import re
import sys
import time
from pathlib import Path

import psycopg2
import pytest
import requests

os.environ["DB_PORT_PUBLICADO"] = "5434"
os.environ["POSTGRES_DB"] = "interfascia_test"
os.environ["POSTGRES_USER"] = "interfascia_test"
os.environ["POSTGRES_PASSWORD"] = "interfascia_test_local_2026"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_DATASETS_OFFLINE"] = "1"

RAIZ = Path(__file__).resolve().parents[2]
SPIDERS = RAIZ / "Backend" / "worker" / "scraping" / "spiders" / "Convocatorias"
FIXTURE_LISTADO = RAIZ / "Backend" / "tests" / "fixtures" / "ande_convocatorias_v1.html"
FIXTURE_DETALLE = (
    RAIZ / "Backend" / "tests" / "fixtures" / "ande_detalle_bienes_publicos_2026.html.html"
)
CARPETA_DOCUMENTOS = (
    RAIZ / "Backend" / "tests" / "fixtures" / "documentos" / "Bases_Bienes_Publicos_2026"
)
TITULO = "Bienes Públicos Sectoriales 2026"

sys.path.insert(0, str(SPIDERS))
from fondosspyder import parsear_html_local  # noqa: E402
from SpiderPDF import parsear_detalle_local  # noqa: E402


def cargar(ruta, nombre):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def conectar():
    conn = psycopg2.connect(
        host="127.0.0.1",
        port=5434,
        dbname="interfascia_test",
        user="interfascia_test",
        password="interfascia_test_local_2026",
    )
    with conn.cursor() as cur:
        cur.execute("SELECT current_database(), current_user")
        base, usuario = cur.fetchone()
    if base != "interfascia_test" or usuario != "interfascia_test":
        conn.close()
        raise RuntimeError(f"La conexión no es la base de prueba ({base}, {usuario}).")
    return conn


def archivo_de_enlace(url):
    nombre = Path(url.split("?")[0]).name
    exacto = CARPETA_DOCUMENTOS / nombre
    if exacto.is_file():
        return exacto
    # La carta aval está publicada como .docx y el fixture local es .pdf.
    for extension in (".pdf", ".docx", ".doc"):
        candidato = CARPETA_DOCUMENTOS / f"{Path(nombre).stem}{extension}"
        if candidato.is_file():
            return candidato
    return exacto


def compactar(texto):
    return " ".join(texto.split())


def fragmento_del_texto(texto):
    plano = compactar(texto)
    if len(plano) <= 80:
        return plano
    return plano[20:80]


def leer_fuentes():
    listado = parsear_html_local(FIXTURE_LISTADO)
    tarjeta = next(item for item in listado if item["nombre"] == TITULO)
    detalle = parsear_detalle_local(FIXTURE_DETALLE, tarjeta["link"])
    pares = [(url, archivo_de_enlace(url)) for url in detalle["documentos"]]
    assert len(pares) == 5
    faltantes = [f"{url} -> {ruta.name}" for url, ruta in pares if not ruta.is_file()]
    assert not faltantes, (
        "Faltan los archivos locales que corresponden a los enlaces del HTML:\n"
        + "\n".join(faltantes)
    )

    from SpiderDocumentos import texto_de_archivo
    from docling.document_converter import DocumentConverter

    convertidor = DocumentConverter()
    textos = {}
    for url, ruta in pares:
        texto = texto_de_archivo(ruta, convertidor)
        assert texto and texto.strip(), ruta.name
        textos[url] = texto
    return listado, tarjeta, detalle, textos


def guardar_fuentes(cur, embedding, listado, tarjeta, detalle, textos):
    cur.execute("SELECT current_database(), current_user")
    base, usuario = cur.fetchone()
    assert base == "interfascia_test" and usuario == "interfascia_test"
    cur.execute(
        "TRUNCATE TABLE chunk, documento, convocatoria RESTART IDENTITY CASCADE"
    )
    for fondo in listado:
        embedding.obtener_convocatoria_id(cur, fondo)
    cur.execute(
        "SELECT id FROM convocatoria WHERE titulo = %s",
        (TITULO,),
    )
    convocatoria_id = cur.fetchone()[0]
    embedding.procesar_fondo(
        cur,
        {
            "nombre": tarjeta["nombre"],
            "estado": tarjeta["estado"],
            "link": tarjeta["link"],
            "documento": tarjeta["link"],
            "texto": detalle["texto"],
        },
    )
    for url, texto in textos.items():
        generados = embedding.procesar_fondo(
            cur,
            {
                "nombre": tarjeta["nombre"],
                "estado": tarjeta["estado"],
                "link": tarjeta["link"],
                "documento": url,
                "texto": texto,
            },
        )
        assert generados > 0, url
    return convocatoria_id


def convocatoria_lista(cur):
    """La ingesta local ya hecha: seis documentos, cada uno con chunks de 384."""

    cur.execute("SELECT id FROM convocatoria WHERE titulo = %s", (TITULO,))
    fila = cur.fetchone()
    if fila is None:
        return None
    convocatoria_id = fila[0]
    cur.execute(
        "SELECT count(*) FROM documento WHERE convocatoria_id = %s",
        (convocatoria_id,),
    )
    if cur.fetchone()[0] != 6:
        return None
    cur.execute(
        """
        SELECT d.id
        FROM documento d
        WHERE d.convocatoria_id = %s
          AND NOT EXISTS (
              SELECT 1
              FROM chunk ch
              WHERE ch.documento_id = d.id
                AND ch.contenido <> ''
                AND ch.embedding IS NOT NULL
                AND vector_dims(ch.embedding) = 384
          )
        """,
        (convocatoria_id,),
    )
    if cur.fetchall():
        return None
    return convocatoria_id


def exigir_ollama(url, modelo):
    try:
        respuesta = requests.get(f"{url}/api/tags", timeout=5)
        respuesta.raise_for_status()
    except requests.RequestException as exc:
        pytest.fail(f"Ollama no está disponible en {url}: {exc}")
    instalados = [item.get("name", "") for item in respuesta.json().get("models", [])]
    if modelo not in instalados:
        pytest.fail(
            f"Ollama no tiene el modelo {modelo}. "
            f"Modelos instalados: {', '.join(instalados) or 'ninguno'}."
        )


def palabras(texto):
    return set(re.findall(r"[a-záéíóúñü]{5,}", compactar(texto).lower()))


def anclada_en_los_documentos(campo, valor, corpus, pregunta):
    """La respuesta tiene que estar hecha con palabras de los documentos."""

    assert valor and str(valor).strip() and str(valor).strip().lower() != "null", campo
    bajo = compactar(str(valor)).lower()
    # El prompt de requisitos muestra "Requisito 1" como formato.
    # Se descarta solo cuando no queda contenido detrás de esas etiquetas.
    sin_rotulos = re.sub(r"requisito\s+\d+\s*:?", " ", bajo)
    if compactar(sin_rotulos) in {"", "null", "nombre de la institución"}:
        raise AssertionError((campo, valor))
    propias = palabras(sin_rotulos) - palabras(pregunta)
    assert len(propias) >= 4, (campo, valor)
    comunes = propias & corpus
    proporcion = len(comunes) / len(propias)
    assert proporcion >= 0.5, (
        campo,
        f"{proporcion:.0%} de las palabras aparecen en los documentos",
        sorted(propias - corpus),
        valor,
    )


def test_ingesta_local_de_bienes_publicos():
    listado, tarjeta, detalle, textos = leer_fuentes()
    assert "desde el 30 de septiembre de 2026" in detalle["texto"]
    assert "hasta el 30 de noviembre de 2026" in detalle["texto"]
    assert "$U 8.000.000" in detalle["texto"]

    embedding = cargar(
        RAIZ / "Backend" / "worker" / "scraping" / "procesamiento" / "embedding.py",
        "embedding_ingesta_local",
    )
    extractor = cargar(
        RAIZ / "Backend" / "worker" / "scraping" / "procesamiento" / "extraer_convocatorias.py",
        "extraer_ingesta_local",
    )
    consultas = []
    extractor.consultar_qwen = lambda *args, **kwargs: consultas.append(args) or {
        "respuesta": None
    }

    conn = conectar()
    try:
        with conn.cursor() as cur:
            convocatoria_id = guardar_fuentes(
                cur, embedding, listado, tarjeta, detalle, textos
            )

            cur.execute(
                """
                SELECT id, titulo, estado, institucion, fecha_apertura, fecha_cierre,
                       descripcion, beneficiarios, requisitos, financiamiento
                FROM convocatoria
                WHERE id = %s
                """,
                (convocatoria_id,),
            )
            fila = cur.fetchone()
            extractor.procesar_convocatoria(cur, fila)
            cur.execute(
                """
                SELECT titulo, estado, fuente, institucion, fecha_apertura, fecha_cierre,
                       descripcion, beneficiarios, requisitos, financiamiento
                FROM convocatoria
                WHERE id = %s
                """,
                (convocatoria_id,),
            )
            guardada = cur.fetchone()
            cur.execute("SELECT count(*) FROM convocatoria")
            total = cur.fetchone()[0]
            cur.execute(
                """
                SELECT d.url, count(ch.id),
                       bool_and(ch.contenido <> ''),
                       bool_and(ch.embedding IS NOT NULL),
                       bool_and(vector_dims(ch.embedding) = 384),
                       string_agg(ch.contenido, ' ')
                FROM documento d
                JOIN chunk ch ON ch.documento_id = d.id
                WHERE d.convocatoria_id = %s
                GROUP BY d.url
                """,
                (convocatoria_id,),
            )
            por_documento = cur.fetchall()
        conn.commit()
    finally:
        conn.close()

    assert total == len(listado) == 12
    assert guardada[0] == TITULO
    assert guardada[1] == "Abierta"
    assert guardada[2] == tarjeta["link"]
    assert guardada[4].isoformat() == "2026-09-30"
    assert guardada[5].isoformat() == "2026-11-30"
    assert int(guardada[9]) == 8_000_000
    assert guardada[3] == "Agencia Nacional de Desarrollo (ANDE)"
    assert guardada[6] is None
    assert guardada[7] is None
    assert guardada[8] is None

    assert len(por_documento) == 6
    contenido = {url: texto for url, *_resto, texto in (
        (fila[0], fila[5]) for fila in por_documento
    )}
    for url, cantidad, texto_ok, embedding_ok, dimension_ok, _texto in por_documento:
        assert cantidad > 0, url
        assert texto_ok, url
        assert embedding_ok, url
        assert dimension_ok, url
        if url in textos:
            assert fragmento_del_texto(textos[url]) in compactar(contenido[url])

    marcas = ("requisito", "evaluaci", "postulaci", "sector")
    unido = " ".join(textos.values()).lower()
    guardado = " ".join(contenido[url] for url in textos).lower()
    for marca in marcas:
        if marca in unido:
            assert marca in guardado


def test_ingesta_qwen_bienes_publicos():
    """La misma ingesta local, con consultar_qwen real contra Ollama."""

    os.environ["OLLAMA_URL"] = "http://127.0.0.1:11434"
    extractor = cargar(
        RAIZ / "Backend" / "worker" / "scraping" / "procesamiento" / "extraer_convocatorias.py",
        "extraer_ingesta_qwen",
    )
    extractor.OLLAMA_URL = "http://127.0.0.1:11434"
    exigir_ollama(extractor.OLLAMA_URL, extractor.QWEN_MODEL)
    assert extractor.consultar_qwen.__name__ == "consultar_qwen"

    conn = conectar()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user")
            base, usuario = cur.fetchone()
            assert base == "interfascia_test" and usuario == "interfascia_test"
            convocatoria_id = convocatoria_lista(cur)
            if convocatoria_id is None:
                listado, tarjeta, detalle, textos = leer_fuentes()
                embedding = cargar(
                    RAIZ / "Backend" / "worker" / "scraping" / "procesamiento" / "embedding.py",
                    "embedding_ingesta_qwen",
                )
                convocatoria_id = guardar_fuentes(
                    cur, embedding, listado, tarjeta, detalle, textos
                )
            cur.execute(
                """
                UPDATE convocatoria
                SET descripcion = NULL, beneficiarios = NULL, requisitos = NULL
                WHERE id = %s
                """,
                (convocatoria_id,),
            )
            cur.execute(
                """
                SELECT id, titulo, estado, institucion, fecha_apertura, fecha_cierre,
                       descripcion, beneficiarios, requisitos, financiamiento
                FROM convocatoria
                WHERE id = %s
                """,
                (convocatoria_id,),
            )
            fila = cur.fetchone()
            inicio = time.perf_counter()
            extractor.procesar_convocatoria(cur, fila)
            segundos = time.perf_counter() - inicio
            cur.execute(
                """
                SELECT descripcion, beneficiarios, requisitos
                FROM convocatoria
                WHERE id = %s
                """,
                (convocatoria_id,),
            )
            descripcion, beneficiarios, requisitos = cur.fetchone()
            cur.execute(
                """
                SELECT string_agg(ch.contenido, ' ')
                FROM chunk ch
                JOIN documento d ON d.id = ch.documento_id
                WHERE d.convocatoria_id = %s
                """,
                (convocatoria_id,),
            )
            corpus_texto = cur.fetchone()[0]
        conn.commit()
    finally:
        conn.close()

    print(f"QWEN_SEGUNDOS {segundos:.1f}")
    print("DESCRIPCION", descripcion)
    print("BENEFICIARIOS", beneficiarios)
    print("REQUISITOS", requisitos)

    corpus = palabras(corpus_texto)
    campos = {
        "descripcion": descripcion,
        "beneficiarios": beneficiarios,
        "requisitos": requisitos,
    }
    for campo, valor in campos.items():
        anclada_en_los_documentos(
            campo,
            valor,
            corpus,
            extractor.CAMPOS[campo]["pregunta"],
        )
    assert len({compactar(str(valor)) for valor in campos.values()}) == 3
