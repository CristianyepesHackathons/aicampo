"""CLI de la fase A, ejecutada por su punto de entrada real (main) con archivos y SQLite reales.
La IA se sustituye con --salida-ia (JSON ya extraído), que también es el modo sin clave de API."""
import json

import pytest
from openpyxl import load_workbook
from diario.cli import main

CONFIG = """
[semaforo]
umbral_amarillo = 1
umbral_naranja = 5
umbral_rojo = 10
temp_fav_min = 20
temp_fav_max = 30
max_edad_zona_dias = 7
max_edad_conteo_dias = 10
nivel_aviso = "NARANJA"

[validacion]
max_capturas = 500
"""
FICHA = {"actividad": "visita", "municipio": None, "poligono": None, "parcela": None, "recinto": None,
         "texto_parcela": "parcela 12", "nombre_socio": None, "motivo": "trampa", "diagnostico": "mosca",
         "recomendacion": "vigilar", "tiempo_min": 15, "plaga": "mosca del olivo", "capturas": 8,
         "trampa_id": "MP-1", "dias_exposicion": 1, "requiere_firma": False}


@pytest.fixture
def entorno(tmp_path, escribir_catalogo):
    cat = escribir_catalogo("""
        S1,Juan Pérez,00000000T,600000001,H,Don Benito,5,12,1,olivar,picual,3.5,parcela 12
        S2,María Gómez,00000001R,600000002,M,Don Benito,5,13,2,olivar,manzanilla,2.0,la del pozo
    """)
    (tmp_path / "config.toml").write_text(CONFIG, encoding="utf-8")
    (tmp_path / "zonas.csv").write_text("municipio,fecha,nivel\nDon Benito,2026-10-05,AMARILLO\n", encoding="utf-8")
    (tmp_path / "ia.json").write_text(json.dumps({"fichas": [FICHA]}), encoding="utf-8")
    base = ["--db", str(tmp_path / "d.sqlite"), "--tecnico", "T1", "--catalogo", str(cat),
            "--config", str(tmp_path / "config.toml")]
    return tmp_path, base


def procesar(base, tmp, mensaje="wamid.1"):
    return main(base + ["procesar", "--mensaje-id", mensaje, "--fecha-grabacion", "2026-10-07T09:30:00+00:00",
                        "--salida-ia", str(tmp / "ia.json"), "--ahora", "2026-10-07T11:00:00+00:00"])


def test_flujo_completo_fase_a(entorno, capsys):
    tmp, base = entorno
    assert procesar(base, tmp) == 0
    assert "ficha 1" in capsys.readouterr().out
    assert procesar(base, tmp) == 0  # reintento del mismo mensaje
    assert "ya procesado" in capsys.readouterr().out
    assert main(base + ["confirmar", "--ficha", "1"]) == 0
    assert main(base + ["semaforo", "--zonas", str(tmp / "zonas.csv"), "--temp", "24", "--hoy", "2026-10-07"]) == 0
    out = capsys.readouterr().out
    assert "S1" in out and "ROJO" in out and "S2" in out and "AMARILLO" in out
    assert main(base + ["exportar", "--libro", str(tmp / "l.xlsx"), "--rifex", str(tmp / "r.csv")]) == 0
    assert len(list(load_workbook(tmp / "l.xlsx").active.iter_rows())) == 2


def test_ficha_no_confirmable_se_guarda_pero_avisa(entorno, capsys):
    tmp, base = entorno
    (tmp / "ia.json").write_text(json.dumps({"fichas": [dict(FICHA, texto_parcela="la del molino")]}), encoding="utf-8")
    assert procesar(base, tmp) == 0
    out = capsys.readouterr().out
    assert "NO confirmable" in out
    assert main(base + ["confirmar", "--ficha", "1"]) == 2  # bloqueado: no se confirma lo que no está validado


