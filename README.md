# 🌱 Ayudante IA para el técnico del campo

El técnico agrícola habla al móvil en la parcela. La IA le rellena el papeleo obligatorio (libro de visitas, datos para RIFEX), calcula un **semáforo de riesgo por finca** y prepara un aviso por WhatsApp para el agricultor, que **solo se envía si el técnico lo aprueba**.

- **Cliente:** técnicos de las agrupaciones de pymes agrícolas (ATESVE en Extremadura), que se pagan con ayudas públicas.
- **Piloto:** olivar, mosca del olivo, 3 técnicos.

## Documentos
| Archivo | Qué es |
|---|---|
| `idea-simple-inversores.md` | La idea explicada de forma sencilla (fuente del PDF para inversores) |
| `DEMO.md` | Guion para presentar la demo (`diario-demo`), con respuestas a las preguntas probables |
| `KANBAN.md` | Qué queda, quién lo hace y qué está bloqueado |
| `SPEC-mvp.md` | Especificación del MVP: criterios de aceptación, reglas, casos límite, tareas |
| `oportunidad-extremadura-rifex-atesve.md` | Investigación: RIFEX, ayudas ATESVE, base legal, fuentes |
| `plan-negocio-inversor.md` / `.pdf` | Plan de negocio completo |
| `estrategia-negocio-ia-campo.md` | Estrategia, dolores, competencia y riesgos |
| `investigacion-ia-agricultura-espana.md` | Competidores en el mundo y fuentes de datos |

## Código (`mvp/`)
Requiere Python ≥ 3.12.

```bash
cd mvp
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q              # tests
bash ejemplo/demo_juan.sh        # demo de la historia de Juan con datos sintéticos (sin API)
.venv/bin/diario-demo --salida demo_salida --pausa 2   # demo COMPLETA de la presentación (WhatsApp, IA, SiAR simulados)
```

### Uso real (fase A): el equipo procesa los audios que mandan los técnicos
1. **Transcribir el audio.** La API de Claude no acepta audio: la transcripción es una pieza aparte, todavía por decidir.
2. **Procesar** (necesita credenciales de la API en la variable `ANTHROPIC_API_KEY`; **nunca en el repo**):
   ```bash
   .venv/bin/diario --db datos_reales/t1.sqlite --tecnico T1 --catalogo datos_reales/catalogo_t1.csv \
       --config datos_reales/config_t1.toml \
       procesar --mensaje-id <id> --fecha-grabacion 2026-10-07T09:30:00+02:00 --texto "Parcela 12 de Juan, 8 moscas…"
   ```
3. Si sale **NO confirmable**, corregir con `corregir --ficha N --campo texto_parcela --valor "la del pozo"` y después `confirmar --ficha N`.
4. Ver el riesgo de cada finca: `semaforo --zonas zonas.csv`. La zona se apunta a mano desde el visor de RIFEX. La temperatura sale de **SiAR** si el config tiene `[clima.estaciones]` y está definido `SIAR_TOKEN`; si no, se indica a mano con `--temp 24`. Si SiAR falla, el semáforo avisa y muestra "clima: sin datos".
5. Aviso al agricultor: `aviso crear` → el técnico lo lee → `aviso aprobar --hash …` → `aviso enviar`. En la fase A, el texto aprobado se copia a WhatsApp a mano.
6. Exportar: `exportar --libro libro.xlsx --rifex rifex.csv`.
7. **Borrador de la memoria anual** (anexo VII): `memoria --anio 2026 --salida memoria_2026.xlsx`. Incluye el resumen (socios por sexo y superficie), el clima mensual de SiAR, los conteos semanales con una gráfica por plaga y el libro de visitas del año. La hoja Resumen lista lo que tiene que redactar el técnico.

**Modelo:**
- Por defecto, `claude-opus-5-5`, con respaldo automático del servidor si el modelo rechaza la petición.
- Se cambia con `DIARIO_MODELO`, por ejemplo `claude-haiku-5-5`, que es más barato. **Decidirlo midiendo con audios reales.**

