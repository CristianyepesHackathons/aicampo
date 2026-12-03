"""T10: borrador de la memoria anual (anexo VII de la Orden de 17 oct 2023), .xlsx real."""
from datetime import date, datetime, timezone

import pytest
from openpyxl import load_workbook
from diario.almacen import Almacen
from diario.clima import clima_mensual_siar
from diario.memoria import generar_memoria_xlsx

T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def ficha(fecha, capturas=8, dias=1, parcela=12, **extra):
    return {"actividad": "visita", "fecha_grabacion": fecha, "nombre": "Juan", "nif": "X", "sexo": "H",
            "telefono": "6", "municipio": "Don Benito", "poligono": 5, "parcela": parcela, "recinto": 1,
            "cultivo": "olivar", "variedad": "picual", "superficie_ha": 3.5, "motivo": "m", "diagnostico": "d",
            "recomendacion": "r", "tiempo_min": 10, "requiere_firma": False, "plaga": "mosca del olivo",
            "trampa_id": "MP-1", "capturas": capturas, "dias_exposicion": dias, **extra}


@pytest.fixture
def alm(tmp_path):
    a = Almacen(tmp_path / "d.sqlite")
    for i, f in enumerate([ficha("2026-09-07T10:00:00+02:00", 4, 2), ficha("2026-09-08T10:00:00+02:00", 6, 1),
                           ficha("2026-09-15T10:00:00+02:00", 9, 3), ficha("2025-09-07T10:00:00+02:00", 50, 1),
                           ficha("2026-10-01T10:00:00+02:00", None, None)]):
        a.confirmar_ficha(a.guardar_ficha("T1", f, mensaje_id=f"m{i}", ahora=T0), "T1")
    a.guardar_ficha("T1", ficha("2026-09-09T10:00:00+02:00", 99, 1), mensaje_id="borrador", ahora=T0)
    a.guardar_ficha("T2", ficha("2026-09-09T10:00:00+02:00", 77, 1), mensaje_id="otro", ahora=T0)
    yield a
    a.cerrar()


def hoja(ruta, nombre):
    return [list(r) for r in load_workbook(ruta)[nombre].iter_rows(values_only=True)]


def test_conteos_semanales_solo_del_anio_tecnico_y_confirmadas(alm, catalogo_juan, tmp_path):
    # KILLS: mezclar otro año, otro técnico o borradores en la gráfica oficial
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2026, tmp_path / "m.xlsx", clima=None, motivo_sin_clima="x")
    filas = hoja(ruta, "4.4 Conteos")
    assert filas[0][:4] == ["Semana ISO", "Plaga", "Nº conteos", "Media capturas/trampa/día"]
    datos = {(f[0], f[1]): (f[2], f[3]) for f in filas[1:] if f[0]}
    # semana 37: tasas 4/2=2 y 6/1=6 → media 4 ; semana 38: 9/3=3
    assert datos == {("2026-W37", "mosca del olivo"): (2, 4.0), ("2026-W38", "mosca del olivo"): (1, 3.0)}
    assert load_workbook(ruta)["4.4 Conteos"]._charts, "falta la gráfica (apartado 9.2)"


def test_libro_de_visitas_del_anio(alm, catalogo_juan, tmp_path):
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2026, tmp_path / "m.xlsx", clima=None, motivo_sin_clima="x")
    filas = hoja(ruta, "7 Libro de visitas")
    assert len(filas) == 1 + 4  # cabecera + 4 confirmadas de 2026 (la de 2025 y los borradores fuera)


def test_resumen_socios_desagregados_y_borrador(alm, catalogo_juan, tmp_path):
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2026, tmp_path / "m.xlsx", clima=None, motivo_sin_clima="x")
    r = {f[0]: f[1] for f in hoja(ruta, "Resumen") if f[0]}
    assert "BORRADOR" in str(hoja(ruta, "Resumen")[0][0])
    assert r["Socios (total)"] == 3 and r["Socios hombres"] == 2 and r["Socios mujeres"] == 1
    assert r["Superficie total (ha)"] == 9.5 and r["Visitas confirmadas"] == 4 and r["Visitas con conteo"] == 3
    assert any("5. Medidas" in str(f[0]) for f in hoja(ruta, "Resumen"))  # apartados que completa el técnico


def test_socio_con_dos_parcelas_cuenta_una_vez(escribir_catalogo, alm, tmp_path):
    # KILLS: contar parcelas como socios (anexo VII 1.2 pide integrantes)
    from diario.catalogo import cargar_catalogo
    cat = cargar_catalogo(escribir_catalogo("""
        S1,Juan,X,6,H,Don Benito,5,12,1,olivar,picual,3.5,
        S1,Juan,X,6,H,Don Benito,5,14,1,olivar,picual,1.5,
    """))
    ruta = generar_memoria_xlsx(alm, "T1", cat, 2026, tmp_path / "m.xlsx", clima=None, motivo_sin_clima="x")
    r = {f[0]: f[1] for f in hoja(ruta, "Resumen") if f[0]}
    assert r["Socios (total)"] == 1 and r["Superficie total (ha)"] == 5.0