def test_aviso_crear_aprobar_enviar(entorno, capsys):
    tmp, base = entorno
    assert main(base + ["aviso", "crear", "--socio", "S1", "--texto", "Juan, revisa la parcela 12.",
                        "--ahora", "2026-10-07T12:00:00+00:00"]) == 0
    out = capsys.readouterr().out
    h = out.split("hash=")[1].split()[0]
    assert main(base + ["aviso", "enviar", "--id", "1", "--ahora", "2026-10-07T12:01:00+00:00"]) == 2  # sin aprobar
    capsys.readouterr()
    assert main(base + ["aviso", "aprobar", "--id", "1", "--hash", h, "--ahora", "2026-10-07T12:01:00+00:00"]) == 0
    assert main(base + ["aviso", "enviar", "--id", "1", "--ahora", "2026-10-07T12:02:00+00:00"]) == 0
    assert "600000001" in capsys.readouterr().out
    assert main(base + ["aviso", "enviar", "--id", "1", "--ahora", "2026-10-07T12:03:00+00:00"]) == 2  # no dos veces


def test_config_invalida_falla_con_mensaje(entorno, capsys):
    tmp, base = entorno
    (tmp / "config.toml").write_text(CONFIG.replace("umbral_rojo = 10", "umbral_rojo = 2"), encoding="utf-8")
    assert main(base + ["semaforo", "--zonas", str(tmp / "zonas.csv"), "--hoy", "2026-10-07"]) == 2
    assert "umbrales" in capsys.readouterr().err


def test_procesar_sin_texto_ni_salida_ia_falla(entorno, capsys):
    tmp, base = entorno
    assert main(base + ["procesar", "--mensaje-id", "m", "--fecha-grabacion", "2026-10-07T09:30:00+00:00"]) == 2


def test_corregir_parcela_ambigua_y_confirmar(entorno, capsys):
    # El técnico responde "es la de María" → se corrige el dato de entrada y se vuelve a validar
    tmp, base = entorno
    (tmp / "ia.json").write_text(json.dumps({"fichas": [dict(FICHA, texto_parcela="la del molino")]}), encoding="utf-8")
    procesar(base, tmp)
    assert main(base + ["corregir", "--ficha", "1", "--campo", "texto_parcela", "--valor", "la del pozo",
                        "--ahora", "2026-10-07T11:05:00+00:00"]) == 0
    assert "confirmable" in capsys.readouterr().out
    assert main(base + ["confirmar", "--ficha", "1"]) == 0


def test_corregir_campo_desconocido_falla(entorno):
    tmp, base = entorno
    procesar(base, tmp)
    assert main(base + ["corregir", "--ficha", "1", "--campo", "nif", "--valor", "X"]) == 2


def test_conteos_desde_fichas_solo_confirmadas_con_capturas(catalogo_juan):
    from diario.semaforo import conteos_desde_fichas
    base = {"municipio": "Don Benito", "poligono": 5, "parcela": 12, "recinto": 1,
            "fecha_grabacion": "2026-10-07T09:30:00+00:00", "dias_exposicion": 1}
    fichas = [dict(base, capturas=8, estado="confirmada"), dict(base, capturas=None, estado="confirmada"),
              dict(base, capturas=3, estado="borrador")]
    c = conteos_desde_fichas(fichas)
    assert [(x.capturas, x.confirmada) for x in c] == [(8, True), (3, False)]
    assert c[0].parcela == catalogo_juan[0].clave and str(c[0].fecha) == "2026-10-07"


def _config_con_clima(tmp):
    (tmp / "config.toml").write_text(CONFIG + '\n[clima]\ndias = 3\n[clima.estaciones]\n"Don Benito" = "BA01"\n',
                                     encoding="utf-8")


