# 🌱 aicampo · Ayudante IA para el técnico del campo · v0.1.0

El técnico agrícola manda un mensaje o un audio por WhatsApp desde la parcela. Con eso:
- **la IA rellena el papeleo obligatorio**: libro de visitas, datos para RIFEX y borrador de la memoria anual;
- **se calcula un semáforo de riesgo por finca**;
- **se prepara un aviso para el agricultor** que **solo sale si el técnico responde "Sí"**.

| | |
|---|---|
| **Cliente** | Técnicos de las agrupaciones de pymes agrícolas (ATESVE). En Extremadura hay 119; 27 son de olivar |
| **Piloto** | Olivar · mosca del olivo · 2–3 técnicos |
| **Estado v0** | ✅ Terminado y probado: 209 tests, CI en cada push e imagen Docker probada. Lo **simulado o pendiente** está en [`KANBAN.md`](KANBAN.md) |

---

## 1. Probarlo en 2 minutos (sin claves ni internet)
Requiere Python ≥ 3.12.
```bash
cd mvp
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q                                     # → "209 passed"
.venv/bin/diario-demo --salida demo_salida --pausa 2    # historia completa (WhatsApp, IA y clima SIMULADOS)
open demo_salida/panel.html                             # panel con el semáforo de las fincas
```
La demo cuenta la historia de Juan de principio a fin y genera:
- `libro_visitas.xlsx`;
- `rifex.csv`;
- `memoria_2026.xlsx`;
- `panel.html`.

Al final de la demo se indica qué es real y qué es simulado. Guion para presentarla: [`DEMO.md`](DEMO.md).

---

## 2. Desplegar el servidor de WhatsApp (producción del piloto)
**Qué hace falta:**
- un servidor Linux con Docker y Docker Compose;
- un dominio que apunte a él;
- los puertos 80 y 443 abiertos.

Caddy obtiene el certificado HTTPS automáticamente.

### 2.1 Requisitos externos (una sola vez)
| Qué | Dónde | Para qué |
|---|---|---|
| App de WhatsApp Business verificada: *token*, *phone number id* y *app secret* | Meta App Dashboard → WhatsApp → API Setup | Recibir y enviar mensajes |
| *Verify token* (una cadena que inventáis) | Lo pegáis en Meta y en `.env` | Que Meta verifique el webhook |
| Plantilla de utilidad `aviso_plaga` (idioma `es`, parámetro `{{mensaje}}`) **aprobada** | Meta → plantillas | Avisar a agricultores que no os han escrito en las últimas 24 h (norma de Meta) |
| Clave de la API de Claude | Consola de Anthropic | Convertir el mensaje del técnico en ficha |
| (Opcional) Token de SiAR | Alta en REGEUS del MAPA | Clima real en el semáforo y en la memoria |

### 2.2 Instalar
```bash
git clone https://github.com/CristianyepesHackathons/aicampo.git && cd aicampo/deploy
cp .env.example .env              # rellenar: DOMINIO y secretos (este archivo nunca se sube)
cp -r datos.ejemplo datos         # rellenar datos/catalogo.csv y datos/config.toml
docker compose up -d --build
curl https://TU_DOMINIO/salud     # → ok
```

### 2.3 Rellenar `datos/`
- **`catalogo.csv`:** socios y parcelas de la ATESVE.
  - Columnas: `socio_id, nombre, nif, telefono, sexo, municipio, poligono, parcela, recinto, cultivo, variedad, superficie_ha, alias`.
  - En `alias` van los nombres coloquiales separados por `|`.
  - ⚠️ Contiene datos personales: **antes hay que firmar el contrato RGPD** con la ATESVE.
- **`config.toml`:**
  - `[semaforo]`: umbrales de capturas por trampa y día **fijados por el técnico**; los del ejemplo son inventados.
  - `[validacion]`: valores máximos plausibles.
  - `[whatsapp]`: plantilla y técnicos.
  - `[whatsapp.tecnicos]`: relaciona el `from_user_id` (o el teléfono) de cada técnico con su id (`T1`…).
  - `[clima.estaciones]` (opcional): relaciona cada municipio con su código de estación SiAR.
- **Zona de RIFEX:** se apunta a mano en un `zonas.csv` (`municipio,fecha,nivel`) hasta tener acuerdo con la Junta.

### 2.4 Conectar con Meta
En el App Dashboard → WhatsApp → Configuración:
- **Callback URL:** `https://TU_DOMINIO/webhook`;
- **Verify token:** el valor de `.env`;
- suscribirse al campo `messages`.

### 2.5 Operación diaria
**El técnico, por WhatsApp:**
- escribe la visita → recibe "Ficha 3… Responde OK 3";
- responde `OK 3` → la ficha queda confirmada.