def test_sin_clima_la_hoja_lo_dice(alm, catalogo_juan, tmp_path):
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2026, tmp_path / "m.xlsx", clima=None,
                                motivo_sin_clima="falta SIAR_TOKEN")
    assert "falta SIAR_TOKEN" in str(hoja(ruta, "3 Clima"))


def test_clima_mensual_en_la_hoja(alm, catalogo_juan, tmp_path):
    clima = {1: {"temp_media": 8.5, "precip": 40.2, "dias": 31}, 2: {"temp_media": None, "precip": None, "dias": 3}}
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2026, tmp_path / "m.xlsx", clima=clima, motivo_sin_clima=None)
    filas = hoja(ruta, "3 Clima")
    assert filas[0] == ["Mes", "Temperatura media (°C)", "Precipitación (mm)", "Días con dato"]
    assert filas[1] == [1, 8.5, 40.2, 31] and filas[2] == [2, "sin datos", "sin datos", 3]


def test_anio_sin_visitas_no_sale_vacio(alm, catalogo_juan, tmp_path):
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2030, tmp_path / "m.xlsx", clima=None, motivo_sin_clima="x")
    assert "Sin" in str(hoja(ruta, "4.4 Conteos")) and "Sin" in str(hoja(ruta, "7 Libro de visitas"))


# --- clima mensual desde SiAR ---
def _dia(f, t, p):
    return {"Fecha": f, "TempMedia": t, "Precipitacion": p}


def test_clima_mensual_agrega_por_mes_y_hasta_ayer():
    urls = []
    datos = [_dia(f"2026-01-{d:02d}T00:00:00", 10.0, 1.0) for d in range(1, 32)] + \
            [_dia("2026-02-01T00:00:00", 20.0, None), _dia("2026-02-02T00:00:00", None, 2.5)]
    c = clima_mensual_siar("BA01", 2026, hoy=date(2026, 2, 3), token="tk",
                           http_get=lambda u: urls.append(u) or {"datos": datos})
    assert "FechaInicial=2026-01-01" in urls[0] and "FechaFinal=2026-02-02" in urls[0]  # sin el día en curso
    assert c[1] == {"temp_media": 10.0, "precip": 31.0, "dias": 31}
    # febrero: 2 días transcurridos, 1 con temperatura → la mitad: vale; "dias" = días CON temperatura
    assert c[2] == {"temp_media": 20.0, "precip": 2.5, "dias": 1}


def test_clima_mensual_mes_con_pocos_datos_es_none():
    datos = [_dia("2026-03-01T00:00:00", 10.0, 0.0)]
    c = clima_mensual_siar("BA01", 2026, hoy=date(2027, 1, 5), token="tk", http_get=lambda u: {"datos": datos})
    assert c[3]["temp_media"] is None  # 1 día de 31
    assert 4 not in c  # meses sin ningún dato no aparecen


def test_clima_mensual_anio_futuro_error():
    with pytest.raises(ValueError):
        clima_mensual_siar("BA01", 2027, hoy=date(2027, 1, 1), token="tk", http_get=lambda u: {"datos": []})


def test_grafica_una_serie_por_plaga(alm, catalogo_juan, tmp_path):
    # KILLS: dos plagas mezcladas en una sola línea de la gráfica
    alm.confirmar_ficha(alm.guardar_ficha("T1", ficha("2026-09-08T11:00:00+02:00", 3, 1, plaga="prays"),
                                          mensaje_id="p1", ahora=T0), "T1")
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2026, tmp_path / "m.xlsx", clima=None, motivo_sin_clima="x")
    ws = load_workbook(ruta)["4.4 Conteos"]
    # se comprueba la tabla semana × plaga que alimenta la gráfica (una columna = una serie)
    cab = [c.value for c in ws[1]][6:]
    assert cab == ["Semana ISO", "mosca del olivo", "prays"]
    filas = {r[6]: r[7:9] for r in ws.iter_rows(min_row=2, values_only=True) if r[6]}
    assert filas == {"2026-W37": (4.0, 3.0), "2026-W38": (3.0, None)}


def test_conteo_sin_dias_de_exposicion_no_rompe_ni_cuenta(alm, catalogo_juan, tmp_path):
    # KILLS: dividir por None al calcular la tasa (la memoria entera no se generaría)
    alm.confirmar_ficha(alm.guardar_ficha("T1", ficha("2026-09-20T10:00:00+02:00", 5, None), mensaje_id="sd",
                                          ahora=T0), "T1")
    ruta = generar_memoria_xlsx(alm, "T1", catalogo_juan, 2026, tmp_path / "m.xlsx", clima=None, motivo_sin_clima="x")
    r = {f[0]: f[1] for f in hoja(ruta, "Resumen") if f[0]}
    assert r["Visitas confirmadas"] == 5 and r["Visitas con conteo"] == 3


def test_mes_con_registros_pero_sin_valores_no_aparece():
    datos = [_dia("2026-03-01T00:00:00", 10.0, 0.0), _dia("2026-04-01T00:00:00", None, None)]
    c = clima_mensual_siar("BA01", 2026, hoy=date(2027, 1, 5), token="tk", http_get=lambda u: {"datos": datos})
    assert 4 not in c and 3 in c
