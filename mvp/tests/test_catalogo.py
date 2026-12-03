import pytest
from diario.catalogo import cargar_catalogo, buscar_parcela


def test_busca_por_sigpac_ignorando_ceros_y_mayusculas(catalogo_juan):
    # KILLS: comparar "012" como texto contra 12 y no encontrar la parcela
    r = buscar_parcela(catalogo_juan, municipio="don benito", poligono="005", parcela="012", recinto="1")
    assert [p.socio_id for p in r] == ["S1"]


def test_tildes_en_municipio(catalogo_juan):
    # KILLS: no normalizar tildes ("Villanueva de la Seréna" escrito distinto)
    r = buscar_parcela(catalogo_juan, municipio="VILLANUEVA DE LA SERÉNA", poligono=7, parcela=40, recinto=1)
    assert [p.socio_id for p in r] == ["S3"]


def test_alias_repetido_devuelve_todas_las_coincidencias(catalogo_juan):
    # KILLS: elegir la primera coincidencia en vez de preguntar (A3)
    r = buscar_parcela(catalogo_juan, texto="La del Pozo")
    assert sorted(p.socio_id for p in r) == ["S2", "S3"]


def test_alias_y_municipio_desambiguan(catalogo_juan):
    r = buscar_parcela(catalogo_juan, texto="la del pozo", municipio="Don Benito")
    assert [p.socio_id for p in r] == ["S2"]


def test_no_encontrada_devuelve_vacio(catalogo_juan):
    # KILLS: asignar una parcela que no existe
    assert buscar_parcela(catalogo_juan, municipio="Don Benito", poligono=5, parcela=99, recinto=1) == []
    assert buscar_parcela(catalogo_juan, texto="la del molino") == []


def test_sin_criterios_no_devuelve_todo(catalogo_juan):
    # KILLS: una búsqueda vacía que coincide con todo el catálogo
    assert buscar_parcela(catalogo_juan) == []


def test_catalogo_vacio(escribir_catalogo):
    cat = cargar_catalogo(escribir_catalogo(""))
    assert cat == []
    assert buscar_parcela(cat, texto="parcela 12") == []


def test_columna_que_falta_da_error_claro(tmp_path):
    ruta = tmp_path / "c.csv"
    ruta.write_text("socio_id,nombre\nS1,Juan\n", encoding="utf-8")
    with pytest.raises(ValueError, match="poligono"):
        cargar_catalogo(ruta)


def test_numero_invalido_da_error_con_fila(escribir_catalogo):
    ruta = escribir_catalogo("S1,Juan,X,6,H,Don Benito,abc,12,1,olivar,picual,3.5,")
    with pytest.raises(ValueError, match=r"fila 2.*poligono"):
        cargar_catalogo(ruta)


def test_recinto_duplicado_da_error(escribir_catalogo):
    # KILLS: dos socios con el mismo recinto; luego no sabríamos de quién es la visita
    ruta = escribir_catalogo("""
        S1,Juan,X,6,H,Don Benito,5,12,1,olivar,picual,3.5,
        S2,Ana,Y,7,M,don benito,005,012,01,olivar,picual,1.0,
    """)
    with pytest.raises(ValueError, match="duplicad"):
        cargar_catalogo(ruta)
