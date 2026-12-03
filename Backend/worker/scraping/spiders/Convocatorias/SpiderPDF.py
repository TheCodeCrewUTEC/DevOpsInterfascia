import json
from pathlib import Path

import scrapy
from scrapy.http import HtmlResponse


def documentos_de(response):
    """Enlaces a pdf, doc y docx de una página de detalle.

    Es el mismo recorrido que usa el spider en vivo.
    """

    documentos = []

    for href in response.css("a::attr(href)").getall():

        href = response.urljoin(href)

        if href.lower().endswith((".pdf", ".doc", ".docx")):
            documentos.append(href)

    return documentos


def texto_del_detalle(response):
    """Texto de la ficha, el bloque `div.uk-margin.texto` de ANDE."""

    partes = [
        parte.strip()
        for parte in response.css("div.uk-margin.texto ::text").getall()
        if parte and parte.strip()
    ]
    return " ".join(partes)


def parsear_detalle_local(ruta, url):
    """Lee un HTML de detalle ya guardado. No abre la red."""

    response = HtmlResponse(
        url=url,
        body=Path(ruta).read_bytes(),
        encoding="utf-8",
    )
    return {
        "texto": texto_del_detalle(response),
        "documentos": documentos_de(response),
    }


class SpiderPDF(scrapy.Spider):
    name = "SpiderPDF"

    custom_settings = {
        "USER_AGENT": (
            "InterfasciaBot/1.0 "
            "(plataforma de innovación y vigilancia tecnológica)"
        ),
        "ROBOTSTXT_OBEY": True,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "DOWNLOAD_DELAY": 2,
    }

    def start_requests(self):

        yield from self._solicitudes()

    async def start(self):

        for solicitud in self._solicitudes():
            yield solicitud

    def _solicitudes(self):

        with open(
            "FondosInversores.json",
            encoding="utf-8"
        ) as f:

            fondos = json.load(f)

        print("Fondos:", len(fondos))

        for fondo in fondos:

            yield scrapy.Request(
                fondo["link"],
                callback=self.parse_fondo,
                meta=fondo
            )

    def parse_fondo(self, response):

        documentos = documentos_de(response)

        yield {
            "nombre": response.meta["nombre"],
            "estado": response.meta["estado"],
            "link": response.meta["link"],
            "documentos": documentos
        }