def test_semaforo_toma_la_temperatura_de_siar(entorno, capsys, monkeypatch):
    tmp, base = entorno
    _config_con_clima(tmp)
    procesar(base, tmp); main(base + ["confirmar", "--ficha", "1"])
    monkeypatch.setenv("SIAR_TOKEN", "TOKEN-SECRETO-123")
    llamadas = []
    monkeypatch.setattr("diario.clima._http_get_json", lambda url: llamadas.append(url) or
                        {"datos": [{"TempMedia": 24}, {"TempMedia": 24}, {"TempMedia": 24}]})
    capsys.readouterr()
    assert main(base + ["semaforo", "--zonas", str(tmp / "zonas.csv"), "--hoy", "2026-10-07"]) == 0
    out = capsys.readouterr().out
    assert "S1" in out and "ROJO" in out and "clima favorable (24.0" in out
    assert len(llamadas) == 1  # una llamada por municipio, no por parcela (límite de accesos de SiAR)


def test_semaforo_si_siar_falla_sigue_sin_clima_y_avisa(entorno, capsys, monkeypatch):
    tmp, base = entorno
    _config_con_clima(tmp)
    monkeypatch.setenv("SIAR_TOKEN", "TOKEN-SECRETO-123")
    def falla(url):
        raise OSError("caído")
    monkeypatch.setattr("diario.clima._http_get_json", falla)
    assert main(base + ["semaforo", "--zonas", str(tmp / "zonas.csv"), "--hoy", "2026-10-07"]) == 0
    cap = capsys.readouterr()
    assert "clima: sin datos" in cap.out and "SiAR" in cap.err and "TOKEN-SECRETO-123" not in cap.err + cap.out


def test_temp_manual_tiene_prioridad(entorno, capsys, monkeypatch):
    tmp, base = entorno
    _config_con_clima(tmp)
    monkeypatch.setenv("SIAR_TOKEN", "x")
    monkeypatch.setattr("diario.clima._http_get_json", lambda url: pytest.fail("no debe llamar a SiAR"))
    assert main(base + ["semaforo", "--zonas", str(tmp / "zonas.csv"), "--temp", "10", "--hoy", "2026-10-07"]) == 0


def _config_wa(tmp):
    (tmp / "config.toml").write_text(CONFIG + '\n[whatsapp]\nplantilla_aviso = "aviso_plaga"\nidioma = "es"\n'
                                     '[whatsapp.tecnicos]\n"ES.111" = "T1"\n', encoding="utf-8")


def test_aviso_proponer_envia_al_tecnico_con_codigo(entorno, capsys, monkeypatch):
    tmp, base = entorno
    _config_wa(tmp)
    enviados = []

    class WA:
        def enviar_texto(self, destino, texto):
            enviados.append((destino, texto)); return "wamid.x"
    monkeypatch.setattr("diario.cli._cliente_wa", lambda: WA())
    main(base + ["aviso", "crear", "--socio", "S1", "--texto", "Juan, revisa la parcela 12.", "--ahora", "2026-10-07T12:00:00+00:00"])
    h = capsys.readouterr().out.split("hash=")[1].split()[0]
    assert main(base + ["aviso", "proponer", "--id", "1"]) == 0
    [(destino, texto)] = enviados
    assert destino == "ES.111" and f"SI 1-{h[:8]}" in texto and "parcela 12" in texto


def test_aviso_proponer_sin_tecnico_configurado_falla(entorno, capsys, monkeypatch):
    tmp, base = entorno  # config sin [whatsapp]
    monkeypatch.setattr("diario.cli._cliente_wa", lambda: pytest.fail("no debe enviar"))
    main(base + ["aviso", "crear", "--socio", "S1", "--texto", "x", "--ahora", "2026-10-07T12:00:00+00:00"])
    assert main(base + ["aviso", "proponer", "--id", "1"]) == 2


