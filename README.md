# 🌱 aicampo · Ayudante IA para el técnico del campo · v0.1.0

El técnico agrícola manda un mensaje o un audio por WhatsApp desde la parcela. Con eso:
- **la IA rellena el papeleo obligatorio**: libro de visitas, datos para RIFEX y borrador de la memoria anual;
- **se calcula un semáforo de riesgo por finca**;
- **se prepara un aviso para el agricultor** que **solo sale si el técnico responde "Sí"**.

| | |
|---|---|
| **Cliente** | Técnicos de las agrupaciones de pymes agrícolas (ATESVE). En Extremadura hay 119; 27 son de olivar |
| **Piloto** | Olivar · mosca del olivo · 2–3 técnicos |
| **Estado v0** | ✅ Terminado y probado: 214 tests, CI en cada push e imagen Docker probada. Lo **simulado o pendiente** está en [`KANBAN.md`](KANBAN.md) |

---

## ⚡ Para el jurado y los compañeros: un solo comando
```bash
git clone https://github.com/CristianyepesHackathons/aicampo.git
cd aicampo
./demo.sh                 # para presentar despacio: PAUSA=2 ./demo.sh
```
- **Qué necesitas:** Python ≥ 3.12 **o** Docker. El script elige solo y, si un Python falla, prueba otro o pasa a Docker.
- **Qué no necesitas:** claves ni cuentas.
- **Qué genera:** la carpeta `demo_salida/`, con `panel.html` (ábrelo en el navegador), el libro de visitas, la memoria anual y el CSV para RIFEX.
- **Windows:** usa Git Bash o WSL, o directamente `FORZAR_DOCKER=1 ./demo.sh`.
- **Comprobado en cada push** en una máquina Linux limpia: por Python y por Docker.

---

## 1. Probarlo en 2 minutos, paso a paso (sin claves ni internet)
Requiere Python ≥ 3.12.
```bash
cd mvp
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q                                     # → "214 passed"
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

### 2.2 Antes de empezar: lista de comprobación
- [ ] Tienes **acceso al repo**, que es privado: pide que te añadan en GitHub.
- [ ] El **DNS** del dominio apunta a la IP del servidor (`dig +short TU_DOMINIO`).
- [ ] Los puertos **80 y 443** están libres y abiertos en el firewall.
- [ ] Tienes los **5 secretos**: los 4 de WhatsApp y la clave de Claude. Sin cualquiera de ellos, el contenedor no arranca.
- [ ] Está firmado el **contrato RGPD** con la ATESVE, antes de poner su catálogo real.

### 2.3 Instalar
```bash
git clone https://github.com/CristianyepesHackathons/aicampo.git && cd aicampo/deploy
cp .env.example .env              # rellenar DOMINIO y los secretos (este archivo nunca se sube)
cp -r datos.ejemplo datos         # rellenar datos/catalogo.csv, datos/config.toml y datos/zonas.csv
sudo chown -R 10001:10001 datos   # el contenedor corre como el usuario 10001: necesita escribir aquí la base de datos
docker compose up -d --build
docker compose ps                 # "diario" debe salir healthy
curl https://TU_DOMINIO/salud     # → ok (el primer arranque tarda en obtener el certificado HTTPS)
```

### 2.4 Rellenar `datos/`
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
- **`zonas.csv`:** el color de la zona de RIFEX, apuntado a mano (`municipio,fecha,nivel`; nivel = VERDE, AMARILLO, NARANJA o ROJO) hasta tener acuerdo con la Junta.

### 2.5 Conectar con Meta
En el App Dashboard → WhatsApp → Configuración:
- **Callback URL:** `https://TU_DOMINIO/webhook`;
- **Verify token:** el valor de `.env`;
- suscribirse al campo `messages`.

### 2.6 Operación diaria
**El técnico, por WhatsApp:**
- escribe la visita → recibe "Ficha 3… Responde OK 3";
- responde `OK 3` → la ficha queda confirmada.

