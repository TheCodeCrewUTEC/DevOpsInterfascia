from datetime import date

from app.services.estado_convocatoria_service import (
    ABIERTA,
    CERRADA,
    estado_por_fechas,
    mismo_estado,
)

HOY = date(2026, 12, 17)


def test_hoy_dentro_del_rango_queda_abierta():
    assert estado_por_fechas(date(2026, 12, 1), date(2026, 12, 31), HOY) == ABIERTA


def test_el_dia_de_apertura_y_el_de_cierre_siguen_abiertos():
    assert estado_por_fechas(HOY, date(2026, 12, 31), HOY) == ABIERTA
    assert estado_por_fechas(date(2026, 12, 1), HOY, HOY) == ABIERTA


def test_pasado_el_cierre_queda_cerrada():
    assert estado_por_fechas(date(2026, 10, 1), date(2026, 12, 16), HOY) == CERRADA


def test_antes_de_abrir_no_cambia():
    assert estado_por_fechas(date(2026, 12, 20), date(2027, 1, 15), HOY) is None


def test_sin_apertura_no_abre_y_un_cierre_pasado_cierra():
    assert estado_por_fechas(None, date(2026, 12, 31), HOY) is None
    assert estado_por_fechas(None, date(2026, 12, 16), HOY) == CERRADA


def test_sin_cierre_no_abre():
    assert estado_por_fechas(date(2026, 12, 1), None, HOY) is None
    assert estado_por_fechas(date(2026, 12, 20), None, HOY) is None


def test_sin_fechas_no_cambia():
    assert estado_por_fechas(None, None, HOY) is None


def test_acepta_fechas_en_texto():
    assert estado_por_fechas("2026-12-01", "2026-12-16", HOY) == CERRADA


def test_no_repite_un_estado_que_ya_coincide():
    assert mismo_estado("Abierta", ABIERTA)
    assert mismo_estado(" ABIERTA ", ABIERTA)
    assert mismo_estado("Cerrada", CERRADA)
    assert mismo_estado("Cerrado", CERRADA)
    assert not mismo_estado("Archivada", CERRADA)
    assert not mismo_estado("Cerrada", ABIERTA)
