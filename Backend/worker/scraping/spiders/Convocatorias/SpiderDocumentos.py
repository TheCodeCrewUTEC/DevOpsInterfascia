import json
import scrapy
from pathlib import Path
from docling.document_converter import DocumentConverter


def texto_de_archivo(ruta, converter=None):
    """Markdown de un PDF o DOCX ya guardado en disco.

    Es el mismo DocumentConverter que usa el spider después de la descarga.
    """

    if converter is None:
        converter = DocumentConverter()

    resultado = converter.convert(str(ruta))
    return resultado.document.export_to_markdown()


class SpiderDocumentos(scrapy.Spider):
    name = "SpiderDocumentos"

    custom_settings = {
        "USER_AGENT": (
            "InterfasciaBot/1.0 "
            "(plataforma de innovación y vigilancia tecnológica)"
        ),
        "ROBOTSTXT_OBEY": True,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "DOWNLOAD_DELAY": 2,
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.converter = DocumentConverter()

    def start_requests(self):

        yield from self._solicitudes()

    async def start(self):

        for solicitud in self._solicitudes():
            yield solicitud

    def _solicitudes(self):

        with open(
            "FondosConDocumentos.json",
            encoding="utf-8"
        ) as f:

            fondos = json.load(f)

        for fondo in fondos:

            for documento in fondo["documentos"]:

                yield scrapy.Request(
                    documento,
                    callback=self.parse_documento,
                    headers={"Referer": fondo["link"]},
                    meta={
                        "nombre": fondo["nombre"],
                        "estado": fondo["estado"],
                        "link": fondo["link"]
                    }
                )

    def parse_documento(self, response):

        try:

            # Guardar temporalmente el documento
            extension = Path(response.url).suffix or ".pdf"

            archivo_temporal = (
                Path("temp_documento") / f"documento{extension}"
            )

            archivo_temporal.parent.mkdir(
                exist_ok=True
            )

            archivo_temporal.write_bytes(response.body)

            texto = texto_de_archivo(
                archivo_temporal,
                self.converter,
            )

            yield {
                "nombre": response.meta["nombre"],
                "estado": response.meta["estado"],
                "link_fondo": response.meta["link"],
                "documento": response.url,
                "texto": texto
            }

        except Exception as e:

            yield {
                "nombre": response.meta["nombre"],
                "documento": response.url,
                "error": str(e)
            }