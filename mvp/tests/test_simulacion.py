"""Modo simulación para la presentación: fronteras externas simuladas, núcleo real."""
from diario.extraccion import _CAMPOS
from diario.simulacion import extraer_simulado


def test_extractor_simulado_frase_de_juan():
    [f] = extraer_simulado("Parcela 12 de Juan, trampa MP-1, ocho moscas en un día. Hay vuelo de mosca. "
                           "Vigilar y avisar al agricultor. Quince minutos.", "2026-10-07T09:30:00+00:00")
    assert set(_CAMPOS) <= set(f)  # misma forma que la extracción real
    assert f["texto_parcela"] == "parcela 12" and f["nombre_socio"] == "Juan" and f["capturas"] == 8
    assert f["dias_exposicion"] == 1 and f["trampa_id"] == "MP-1" and f["tiempo_min"] == 15
    assert f["plaga"] == "mosca del olivo" and "vuelo" in f["diagnostico"].lower()
    assert f["recomendacion"].lower().startswith("vigilar") and f["fecha_grabacion"] == "2026-10-07T09:30:00+00:00"


def test_extractor_simulado_no_inventa():
    # lo que no se dice queda null, igual que exige la extracción real
    [f] = extraer_simulado("He pasado por la del pozo.", "2026-10-07T09:30:00+00:00")
    assert f["texto_parcela"] == "la del pozo"
    assert f["capturas"] is None and f["dias_exposicion"] is None and f["recomendacion"] is None


def test_demo_completa_de_principio_a_fin(tmp_path, capsys):
    from openpyxl import load_workbook
    from diario.simulacion import main
    assert main(["--salida", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    # el semáforo de Juan recorre la historia del PDF
    assert "AMARILLO" in out and "NARANJA" in out and "ROJO" in out
    # el aviso solo sale tras el SI del técnico, y una sola vez aunque Meta reintente
    assert out.count("[SIMULADO] WhatsApp → 600000001 (plantilla aviso_plaga)") == 1
    assert "no duplica" in out
    # todo lo simulado está marcado
    assert "[SIMULADO]" in out and "QUÉ ES REAL Y QUÉ ES SIMULADO" in out
    # entregables generados de verdad
    assert len(list(load_workbook(tmp_path / "libro_visitas.xlsx").active.iter_rows())) >= 2
    assert (tmp_path / "rifex.csv").read_text(encoding="utf-8").count("\n") >= 2
    wb = load_workbook(tmp_path / "memoria_2026.xlsx")
    assert list(wb["3 Clima"].iter_rows(values_only=True))[0][0] == "Mes"  # clima (simulado) presente
    panel = (tmp_path / "panel.html").read_text(encoding="utf-8")
    assert 'data-socio="S1" data-nivel="ROJO"' in panel and "SIMULADO" in panel
