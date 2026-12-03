# 🌱 Ayudante IA para el técnico del campo

El técnico agrícola habla al móvil en la parcela. La IA le rellena el papeleo obligatorio (libro de visitas, datos para RIFEX), calcula un **semáforo de riesgo por finca** y prepara un aviso por WhatsApp para el agricultor, que **solo se envía si el técnico lo aprueba**.

- **Cliente:** técnicos de las agrupaciones de pymes agrícolas (ATESVE en Extremadura), que se pagan con ayudas públicas.
- **Piloto:** olivar, mosca del olivo, 3 técnicos.

## Documentos
| Archivo | Qué es |
|---|---|
| `idea-simple-inversores.md` | La idea explicada de forma sencilla (fuente del PDF para inversores) |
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
| `evaluar.py` | `diario-evaluar casos.jsonl --salidas salidas.jsonl`: % de campos que corrige el técnico (A2: ≤ 10 %) y datos **inventados** (deben ser 0) |

**Estado:**
- T1–T9 terminadas, más el clima automático de SiAR: 130 tests. Falta el conjunto de 50 audios reales para medir A2.
- **Sin probar todavía:** la llamada real a la API de Claude y a SiAR (no hay credenciales en este equipo) y la transcripción de audio.

## Reglas del proyecto
- **Nunca subir datos reales de agricultores** (NIF, teléfonos, audios). El `.gitignore` los bloquea.
- **La IA no recomienda tratamientos:** los decide y firma el técnico (RD 1311/2012).
- **No leer RIFEX de forma automática** sin permiso de la Junta de Extremadura.
- **Umbrales del semáforo:** los fija el técnico. Los de los tests son sintéticos.