**El equipo, desde el servidor** (en `deploy/`; cambiad `T1` por el técnico que toque):
```bash
alias diario='docker compose exec diario diario --db /datos/atesve.sqlite --tecnico T1 --catalogo /datos/catalogo.csv --config /datos/config.toml'
diario semaforo --zonas /datos/zonas.csv
diario aviso crear --socio S1 --texto "Juan, revisa la parcela 12 esta semana."
diario aviso proponer --id 1          # el técnico recibe "Responde SI 1-ab12cd34"
diario panel --salida /datos/panel.html --zonas /datos/zonas.csv
diario exportar --libro /datos/libro.xlsx --rifex /datos/rifex.csv
diario memoria --anio 2026 --salida /datos/memoria_2026.xlsx
```
Los archivos generados aparecen en `deploy/datos/` del servidor.
Cuando el técnico responde `SI 1-ab12cd34`, el aviso sale al agricultor con la plantilla aprobada.

**Copia de seguridad:** `deploy/datos/atesve.sqlite`. Hay que copiarla fuera del servidor cada día; hoy no está automatizado (ver kanban).

### 2.7 Problemas frecuentes
| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `docker compose ps`: `diario` se reinicia sin parar | Falta un secreto o el config está mal | `docker compose logs diario`: el error dice qué falta (sin mostrar valores) |
| Meta no guarda la Callback URL | DNS, certificado aún sin emitir o verify token distinto | `curl https://TU_DOMINIO/salud`; revisar `WHATSAPP_VERIFY_TOKEN` en `.env` y en Meta |
| El técnico escribe y no recibe nada | Su `from_user_id` o teléfono no está en `[whatsapp.tecnicos]` | Ver `docker compose logs diario` y añadirlo al `config.toml`; después `docker compose restart diario` |
| Error 500 en cada mensaje | El contenedor no puede escribir en `datos/` | `sudo chown -R 10001:10001 datos` |
| "No he podido procesar tu mensaje" | Clave de Claude inválida o sin saldo | Revisar `ANTHROPIC_API_KEY` en la consola de Anthropic |
| Todas las fichas salen "parcela no identificada" | `catalogo.csv` vacío o con alias que no coinciden | Rellenar el catálogo y los alias de cada parcela |
| El agricultor no recibe el aviso | Plantilla `aviso_plaga` no aprobada, o nombre distinto en el config | Revisar el estado de la plantilla en Meta; el técnico recibe "No se pudo enviar…" |
| A un audio se le responde "envía el texto" | La transcripción aún no está conectada (ver KANBAN) | Que el técnico escriba el texto (o use el dictado del teclado) |

### 2.8 Qué está comprobado del despliegue
| Comprobación | Estado |
|---|---|
| La imagen se construye; usuario sin privilegios (uid 10001); `/salud` responde 200 y el healthcheck pasa a *healthy* | ✅ probado con Docker local y en CI |
| Verificación de Meta (200 / 403); POST firmado 200 y sin firma 401; base de datos en el volumen; sin secretos en el log | ✅ probado con peticiones HTTP reales al contenedor |
| Si falta algún secreto, el contenedor no arranca y dice cuál | ✅ probado |
| `Caddyfile` | ✅ Caddy 2.11.9 lo da por válido |
| Pasos del §2.3 tal cual (`.env` desde `.env.example`, `datos/`, `chown`, `docker compose up`): queda *healthy* y un webhook firmado se guarda en el volumen | ✅ en CI en cada push (Linux limpio, sin Caddy) |
| Certificado HTTPS real con Caddy y mensajes reales con Meta y Claude | 🤔 **sin probar**: faltan dominio y credenciales |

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
| [`mvp/SPEC.md`](mvp/SPEC.md) | Especificación técnica: criterios de aceptación, reglas y casos límite |
| `Idea-negocio-IA-campo-FINAL.pdf` | La idea explicada de forma sencilla, para inversores |

El material de trabajo (investigación de mercado, plan de negocio, lista y contactos de las ATESVE, borradores de emails) está en la carpeta **`desarrollo/`**, solo en local y fuera del repo (`.gitignore`).
