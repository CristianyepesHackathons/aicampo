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
.venv/bin/pytest -q
```

| Módulo | Qué hace |
|---|---|
| `catalogo.py` | Socios y parcelas SIGPAC del técnico. Si hay duda entre varias parcelas, pregunta; nunca elige sola |
| `validacion.py` | Revisa la ficha que devuelve la IA. Los datos del socio salen del catálogo, nunca de la IA |
| `semaforo.py` | Semáforo por finca: zona + conteo + clima. Sin datos da "sin datos", nunca verde |
| `almacen.py` | Base de datos SQLite: fichas, mensajes ya vistos (sin duplicados), avisos |
| `avisos.py` | Ningún aviso sale sin el "Sí" del técnico, sobre ese mismo texto, en las últimas 48 h, y una sola vez |
| `exportar.py` | Excel del libro de visitas (anexo V) y CSV de conteos para RIFEX |

**Estado:**
- Terminado: T1–T7, con la historia de Juan del PDF probada de principio a fin.
- Pendiente: T8, la extracción del audio a la ficha con IA. Ver `SPEC-mvp.md` §10–11.

## Reglas del proyecto
- **Nunca subir datos reales de agricultores** (NIF, teléfonos, audios). El `.gitignore` los bloquea.
- **La IA no recomienda tratamientos:** los decide y firma el técnico (RD 1311/2012).
- **No leer RIFEX de forma automática** sin permiso de la Junta de Extremadura.
- **Umbrales del semáforo:** los fija el técnico. Los de los tests son sintéticos.
