"""T4: almacén SQLite real + puerta de envío de avisos (SPEC §7, casos 4 y 5)."""
from datetime import datetime, timedelta, timezone

import pytest
from diario.almacen import Almacen
from diario.avisos import AvisoBloqueado, aprobar, crear_borrador, editar_borrador, enviar, DISCLAIMER

T0 = datetime(2026, 10, 7, 9, 0, tzinfo=timezone.utc)


@pytest.fixture
def alm(tmp_path):
    a = Almacen(tmp_path / "diario.sqlite")
    yield a
    a.cerrar()


class Emisor:
    """Frontera con WhatsApp: registra lo que se habría enviado o falla a demanda."""
    def __init__(self, falla=False):
        self.enviados, self.falla = [], falla

    def __call__(self, telefono, texto):
        if self.falla:
            raise ConnectionError("whatsapp caído")
        self.enviados.append((telefono, texto))


@pytest.fixture
def borrador(alm, catalogo_juan):
    return crear_borrador(alm, tecnico_id="T1", parcela=catalogo_juan[0], texto="Juan, revisa la parcela 12.", ahora=T0)


def _estado(alm, bid):
    return alm.con.execute("SELECT estado FROM borradores WHERE id=?", (bid,)).fetchone()[0]


# --- mensajes (caso 4) ---
def test_mismo_mensaje_dos_veces_solo_se_registra_una(alm):
    # KILLS: el reintento de WhatsApp crea dos fichas (A6)
    assert alm.registrar_mensaje("wamid.1", T0) is True
    assert alm.registrar_mensaje("wamid.1", T0) is False


def test_mensaje_persiste_tras_reabrir(tmp_path):
    a = Almacen(tmp_path / "d.sqlite"); a.registrar_mensaje("wamid.9", T0); a.cerrar()
    b = Almacen(tmp_path / "d.sqlite")
    assert b.registrar_mensaje("wamid.9", T0) is False
    b.cerrar()


def test_orden_correlativo_por_tecnico_al_confirmar(alm):
    # KILLS: el campo 1 del anexo V (orden correlativo) repetido o compartido entre técnicos
    f1 = alm.guardar_ficha("T1", {"a": 1}, mensaje_id="m1", ahora=T0)
    f2 = alm.guardar_ficha("T1", {"a": 2}, mensaje_id="m2", ahora=T0)
    g1 = alm.guardar_ficha("T2", {"a": 3}, mensaje_id="m3", ahora=T0)
    assert alm.confirmar_ficha(f2, "T1") == 1
    assert alm.confirmar_ficha(f1, "T1") == 2
    assert alm.confirmar_ficha(g1, "T2") == 1
    assert [f["orden"] for f in alm.fichas_confirmadas("T1")] == [1, 2]


def test_confirmar_ficha_de_otro_tecnico_falla(alm):
    f = alm.guardar_ficha("T1", {}, mensaje_id="m1", ahora=T0)
    with pytest.raises(PermissionError):
        alm.confirmar_ficha(f, "T2")


def test_confirmar_dos_veces_no_cambia_el_orden(alm):
    f = alm.guardar_ficha("T1", {}, mensaje_id="m1", ahora=T0)
    assert alm.confirmar_ficha(f, "T1") == 1
    assert alm.confirmar_ficha(f, "T1") == 1


def test_borradores_no_salen_como_confirmadas(alm):
    alm.guardar_ficha("T1", {}, mensaje_id="m1", ahora=T0)
    assert alm.fichas_confirmadas("T1") == []


# --- avisos (caso 5) ---
def test_texto_lleva_aviso_de_ia(alm, borrador):
    assert DISCLAIMER in alm.borrador(borrador)["texto"]


def test_enviar_sin_aprobar_bloqueado(alm, borrador):
    # KILLS: un aviso que sale sin el "Sí" del técnico (A5)
    e = Emisor()
    with pytest.raises(AvisoBloqueado, match="aprob"):
        enviar(alm, borrador, emisor=e, ahora=T0)
    assert e.enviados == []


def test_aprobar_otro_tecnico_bloqueado(alm, borrador):
    with pytest.raises(AvisoBloqueado, match="técnico"):
        aprobar(alm, borrador, tecnico_id="T2", hash_visto=alm.borrador(borrador)["hash"], ahora=T0)


def test_aprobar_hash_antiguo_bloqueado(alm, borrador):
    with pytest.raises(AvisoBloqueado, match="texto"):
        aprobar(alm, borrador, tecnico_id="T1", hash_visto="otro", ahora=T0)