**El equipo, desde el servidor:**
```bash
docker compose exec diario diario --db /datos/atesve.sqlite --tecnico T1 --catalogo /datos/catalogo.csv --config /datos/config.toml semaforo --zonas /datos/zonas.csv
docker compose exec diario diario … aviso crear --socio S1 --texto "Juan, revisa la parcela 12 esta semana."
docker compose exec diario diario … aviso proponer --id 1      # el técnico recibe "Responde SI 1-ab12cd34"
docker compose exec diario diario … panel --salida /datos/panel.html --zonas /datos/zonas.csv
docker compose exec diario diario … exportar --libro /datos/libro.xlsx --rifex /datos/rifex.csv
docker compose exec diario diario … memoria --anio 2026 --salida /datos/memoria_2026.xlsx
```
(`…` = `--db /datos/atesve.sqlite --tecnico T1 --catalogo /datos/catalogo.csv --config /datos/config.toml`.)
Cuando el técnico responde `SI 1-ab12cd34`, el aviso sale al agricultor con la plantilla aprobada.

**Copia de seguridad:** `deploy/datos/atesve.sqlite`. Hay que copiarla fuera del servidor cada día; hoy no está automatizado (ver kanban).

### 2.6 Qué está comprobado del despliegue
| Comprobación | Estado |
|---|---|
| La imagen se construye; usuario sin privilegios (uid 10001); `/salud` responde 200 y el healthcheck pasa a *healthy* | ✅ probado con Docker local |
| Verificación de Meta (200 / 403); POST firmado 200 y sin firma 401; base de datos en el volumen; sin secretos en el log | ✅ probado con peticiones HTTP reales al contenedor |
| Si falta algún secreto, el contenedor no arranca y dice cuál | ✅ probado |
| `Caddyfile` | ✅ Caddy 2.11.9 lo da por válido |
| `compose.yaml` completo, certificado real y mensajes reales con Meta y Claude | 🤔 **sin probar**: faltan servidor, dominio y credenciales |

---

## 3. Uso sin servidor (fase A, CLI)
Para procesar a mano el texto que mandan los técnicos (necesita `ANTHROPIC_API_KEY` en el entorno):
```bash
.venv/bin/diario --db t1.sqlite --tecnico T1 --catalogo catalogo.csv --config config.toml \
    procesar --mensaje-id m1 --fecha-grabacion 2026-10-07T09:30:00+02:00 --texto "Parcela 12 de Juan, ocho moscas en un día"
```
**Comandos:**
- `corregir`;
- `confirmar`;
- `semaforo`;
- `panel`;
- `aviso crear|aprobar|proponer|enviar`;
- `exportar`;
- `memoria`.

Además, `diario-evaluar` mide la calidad de la IA con audios reales.

---

## 4. Cómo está hecho
| Módulo (`mvp/src/diario/`) | Qué hace |
|---|---|
| `extraccion.py` | Texto del técnico → fichas con Claude y un esquema JSON estricto. Lo que no se dijo queda `null`; la fecha y los datos del socio no los decide la IA |
| `catalogo.py` · `validacion.py` | Parcelas SIGPAC del técnico. Si hay duda, pregunta; nunca elige sola. Los datos del socio salen del catálogo |
| `semaforo.py` | Zona + conteo + clima → nivel con su porqué. Sin datos = "SIN DATOS", nunca verde |
| `almacen.py` | SQLite. Mensaje y fichas en una sola transacción: sin duplicados ni pérdidas |
| `avisos.py` | Ningún aviso sale sin el "Sí" del técnico sobre ese mismo texto, en menos de 48 h y una sola vez |
| `whatsapp.py` · `servidor.py` | Webhook de Meta: firma HMAC, BSUID, reintentos, `OK n` y `SI n-código`, plantillas, `/salud` |
| `clima.py` | SiAR: media de los días completos; con menos de la mitad de días con dato, "sin datos". El token nunca se muestra |
| `exportar.py` · `memoria.py` · `panel.py` | Libro de visitas (anexo V), CSV para RIFEX, memoria anual (anexo VII) con gráficas y panel HTML |
| `evaluar.py` | A2: % de campos corregidos (≤ 10 %) y datos inventados (deben ser 0) |
| `simulacion.py` | `diario-demo`: la historia completa con las piezas externas simuladas y marcadas |

**Reglas del proyecto:**
- **No subir nunca datos reales** de agricultores: el `.gitignore` los bloquea.
- **La IA no recomienda tratamientos:** los decide y firma el técnico (RD 1311/2012).
- **No leer RIFEX de forma automática** sin permiso de la Junta.
- **Los secretos solo van en `.env` o en variables de entorno.**

## 5. Documentos
| Archivo | Qué es |
|---|---|
| [`KANBAN.md`](KANBAN.md) | **Qué queda**: lo simulado, lo fijado a mano en el código y los siguientes pasos |
| [`DEMO.md`](DEMO.md) | Guion de la presentación y respuestas a preguntas probables |
| [`SPEC-mvp.md`](SPEC-mvp.md) | Especificación: criterios de aceptación, reglas y casos límite |
| `idea-simple-inversores.md` · `Idea-negocio-IA-campo-FINAL.pdf` | La idea explicada de forma sencilla, para inversores |
| `lista-atesve.md` · `atesve-extremadura.csv` | Las 119 ATESVE (DOE 2026) y la lista de llamadas de olivar |
| `oportunidad-extremadura-rifex-atesve.md` | Investigación: RIFEX, ayudas y base legal |
| `plan-negocio-inversor.md` · `estrategia-negocio-ia-campo.md` · `investigacion-ia-agricultura-espana.md` | Plan de negocio, estrategia y competencia |
