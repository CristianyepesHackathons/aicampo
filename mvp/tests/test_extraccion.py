"""T8: extracción transcripción → fichas. La frontera es la API de Claude: se sustituye por un cliente
falso que devuelve la MISMA forma de respuesta que el SDK (content[].type/.text, stop_reason)."""
import json
from types import SimpleNamespace as NS

import pytest
from diario.extraccion import ESQUEMA, ExtraccionFallida, extraer_fichas

FECHA = "2026-10-07T09:30:00+00:00"
UNA = {"actividad": "visita", "municipio": None, "poligono": None, "parcela": None, "recinto": None,
       "texto_parcela": "parcela 12", "nombre_socio": "Juan", "motivo": "revisión trampa",
       "diagnostico": "vuelo de mosca", "recomendacion": "vigilar", "tiempo_min": 15,
       "plaga": "mosca del olivo", "capturas": 8, "trampa_id": "MP-1", "dias_exposicion": 1,
       "requiere_firma": False}


class Cliente:
    """Imita client.beta.messages.create y guarda la petición para inspeccionarla."""
    def __init__(self, texto=None, stop="end_turn", bloques=None, error=None):
        self.peticion, self._texto, self._stop, self._bloques, self._error = None, texto, stop, bloques, error
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **kw):
        self.peticion = kw
        if self._error:
            raise self._error
        bloques = self._bloques if self._bloques is not None else [NS(type="text", text=self._texto)]
        return NS(content=bloques, stop_reason=self._stop, model=kw["model"])


def respuesta(*fichas):
    return json.dumps({"fichas": list(fichas)})


def test_devuelve_fichas_con_fecha_del_mensaje_no_de_la_ia():
    # KILLS: dejar que el modelo decida la fecha (la regla de 24 h de RIFEX depende de ella)
    c = Cliente(respuesta(dict(UNA, fecha_grabacion="1999-01-01")))
    fichas = extraer_fichas("Parcela 12 de Juan, 8 moscas", cliente=c, modelo="claude-opus-5-5", fecha_grabacion=FECHA)
    assert len(fichas) == 1 and fichas[0]["fecha_grabacion"] == FECHA and fichas[0]["capturas"] == 8


def test_dos_parcelas_dos_fichas():
    c = Cliente(respuesta(UNA, dict(UNA, texto_parcela="la del pozo", capturas=2)))
    assert len(extraer_fichas("...", cliente=c, modelo="m", fecha_grabacion=FECHA)) == 2


def test_peticion_usa_esquema_estricto_y_transcripcion():
    c = Cliente(respuesta(UNA))
    extraer_fichas("ocho moscas en la parcela doce", cliente=c, modelo="claude-opus-5-5", fecha_grabacion=FECHA)
    p = c.peticion
    assert p["model"] == "claude-opus-5-5"
    assert p["output_config"]["format"] == {"type": "json_schema", "schema": ESQUEMA}
    assert "ocho moscas en la parcela doce" in json.dumps(p["messages"], ensure_ascii=False)
    assert "null" in p["system"] and "invent" in p["system"]  # instrucción de no inventar


def test_esquema_no_pide_fecha_ni_datos_del_catalogo():
    # KILLS: pedir al modelo NIF/teléfono/variedad, que deben salir del catálogo
    campos = ESQUEMA["properties"]["fichas"]["items"]["properties"]
    for prohibido in ("fecha_grabacion", "nif", "telefono", "variedad", "sexo", "superficie_ha"):
        assert prohibido not in campos
    item = ESQUEMA["properties"]["fichas"]["items"]
    assert item["additionalProperties"] is False and set(item["required"]) == set(campos)


@pytest.mark.parametrize("stop", ["refusal", "max_tokens"])
def test_parada_anomala_falla_en_alto(stop):
    # KILLS: tratar una respuesta cortada o rechazada como "0 fichas, todo bien"
    with pytest.raises(ExtraccionFallida, match=stop):
        extraer_fichas("x", cliente=Cliente(respuesta(UNA), stop=stop), modelo="m", fecha_grabacion=FECHA)


@pytest.mark.parametrize("texto", ["no es json", json.dumps({"otra": 1}), json.dumps({"fichas": "x"}),
                                   json.dumps({"fichas": [{"capturas": 3}]})])
def test_json_invalido_o_con_otra_forma_falla(texto):
    with pytest.raises(ExtraccionFallida):
        extraer_fichas("x", cliente=Cliente(texto), modelo="m", fecha_grabacion=FECHA)


def test_sin_bloque_de_texto_falla():
    with pytest.raises(ExtraccionFallida, match="texto"):
        extraer_fichas("x", cliente=Cliente(bloques=[NS(type="thinking", thinking="")]), modelo="m", fecha_grabacion=FECHA)


def test_cero_fichas_es_error_no_exito_vacio():
    # KILLS: un audio procesado que "desaparece" sin que el técnico lo sepa
    with pytest.raises(ExtraccionFallida, match="ninguna"):
        extraer_fichas("x", cliente=Cliente(respuesta()), modelo="m", fecha_grabacion=FECHA)


def test_transcripcion_vacia_no_llama_a_la_api():
    c = Cliente(respuesta(UNA))
    with pytest.raises(ExtraccionFallida, match="vací"):
        extraer_fichas("   ", cliente=c, modelo="m", fecha_grabacion=FECHA)
    assert c.peticion is None


def test_error_de_red_se_envuelve_con_contexto():
    import anthropic, httpx2  # el SDK 2.x usa httpx2
    err = anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.anthropic.com"))
    with pytest.raises(ExtraccionFallida, match="conexión"):
        extraer_fichas("x", cliente=Cliente(error=err), modelo="m", fecha_grabacion=FECHA)


@pytest.mark.parametrize("valor,esperado", [(None, "claude-opus-5-5"), ("", "claude-opus-5-5"), ("  ", "claude-opus-5-5"),
                                            ("claude-haiku-5-5", "claude-haiku-5-5")])
def test_modelo_configurado(monkeypatch, valor, esperado):
    # KILLS: DIARIO_MODELO= vacío (como viene en .env.example) → modelo "" → todas las extracciones fallan
    from diario.extraccion import modelo_configurado
    if valor is None:
        monkeypatch.delenv("DIARIO_MODELO", raising=False)
    else:
        monkeypatch.setenv("DIARIO_MODELO", valor)
    assert modelo_configurado() == esperado
