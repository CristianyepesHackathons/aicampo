"""Temperatura media desde SiAR (manual técnico Web API SiAR: Datos/Diarios/ESTACION, campo TempMedia).
La frontera HTTP se sustituye por una función que devuelve el JSON con la forma del manual."""
from datetime import date

import pytest
from diario.clima import ErrorClima, temp_media_siar

HOY = date(2026, 10, 7)
TOKEN = "TOKEN-SECRETO-123"


def respuesta(*temps):
    return {"datos": [{"Fecha": f"2026-10-0{i + 1}", "Estacion": "BA01", "TempMedia": t} for i, t in enumerate(temps)],
            "MensajeRespuesta": None}


class Http:
    def __init__(self, devuelve=None, error=None):
        self.urls, self.devuelve, self.error = [], devuelve, error

    def __call__(self, url):
        self.urls.append(url)
        if self.error:
            raise self.error
        return self.devuelve


def test_media_de_los_dias_completos_anteriores():
    http = Http(respuesta(20, 22, 24))
    assert temp_media_siar("BA01", dias=3, hoy=HOY, token=TOKEN, http_get=http) == pytest.approx(22.0)
    url = http.urls[0]
    assert "/API/V1/Datos/Diarios/ESTACION?" in url and "Id=BA01" in url
    # KILLS: incluir el día en curso, cuyos datos SiAR aún no ha validado
    assert "FechaInicial=2026-10-04" in url and "FechaFinal=2026-10-06" in url


def test_dias_sin_dato_no_cuentan_como_cero():
    # KILLS: media sesgada por días nulos tratados como 0 °C
    assert temp_media_siar("BA01", dias=3, hoy=HOY, token=TOKEN, http_get=Http(respuesta(20, None, 24))) == 22.0


def test_menos_de_la_mitad_de_dias_validos_es_sin_datos():
    # KILLS: decidir el clima de una semana con un solo día medido
    assert temp_media_siar("BA01", dias=4, hoy=HOY, token=TOKEN, http_get=Http(respuesta(20, None, None, None))) is None
    assert temp_media_siar("BA01", dias=3, hoy=HOY, token=TOKEN, http_get=Http(respuesta())) is None


def test_forma_inesperada_es_error():
    with pytest.raises(ErrorClima, match="datos"):
        temp_media_siar("BA01", dias=3, hoy=HOY, token=TOKEN, http_get=Http({"MensajeRespuesta": "Token no válido"}))


def test_error_http_no_filtra_el_token():
    # KILLS: el token acaba en un log o en la pantalla dentro de la URL del error
    with pytest.raises(ErrorClima) as e:
        temp_media_siar("BA01", dias=3, hoy=HOY, token=TOKEN,
                        http_get=Http(error=OSError(f"fallo en https://x/?token={TOKEN}")))
    assert TOKEN not in str(e.value) and "BA01" in str(e.value)


def test_sin_token_no_llama():
    http = Http(respuesta(20))
    with pytest.raises(ErrorClima, match="SIAR_TOKEN"):
        temp_media_siar("BA01", dias=3, hoy=HOY, token="", http_get=http)
    assert http.urls == []


@pytest.mark.parametrize("dias", [0, -1])
def test_dias_invalidos(dias):
    with pytest.raises(ValueError):
        temp_media_siar("BA01", dias=dias, hoy=HOY, token=TOKEN, http_get=Http(respuesta(20)))


def test_booleano_no_es_temperatura():
    # KILLS: True contado como 1 °C (Python trata bool como int)
    assert temp_media_siar("BA01", dias=2, hoy=HOY, token=TOKEN, http_get=Http(respuesta(True, False))) is None