def test_servidor_sin_secretos_no_arranca(entorno, capsys, monkeypatch):
    # si la comprobación fallara, el servidor arrancaría y el test se colgaría: que falle en su lugar
    monkeypatch.setattr("wsgiref.simple_server.make_server", lambda *a, **k: pytest.fail("el servidor arrancó"))
    from diario.servidor import main as servidor_main
    tmp, base = entorno
    _config_wa(tmp)
    for v in ("WHATSAPP_TOKEN", "WHATSAPP_PHONE_NUMBER_ID", "WHATSAPP_APP_SECRET", "WHATSAPP_VERIFY_TOKEN"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("WHATSAPP_TOKEN", "EAAJB-secreto")
    assert servidor_main(["--db", str(tmp / "d.sqlite"), "--catalogo", base[5], "--config", str(tmp / "config.toml")]) == 2
    err = capsys.readouterr().err
    assert "WHATSAPP_APP_SECRET" in err and "EAAJB-secreto" not in err


def test_memoria_por_cli_sin_token_explica_el_motivo(entorno, capsys, monkeypatch):
    from openpyxl import load_workbook
    tmp, base = entorno
    _config_con_clima(tmp)
    monkeypatch.delenv("SIAR_TOKEN", raising=False)
    procesar(base, tmp); main(base + ["confirmar", "--ficha", "1"])
    assert main(base + ["memoria", "--anio", "2026", "--salida", str(tmp / "m.xlsx"), "--hoy", "2026-12-01"]) == 0
    wb = load_workbook(tmp / "m.xlsx")
    assert "SIAR_TOKEN" in str(list(wb["3 Clima"].iter_rows(values_only=True)))
    assert len(list(wb["7 Libro de visitas"].iter_rows())) == 2


def test_memoria_por_cli_con_siar(entorno, capsys, monkeypatch):
    from openpyxl import load_workbook
    tmp, base = entorno
    _config_con_clima(tmp)
    monkeypatch.setenv("SIAR_TOKEN", "tk")
    urls = []
    monkeypatch.setattr("diario.clima._http_get_json", lambda u: urls.append(u) or
                        {"datos": [{"Fecha": "2026-01-01", "TempMedia": 9.0, "Precipitacion": 1.0}]})
    assert main(base + ["memoria", "--anio", "2026", "--salida", str(tmp / "m.xlsx"), "--hoy", "2026-01-02"]) == 0
    assert "Id=BA01" in urls[0]
    assert list(load_workbook(tmp / "m.xlsx")["3 Clima"].iter_rows(values_only=True))[1] == (1, 9.0, 1.0, 1)


def test_panel_por_cli(entorno, capsys):
    tmp, base = entorno
    procesar(base, tmp); main(base + ["confirmar", "--ficha", "1"])
    assert main(base + ["panel", "--salida", str(tmp / "p.html"), "--zonas", str(tmp / "zonas.csv"),
                        "--temp", "24", "--hoy", "2026-10-07"]) == 0
    html = (tmp / "p.html").read_text(encoding="utf-8")
    assert 'data-socio="S1" data-nivel="ROJO"' in html and 'data-socio="S2" data-nivel="NARANJA"' in html


def test_servidor_sin_clave_de_claude_no_arranca(entorno, capsys, monkeypatch):
    # si la comprobación fallara, el servidor arrancaría y el test se colgaría: que falle en su lugar
    monkeypatch.setattr("wsgiref.simple_server.make_server", lambda *a, **k: pytest.fail("el servidor arrancó"))
    # KILLS: el servidor arranca con ANTHROPIC_API_KEY vacía y falla después con cada mensaje del técnico
    from diario.servidor import main as servidor_main
    tmp, base = entorno
    _config_wa(tmp)
    for v, val in (("WHATSAPP_TOKEN", "t"), ("WHATSAPP_PHONE_NUMBER_ID", "1"), ("WHATSAPP_APP_SECRET", "s"),
                   ("WHATSAPP_VERIFY_TOKEN", "v"), ("ANTHROPIC_API_KEY", "")):
        monkeypatch.setenv(v, val)
    assert servidor_main(["--db", str(tmp / "d.sqlite"), "--catalogo", base[5], "--config", str(tmp / "config.toml")]) == 2
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().err