def test_editar_tras_aprobar_invalida_la_aprobacion(alm, borrador):
    # KILLS: se aprueba un texto y se envía otro distinto
    aprobar(alm, borrador, tecnico_id="T1", hash_visto=alm.borrador(borrador)["hash"], ahora=T0)
    editar_borrador(alm, borrador, "Juan, TRATA YA.", ahora=T0)
    e = Emisor()
    with pytest.raises(AvisoBloqueado):
        enviar(alm, borrador, emisor=e, ahora=T0)
    assert e.enviados == []


def test_aprobacion_caducada_49h_bloqueada_48h_vale(alm, borrador):
    # KILLS: una aprobación sin caducidad (techo de edad)
    aprobar(alm, borrador, tecnico_id="T1", hash_visto=alm.borrador(borrador)["hash"], ahora=T0)
    with pytest.raises(AvisoBloqueado, match="caduc"):
        enviar(alm, borrador, emisor=Emisor(), ahora=T0 + timedelta(hours=49))
    e = Emisor()
    enviar(alm, borrador, emisor=e, ahora=T0 + timedelta(hours=48))
    assert len(e.enviados) == 1


def test_aprobacion_con_fecha_futura_no_vale(alm, borrador):
    aprobar(alm, borrador, tecnico_id="T1", hash_visto=alm.borrador(borrador)["hash"], ahora=T0 + timedelta(hours=5))
    with pytest.raises(AvisoBloqueado):
        enviar(alm, borrador, emisor=Emisor(), ahora=T0)


def test_enviar_dos_veces_solo_envia_una(alm, borrador):
    # KILLS: doble aviso al agricultor (A6)
    aprobar(alm, borrador, tecnico_id="T1", hash_visto=alm.borrador(borrador)["hash"], ahora=T0)
    e = Emisor()
    enviar(alm, borrador, emisor=e, ahora=T0)
    with pytest.raises(AvisoBloqueado, match="enviado"):
        enviar(alm, borrador, emisor=e, ahora=T0)
    assert len(e.enviados) == 1 and _estado(alm, borrador) == "enviado"


def test_fallo_del_emisor_no_marca_enviado_y_se_puede_reintentar(alm, borrador):
    # KILLS: marcar como enviado algo que WhatsApp no entregó
    aprobar(alm, borrador, tecnico_id="T1", hash_visto=alm.borrador(borrador)["hash"], ahora=T0)
    with pytest.raises(ConnectionError):
        enviar(alm, borrador, emisor=Emisor(falla=True), ahora=T0)
    assert _estado(alm, borrador) == "pendiente"
    e = Emisor()
    enviar(alm, borrador, emisor=e, ahora=T0)
    assert e.enviados[0][0] == "600000001" and _estado(alm, borrador) == "enviado"


def test_no_se_edita_un_aviso_enviado(alm, borrador):
    aprobar(alm, borrador, tecnico_id="T1", hash_visto=alm.borrador(borrador)["hash"], ahora=T0)
    enviar(alm, borrador, emisor=Emisor(), ahora=T0)
    with pytest.raises(AvisoBloqueado):
        editar_borrador(alm, borrador, "otro", ahora=T0)


def test_borrador_inexistente(alm):
    with pytest.raises(KeyError):
        enviar(alm, 999, emisor=Emisor(), ahora=T0)


# --- mensaje + fichas en una sola transacción ---
def test_guardar_mensaje_y_fichas_atomico(alm):
    ids = alm.guardar_fichas_de_mensaje("T1", "wamid.7", [{"a": 1}, {"a": 2}], ahora=T0)
    assert len(ids) == 2
    assert alm.guardar_fichas_de_mensaje("T1", "wamid.7", [{"a": 3}], ahora=T0) is None  # ya visto
    assert len(alm.fichas_borrador("T1")) == 2


def test_si_falla_al_guardar_el_mensaje_no_queda_marcado(alm):
    # KILLS: un fallo a mitad marca el audio como procesado y el reintento lo descarta para siempre
    with pytest.raises(TypeError):
        alm.guardar_fichas_de_mensaje("T1", "wamid.8", [{"a": 1}, {"malo": object()}], ahora=T0)
    assert alm.fichas_borrador("T1") == []
    assert alm.mensaje_visto("wamid.8") is False
    assert alm.guardar_fichas_de_mensaje("T1", "wamid.8", [{"a": 1}], ahora=T0) is not None
