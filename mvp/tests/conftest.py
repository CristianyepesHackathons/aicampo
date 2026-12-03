import textwrap
import pytest

CABECERA = "socio_id,nombre,nif,telefono,sexo,municipio,poligono,parcela,recinto,cultivo,variedad,superficie_ha,alias\n"


@pytest.fixture
def escribir_catalogo(tmp_path):
    """Escribe un catalogo.csv real en disco y devuelve su ruta."""
    def _escribir(filas: str, nombre="catalogo.csv"):
        ruta = tmp_path / nombre
        ruta.write_text(CABECERA + textwrap.dedent(filas).strip() + ("\n" if filas.strip() else ""), encoding="utf-8")
        return ruta
    return _escribir


@pytest.fixture
def catalogo_juan(escribir_catalogo):
    from diario.catalogo import cargar_catalogo
    return cargar_catalogo(escribir_catalogo("""
        S1,Juan Pérez,00000000T,600000001,H,Don Benito,5,12,1,olivar,picual,3.5,parcela 12|la de la carretera
        S2,María Gómez,00000001R,600000002,M,Don Benito,5,13,2,olivar,manzanilla,2.0,la del pozo
        S3,Pedro Ruiz,00000002W,600000003,H,Villanueva de la Serena,7,40,1,olivar,picual,4.0,la del pozo
    """))