| Módulo | Qué hace |
|---|---|
| `extraccion.py` | Transcripción → fichas con un esquema JSON estricto. Lo que no se dijo queda `null`; la fecha y los datos del socio no los decide la IA |
| `catalogo.py` | Socios y parcelas SIGPAC del técnico. Si hay duda entre varias parcelas, pregunta; nunca elige sola |
| `validacion.py` | Revisa la ficha que devuelve la IA. Los datos del socio salen del catálogo |
| `semaforo.py` | Semáforo por finca: zona + conteo + clima. Sin datos da "sin datos", nunca verde |
| `almacen.py` | Base de datos SQLite. El mensaje y sus fichas se guardan juntos, en una sola operación (sin duplicados y sin pérdidas) |
| `avisos.py` | Ningún aviso sale sin el "Sí" del técnico, sobre ese mismo texto, en las últimas 48 h, y una sola vez |
| `exportar.py` | Excel del libro de visitas (anexo V) y CSV de conteos para RIFEX |
| `cli.py` | Línea de comandos de la fase A: `procesar`, `corregir`, `confirmar`, `semaforo`, `aviso`, `exportar` |
| `clima.py` | Temperatura media de los días completos anteriores desde la API de SiAR. Si hay menos de la mitad de los días con dato, da "sin datos". El token nunca se muestra |
| `whatsapp.py` | WhatsApp Cloud API: verificación del webhook, firma HMAC, lectura de mensajes, envío de texto y plantillas, descarga de audios |
| `servidor.py` | Fase B: `diario-servidor`, el webhook. El técnico escribe → ficha; `OK n` → confirma; `SI n-código` → envía el aviso al agricultor |
| `memoria.py` | Borrador de la memoria anual (anexo VII) en `.xlsx`. Las hojas sin datos lo dicen; nunca salen vacías |
| `evaluar.py` | `diario-evaluar casos.jsonl --salidas salidas.jsonl`: % de campos que corrige el técnico (A2: ≤ 10 %) y datos **inventados** (deben ser 0) |

**Estado:**
- T1–T10 (incluido el borrador de memoria anual), el clima de SiAR y la fase B (WhatsApp) terminados: 199 tests, ejecutados también en GitHub Actions en cada push. Falta el conjunto de 50 audios reales para medir A2.
- **Sin probar todavía:** las llamadas reales a Claude, SiAR y Meta (no hay credenciales en este equipo) y la transcripción de audio. El servidor sí se ha probado como proceso real con peticiones HTTP: verificación, firma y log.

### Fase B: WhatsApp automático (`diario-servidor`)
1. **En Meta (App Dashboard):** crear la app de WhatsApp Business, verificar la empresa y obtener el token, el *phone number id* y el *app secret*. Inventar un *verify token*.
2. **Plantilla de utilidad** para los avisos a agricultores. Meta solo permite texto libre dentro de las 24 h siguientes a que el usuario escriba; fuera de ese plazo hace falta una plantilla aprobada. Propuesta: nombre `aviso_plaga`, idioma `es`, cuerpo *"Aviso de tu técnico de sanidad vegetal: {{mensaje}}"*. **Sin comprobar** que Meta apruebe una plantilla cuyo cuerpo es casi todo variable.
3. **Arrancar el servidor:**
   ```bash
   export WHATSAPP_TOKEN=… WHATSAPP_PHONE_NUMBER_ID=… WHATSAPP_APP_SECRET=… WHATSAPP_VERIFY_TOKEN=… ANTHROPIC_API_KEY=…
   .venv/bin/diario-servidor --db datos_reales/atesve.sqlite --catalogo datos_reales/catalogo.csv --config datos_reales/config.toml
   ```
   Escucha en `127.0.0.1:8080`. Para que Meta llegue, hay que publicarlo con HTTPS (proxy inverso o túnel) y poner la URL `https://…/webhook` en *Callback URL*.
4. **Flujo del técnico por WhatsApp:**
   - escribe la visita → recibe "Ficha 3: … Responde OK 3";
   - escribe `OK 3` → la ficha queda confirmada;
   - el equipo lanza `diario … aviso crear` y después `aviso proponer --id 4` → el técnico recibe el texto con `SI 4-ab12cd34`;
   - lo responde → el aviso sale al agricultor con la plantilla.
   - El código de 8 caracteres identifica el texto exacto que leyó: si el texto cambia, la aprobación no vale.
5. **Seguridad:**
   - se rechazan las peticiones sin firma válida (401);
   - se ignoran los remitentes que no son técnicos;
   - los reintentos de Meta no duplican fichas ni vuelven a llamar a Claude;
   - el log no guarda la query string, que lleva el verify token.
6. **Pendiente:**
   - los audios responden "envía el texto" hasta que se decida cómo transcribirlos;
   - `wsgiref` sirve para el piloto, no para producción.

## Reglas del proyecto
- **Nunca subir datos reales de agricultores** (NIF, teléfonos, audios). El `.gitignore` los bloquea.
- **La IA no recomienda tratamientos:** los decide y firma el técnico (RD 1311/2012).
- **No leer RIFEX de forma automática** sin permiso de la Junta de Extremadura.
- **Umbrales del semáforo:** los fija el técnico. Los de los tests son sintéticos.
