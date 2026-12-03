"""Modo simulación para presentar el MVP: el NÚCLEO es el código real; solo se simulan las fronteras externas
que aún no están conectadas (Claude, transcripción, SiAR, WhatsApp/Meta). Todo lo simulado se imprime con
[SIMULADO]. Pendiente de hacer real: KANBAN.md → "De simulado a real".

Uso:  diario-demo --salida demo_salida [--pausa 1.5]
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import io
import json
import math
import re
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .almacen import Almacen
from .avisos import crear_borrador
from .catalogo import cargar_catalogo
from .clima import clima_mensual_siar, temp_media_siar
from .exportar import exportar_libro_xlsx, exportar_rifex_csv
from .memoria import generar_memoria_xlsx
from .modelo import Nivel
from .semaforo import ConfigSemaforo, Zona, calcular_nivel, conteos_desde_fichas
from .servidor import crear_app
from .validacion import ConfigValidacion

# ---------------------------------------------------------------- extracción simulada (sustituye a Claude)
_NUMEROS = {"un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
            "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12, "quince": 15, "veinte": 20, "treinta": 30}
_NUM = r"(\d+|" + "|".join(_NUMEROS) + r")"


def _n(token: str | None):
    if token is None:
        return None
    return int(token) if token.isdigit() else _NUMEROS.get(token.lower())


def extraer_simulado(texto: str, fecha_grabacion: str) -> list[dict]:
    """[SIMULADO] Sustituto determinista de extraccion.extraer_fichas para la demo: reglas para frases típicas.
    Misma forma de salida y misma regla: lo que no se dice queda null."""
    t = " ".join(texto.split())
    bajo = t.lower()
    parcela = re.search(r"(parcela \d+|la del? \w+|la de la \w+)", bajo)
    socio = re.search(r"[Pp]arcela \d+ de ([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", t)
    capt = re.search(_NUM + r" (moscas|capturas|insectos)", bajo)
    dias = re.search(r"en " + _NUM + r" d[ií]as?", bajo)
    trampa = re.search(r"trampa ([A-Za-z]{1,4}-?\d+)", t)
    minutos = re.search(_NUM + r" minutos", bajo)
    frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+", t) if f.strip()]
    diag = next((f for f in frases if re.search(r"vuelo|picad|daños|síntoma", f.lower())), None)
    reco = next((f for f in frases if re.match(r"(vigilar|revisar|tratar|avisar|colocar)", f.lower())), None)
    plaga = "mosca del olivo" if "mosca" in bajo else ("prays" if "prays" in bajo else None)
    return [{
        "actividad": "visita", "municipio": None, "poligono": None, "parcela": None, "recinto": None,
        "texto_parcela": parcela.group(1) if parcela else None, "nombre_socio": socio.group(1) if socio else None,
        "motivo": "revisión de trampa" if trampa else None, "diagnostico": diag, "recomendacion": reco,
        "tiempo_min": _n(minutos.group(1)) if minutos else None, "plaga": plaga,
        "capturas": _n(capt.group(1)) if capt else None, "trampa_id": trampa.group(1) if trampa else None,
        "dias_exposicion": _n(dias.group(1)) if dias else None, "requiere_firma": False,
        "fecha_grabacion": fecha_grabacion,
    }]


# ---------------------------------------------------------------- fronteras simuladas
class WhatsAppSimulado:
    """[SIMULADO] Sustituye a ClienteWhatsApp (Graph API de Meta): imprime en vez de enviar."""
    def __init__(self, audios: dict[str, bytes]):
        self.audios, self.enviados = audios, []

    def enviar_texto(self, destino, texto):
        self.enviados.append(("texto", destino, texto))
        print(f"   📲 [SIMULADO] WhatsApp → {destino}: {texto}")
        return f"wamid.sim{len(self.enviados)}"

    def enviar_plantilla(self, destino, nombre, idioma, parametros):
        self.enviados.append(("plantilla", destino, parametros))
        print(f"   📲 [SIMULADO] WhatsApp → {destino} (plantilla {nombre}): {parametros.get('mensaje')}")
        return f"wamid.sim{len(self.enviados)}"

    def descargar_media(self, media_id):
        return self.audios[media_id]


def transcribir_simulado(audio: bytes) -> str:
    """[SIMULADO] Sustituye a la transcripción de audio (proveedor por decidir): el 'audio' de la demo ya es el texto."""
    texto = audio.decode("utf-8")
    print(f"   🎙️ [SIMULADO] transcripción: «{texto}»")
    return texto


def siar_simulado(url: str) -> dict:
    """[SIMULADO] Sustituye a la Web API de SiAR: temperaturas SINTÉTICAS (curva estacional), no medidas."""
    q = dict(p.split("=", 1) for p in url.split("?", 1)[1].split("&"))
    d, fin = date.fromisoformat(q["FechaInicial"]), date.fromisoformat(q["FechaFinal"])
    datos = []
    while d <= fin:
        dia = d.timetuple().tm_yday
        datos.append({"Fecha": d.isoformat(), "Estacion": q["Id"],
                      "TempMedia": round(17 - 9 * math.cos(2 * math.pi * (dia - 15) / 365), 1),
                      "Precipitacion": round(max(0.0, 3 * math.cos(2 * math.pi * (dia - 15) / 365)), 1)})
        d += timedelta(days=1)
    return {"datos": datos}


# ---------------------------------------------------------------- guion de la demo
CATALOGO = """socio_id,nombre,nif,telefono,sexo,municipio,poligono,parcela,recinto,cultivo,variedad,superficie_ha,alias
S1,Juan Ejemplo,00000000T,600000001,H,Don Benito,5,12,1,olivar,picual,3.5,parcela 12|la de la carretera
S2,María Ejemplo,00000001R,600000002,M,Don Benito,5,13,2,olivar,manzanilla,2.0,la del pozo
S3,Pedro Ejemplo,00000002W,600000003,H,Villanueva de la Serena,7,40,1,olivar,picual,4.0,la del molino
"""
# ⚠ Umbrales SINTÉTICOS para la demo: en la realidad los fija el técnico.
CFG = ConfigSemaforo(umbral_amarillo=1, umbral_naranja=5, umbral_rojo=10, temp_fav_min=20, temp_fav_max=30,
                     max_edad_zona_dias=7, max_edad_conteo_dias=10, nivel_aviso=Nivel.NARANJA)
TECNICO, SECRETO = "ES.TECNICO.ANA", "secreto-de-demo"
FRASE = ("Parcela 12 de Juan, trampa MP-1, ocho moscas en un día. Hay vuelo de mosca. "
         "Vigilar y avisar al agricultor. Quince minutos.")

REAL_SIMULADO = [
    ("Catálogo SIGPAC, validación, semáforo, base de datos, avisos con aprobación", "REAL (código del producto)"),
    ("Webhook: firma, reintentos sin duplicar, OK / SI con código", "REAL (código del producto)"),
    ("Excel del libro de visitas, CSV RIFEX, memoria anual", "REAL (código del producto)"),
    ("Extracción de la ficha con IA (Claude)", "SIMULADO: reglas fijas → falta la API key"),
    ("Transcripción del audio", "SIMULADO → falta decidir proveedor"),
    ("Clima de SiAR", "SIMULADO: datos sintéticos → falta token SiAR"),
    ("Envío por WhatsApp (Meta)", "SIMULADO: se imprime → falta alta en Meta y plantilla aprobada"),
    ("Color de la zona RIFEX", "MANUAL (como en el piloto) → API de la Junta pendiente"),
    ("Catálogo, agricultores y umbrales", "INVENTADOS para la demo"),
]


def _webhook(app, mensaje: dict) -> int:
    cuerpo = json.dumps({"entry": [{"changes": [{"value": {"messages": [mensaje]}}]}]}).encode()
    firma = "sha256=" + hmac.new(SECRETO.encode(), cuerpo, hashlib.sha256).hexdigest()
    estado = {}
    b"".join(app({"REQUEST_METHOD": "POST", "PATH_INFO": "/webhook", "CONTENT_LENGTH": str(len(cuerpo)),
                  "wsgi.input": io.BytesIO(cuerpo), "HTTP_X_HUB_SIGNATURE_256": firma},
                 lambda s, h: estado.update(s=s)))
    return int(estado["s"].split()[0])


def _msg(mid, cuando: datetime, texto=None, media=None):
    m = {"from": "34611111111", "from_user_id": TECNICO, "id": mid, "timestamp": str(int(cuando.timestamp()))}
    if media:
        m.update(type="audio", audio={"id": media, "mime_type": "audio/ogg; codecs=opus", "voice": True})
    else:
        m.update(type="text", text={"body": texto})
    return m


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="diario-demo", description="Demo completa con fronteras simuladas")
    p.add_argument("--salida", default="demo_salida")
    p.add_argument("--pausa", type=float, default=0.0, help="segundos entre pasos (para presentar en directo)")
    args = p.parse_args(argv)
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    db = salida / "demo.sqlite"
    if db.exists():
        db.unlink()  # cada demo empieza limpia (solo borra la base de la propia demo)
    (salida / "catalogo_demo.csv").write_text(CATALOGO, encoding="utf-8")
    catalogo = cargar_catalogo(salida / "catalogo_demo.csv")
    juan = catalogo[0]
    reloj = {"ahora": datetime(2026, 10, 5, 8, 0, tzinfo=timezone.utc)}
    wa = WhatsAppSimulado({"audio-juan": FRASE.encode()})
    app = crear_app(db=str(db), catalogo=catalogo, cfg_val=ConfigValidacion(max_capturas=500),
                    tecnicos={TECNICO: "T1"}, verify_token="demo", app_secret=SECRETO, cliente_wa=wa,
                    extraer=extraer_simulado, transcribir=transcribir_simulado,
                    plantilla=("aviso_plaga", "es"), ahora=lambda: reloj["ahora"])

    def paso(titulo):
        time.sleep(args.pausa)
        print(f"\n━━ {titulo}")

    def semaforo(hoy, temp, conteos):
        r = calcular_nivel(juan, zonas=zonas, conteos=conteos, temp_media=temp, config=CFG, hoy=hoy)
        print(f"   🚦 Semáforo de Juan: {r.nivel.name if r.nivel is not None else 'SIN_DATOS'}  ({' | '.join(r.motivos)})")
        return r

    print("🌱 DEMO · Ayudante IA para el técnico del campo (olivar · mosca del olivo)")
    print("   El núcleo es el código real del producto; lo externo aún no conectado sale como [SIMULADO].")

    paso("LUNES 5 oct · RIFEX marca la zona de Don Benito en AMARILLO (apuntado a mano desde el visor)")
    zonas = [Zona("Don Benito", date(2026, 10, 5), Nivel.AMARILLO)]
    semaforo(date(2026, 10, 5), None, [])

    paso("MARTES 6 oct · llega el tiempo de la estación agroclimática")
    # [SIMULADO] la historia del PDF: días templados (24 °C) favorables a la mosca
    dias_templados = lambda url: {"datos": [{"Fecha": f"2026-10-0{d}", "TempMedia": 24.0} for d in (3, 4, 5)]}
    temp = temp_media_siar("DEMO01", dias=3, hoy=date(2026, 10, 6), token="simulado", http_get=dias_templados)
    print(f"   🌡️ [SIMULADO] SiAR: media de los últimos 3 días = {temp:.1f} °C (favorable a la mosca)")
    semaforo(date(2026, 10, 6), temp, [])

    paso("MIÉRCOLES 7 oct, 09:30 · el técnico (Ana) manda un AUDIO por WhatsApp desde la parcela")
    reloj["ahora"] = datetime(2026, 10, 7, 7, 30, tzinfo=timezone.utc)
    mensaje = _msg("wamid.audio1", reloj["ahora"], media="audio-juan")
    print(f"   🔐 webhook firmado → HTTP {_webhook(app, mensaje)}")

    paso("Meta reintenta el mismo mensaje (pasa en la realidad hasta 7 días)")
    _webhook(app, mensaje)
    alm = Almacen(db)
    n = len(alm.fichas_borrador("T1"))
    alm.cerrar()
    print(f"   🔁 mismo mensaje otra vez → no duplica (fichas: {n})")

    paso("El técnico confirma la ficha respondiendo «OK 1»")
    reloj["ahora"] += timedelta(minutes=2)
    _webhook(app, _msg("wamid.ok1", reloj["ahora"], texto="OK 1"))

    paso("Semáforo de Juan con el conteo confirmado")
    alm = Almacen(db)
    r = semaforo(date(2026, 10, 7), temp, conteos_desde_fichas(alm.fichas_confirmadas("T1")))

    paso("Se prepara el aviso para Juan y se propone al técnico")
    reloj["ahora"] += timedelta(hours=5)
    assert r.requiere_aviso(CFG)
    bid = crear_borrador(alm, tecnico_id="T1", parcela=juan, ahora=reloj["ahora"],
                         texto="Juan, tu técnico Ana dice: revisa tus olivos de la parcela 12 esta semana. Te llama mañana.")
    b = alm.borrador(bid)
    alm.cerrar()
    codigo = f"SI {bid}-{b['hash'][:8]}"
    wa.enviar_texto(TECNICO, f"Aviso {bid} para Juan:\n      «{b['texto']}»\n      Responde {codigo} para enviarlo.")

    paso(f"El técnico lo aprueba respondiendo «{codigo}» → sale al agricultor")
    reloj["ahora"] += timedelta(minutes=3)
    _webhook(app, _msg("wamid.si1", reloj["ahora"], texto=codigo))

    paso("El técnico responde otra vez por error → no se envía dos veces")
    _webhook(app, _msg("wamid.si2", reloj["ahora"] + timedelta(minutes=1), texto=codigo))

    paso("Papeleo hecho solo: libro de visitas, datos para RIFEX y borrador de la memoria anual")
    alm = Almacen(db)
    print(f"   📒 {exportar_libro_xlsx(alm, 'T1', salida / 'libro_visitas.xlsx')}")
    print(f"   🗺️ {exportar_rifex_csv(alm, 'T1', salida / 'rifex.csv')}")
    clima = clima_mensual_siar("DEMO01", 2026, hoy=date(2026, 12, 1), token="simulado", http_get=siar_simulado)
    print(f"   📚 {generar_memoria_xlsx(alm, 'T1', catalogo, 2026, salida / 'memoria_2026.xlsx', clima=clima, motivo_sin_clima=None)}"
          "  (clima [SIMULADO])")
    from .panel import generar_panel_html
    panel = generar_panel_html(alm, "T1", catalogo, zonas=zonas, temp_media=lambda m: temp if m == "Don Benito" else None,
                               config=CFG, hoy=date(2026, 10, 7), ruta=salida / "panel.html", simulado=True)
    print(f"   🚦 panel de fincas: {panel}  ← ábrelo en el navegador")
    alm.cerrar()

    print("\n━━ QUÉ ES REAL Y QUÉ ES SIMULADO")
    for que, estado in REAL_SIMULADO:
        print(f"   • {que}: {estado}")
    print("   Plan para hacerlo real: KANBAN.md → «De simulado a real».")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
