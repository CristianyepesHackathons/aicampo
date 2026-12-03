"""T9: medir A2 (≤ 10 % de campos corregidos) y los datos inventados (debe ser 0)."""
import json

from diario.evaluar import comparar, main
from diario.extraccion import _CAMPOS

BASE = {k: None for k in _CAMPOS} | {"requiere_firma": False, "texto_parcela": "parcela 12", "capturas": 8}
N = len(_CAMPOS)


def test_identicas_cero_errores():
    inf = comparar([[BASE]], [[BASE]])
    assert inf.campos_totales == N and inf.campos_erroneos == 0 and inf.inventados == 0 and inf.cumple_a2


def test_un_campo_distinto_cuenta_uno():
    inf = comparar([[BASE]], [[dict(BASE, capturas=9)]])
    assert inf.campos_erroneos == 1 and inf.errores_por_campo["capturas"] == 1


def test_inventado_es_null_esperado_y_valor_obtenido():
    # KILLS: no distinguir "se equivocó" de "se lo inventó" (lo segundo acaba en un documento oficial)
    inf = comparar([[BASE]], [[dict(BASE, diagnostico="repilo")]])
    assert inf.inventados == 1 and inf.campos_erroneos == 1
    assert not inf.cumple_a2  # cualquier inventado suspende, aunque el % sea bajo


def test_omitido_no_es_inventado():
    inf = comparar([[BASE]], [[dict(BASE, capturas=None)]])
    assert inf.inventados == 0 and inf.campos_erroneos == 1


def test_texto_se_compara_normalizado():
    inf = comparar([[BASE]], [[dict(BASE, texto_parcela="  Parcela   12 ")]])
    assert inf.campos_erroneos == 0


def test_ficha_que_falta_cuenta_todos_sus_campos():
    # KILLS: un audio con 2 parcelas del que la IA saca 1 y la métrica no lo penaliza
    inf = comparar([[BASE, BASE]], [[BASE]])
    assert inf.campos_totales == 2 * N and inf.campos_erroneos == N


def test_ficha_sobrante_cuenta():
    inf = comparar([[BASE]], [[BASE, BASE]])
    assert inf.campos_erroneos == N and inf.campos_totales == 2 * N


def test_umbral_a2_en_el_limite():
    # KILLS: < en vez de <= en el 10 %. 10 casos; a uno le falta la ficha → N errores en 10·N campos = 10 % exacto
    esperadas = [[BASE]] * 10
    obtenidas = [[]] + [[BASE]] * 9
    inf = comparar(esperadas, obtenidas)
    assert inf.campos_erroneos * 10 == inf.campos_totales and inf.cumple_a2
    inf2 = comparar(esperadas, [[]] + [[dict(BASE, capturas=9)]] + [[BASE]] * 8)  # un error más
    assert inf2.campos_erroneos * 10 > inf2.campos_totales and not inf2.cumple_a2


def test_sin_casos_no_cumple():
    # KILLS: "0 % de errores" sobre 0 casos presentado como éxito
    inf = comparar([], [])
    assert not inf.cumple_a2 and inf.campos_totales == 0


def test_main_con_archivos_reales(tmp_path, capsys):
    casos = tmp_path / "casos.jsonl"
    casos.write_text(json.dumps({"id": "a1", "transcripcion": "x", "esperado": {"fichas": [BASE]}}) + "\n",
                     encoding="utf-8")
    salidas = tmp_path / "salidas.jsonl"
    salidas.write_text(json.dumps({"id": "a1", "fichas": [dict(BASE, capturas=9)]}) + "\n", encoding="utf-8")
    assert main([str(casos), "--salidas", str(salidas)]) == 0  # 1 error en N=16 campos = 6,25 % ≤ 10 %
    out = capsys.readouterr().out
    assert "capturas" in out and "inventados: 0" in out and "CUMPLE" in out
    salidas.write_text(json.dumps({"id": "a1", "fichas": [dict(BASE, diagnostico="repilo")]}) + "\n", encoding="utf-8")
    assert main([str(casos), "--salidas", str(salidas)]) == 1  # un inventado suspende


def test_main_caso_sin_salida_falla(tmp_path, capsys):
    casos = tmp_path / "c.jsonl"
    casos.write_text(json.dumps({"id": "a1", "transcripcion": "x", "esperado": {"fichas": [BASE]}}) + "\n", encoding="utf-8")
    salidas = tmp_path / "s.jsonl"
    salidas.write_text("", encoding="utf-8")
    assert main([str(casos), "--salidas", str(salidas)]) == 2
    assert "a1" in capsys.readouterr().err
