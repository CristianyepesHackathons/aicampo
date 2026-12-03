# SPEC · MVP "Diario de visitas por voz + semáforo por finca"

Versión 0.1 · 3 dic 2026 · Fuente de la idea: `Idea-negocio-IA-campo-FINAL.pdf` (secciones 4–8).
Etiquetas: **[DATO]** fuente oficial leída · **[DECISIÓN]** tomada por el equipo · **[ABIERTO]** sin resolver.

## 1. Problema y usuario
- **Usuario:** el técnico de una ATESVE (Extremadura) que asesora a pymes de olivar.
- **Problema [DATO]:** para cobrar la ayuda debe:
  - llevar un libro de visitas con los campos del anexo V (Orden de 17 oct 2023);
  - subir conteos a RIFEX en menos de 24 h;
  - avisar a sus socios.
- **Alcance [DECISIÓN]:** olivar, mosca del olivo, 3 técnicos piloto.

## 2. Criterios de aceptación ("terminado")
Cualquiera del equipo debe poder comprobarlos:

| # | Criterio | Cómo se comprueba |
|---|---|---|
| A1 | Un audio de ≤ 60 s produce una ficha en < 2 min. Cada campo tiene valor o `FALTA`; **ninguno se inventa** | Cronómetro + revisión de 10 fichas contra su audio |
| A2 | Sobre 50 audios reales, el técnico corrige ≤ 10 % de los campos | Script `evaluar` sobre el conjunto de prueba corregido |
| A3 | Una parcela que no está en el catálogo nunca se asigna; si coincide con varias, se pregunta | Tests de `catalogo` |
| A4 | El semáforo nunca sale VERDE por falta de datos: sin datos da `SIN_DATOS` | Tests de `semaforo` |
| A5 | Ningún aviso se envía sin aprobación del técnico de esa parcela, sobre **ese mismo texto**, en las últimas 48 h | Tests de `avisos` contra SQLite real |
| A6 | El mismo mensaje recibido dos veces no crea dos fichas ni envía dos avisos | Tests de `almacen` |
| A7 | El Excel del libro tiene una fila por ficha **confirmada** y las columnas 1–12 del anexo V | Test que abre el `.xlsx` real |
| A8 | La historia de Juan del PDF (sección 5) funciona de principio a fin con datos de prueba | Test de extremo a extremo |

## 3. Qué entra y qué no
- **Entra:**
  - catálogo de socios y parcelas;
  - ficha de visita;
  - validación;
  - semáforo por parcela;
  - Excel del libro de visitas;
  - CSV de conteos para copiar a RIFEX;
  - borrador del aviso + aprobación + envío.
- **No entra:**
  - escritura automática en RIFEX (falta permiso);
  - lectura automática de RIFEX (falta permiso: la zona se apunta a mano);
  - satélite, sensores e INE;
  - memoria anual completa;
  - **recomendaciones de tratamiento: nunca las genera la IA** (RD 1311/2012).

## 4. Flujo
```
audio/foto ─► recibir (dedup por id de mensaje)
           ─► transcribir            [interfaz; proveedor ABIERTO]
           ─► extraer (LLM → JSON con esquema; FALTA si no se oyó)
           ─► validar (catálogo, rangos, fechas)
           ─► ficha BORRADOR ─► técnico confirma/corrige ─► ficha CONFIRMADA
                                                             │
                     zona (manual) + clima + conteos ────────┤
                                                             ▼
                                                     semáforo por parcela
                                                             │ ≥ nivel de aviso
                                                             ▼
                                         borrador de aviso ─► aprobación ─► envío
```
Fase A: CLI local, el equipo reenvía los audios. Fase B: webhook de WhatsApp Business. **El núcleo es el mismo en las dos fases.**

## 5. Datos
### 5.1 Catálogo (`catalogo.csv`, uno por técnico)
Se carga desde la relación de socios que la ATESVE ya presentó para pedir la ayuda.

`socio_id, nombre, nif, telefono, sexo, municipio, poligono, parcela, recinto, cultivo, variedad, superficie_ha, alias`

- `alias`: nombres coloquiales separados por `|` (por ejemplo, `la de la carretera|parcela 12`).

### 5.2 Ficha de visita: anexo V [DATO] + datos de plaga
| Campo | Anexo V |
|---|---|
| orden (correlativo por técnico) | 1 |
| actividad (visita, consulta, aviso…) | 2 |
| fecha_actividad | 3 |
| socio: nombre, NIF, sexo | 4 |
| contacto | 5 |
| municipio / polígono / parcela / recinto | 6 |
| cultivo y variedad | 7 |
| superficie | 8 |
| motivo | 9 |
| diagnóstico | 10 |
| recomendación (**la dicta el técnico; la IA solo transcribe**) | 11 |
| tiempo empleado (min) | 12 |
| requiere firma (no socio u oficina) | 13 |
| plaga, capturas, trampa_id, dias_exposicion | — (para RIFEX y el semáforo) |
| fecha_grabacion, fecha_recepcion, mensaje_id, estado (BORRADOR / CONFIRMADA) | — |

Cada campo es un valor o `FALTA`. Los campos ambiguos guardan sus opciones.

### 5.3 Zona (`zonas.csv`, manual y semanal)
`municipio, fecha, nivel` con nivel en {VERDE, AMARILLO, NARANJA, ROJO}. Lo apunta una persona mirando el visor y el boletín.

### 5.4 Configuración por técnico (`config.toml`)
- Umbrales de capturas por trampa y día para AMARILLO, NARANJA y ROJO.
- Rango de temperatura media favorable.
- Edades máximas de los datos de zona y de conteo.
- Nivel a partir del cual se genera un aviso.
- Capturas máximas plausibles.

**El código no trae umbrales agronómicos por defecto:** los pone el técnico. Los tests usan valores sintéticos.

## 6. Reglas del semáforo (deterministas y explicables)
Niveles ordenados: VERDE < AMARILLO < NARANJA < ROJO. `SIN_DATOS` va aparte.

- **R1 Zona.** Se usa el nivel de zona más reciente del municipio, solo si su antigüedad es ≤ `max_edad_zona_dias`. Si no, se considera ausente.
- **R2 Conteo.** Se toma la última ficha confirmada con capturas de esa parcela, con antigüedad ≤ `max_edad_conteo_dias`.
  - tasa = capturas / dias_exposicion;
  - si falta `dias_exposicion`, el conteo se considera ausente; nunca se adivina;
  - nivel por umbrales: ≥ rojo → ROJO; ≥ naranja → NARANJA; ≥ amarillo → AMARILLO; si no, VERDE.
- **R3 Base.** El máximo de los niveles presentes de R1 y R2. Si no hay ninguno → `SIN_DATOS`.
- **R4 Clima.** Si la temperatura media de los últimos N días está dentro del rango favorable y la base es < ROJO, se sube un nivel. Si no hay clima, no cambia y se anota "clima: sin datos".
- **R5 Explicación.** El resultado lleva la lista de motivos, por ejemplo "zona AMARILLO (2026-12-01)", "8 capturas/trampa/día ≥ naranja (5)" o "clima favorable +1".

## 7. Avisos (la regla más importante)
- **Borrador:** se crea si nivel ≥ `nivel_aviso`. Guarda el texto y su hash.
- **Aprobar:** solo puede hacerlo el técnico asignado a la parcela, sobre el hash actual.
- **Enviar:** exige una aprobación del mismo hash con antigüedad ≤ 48 h. Si el texto se edita, la aprobación deja de valer. Cada borrador se envía **como máximo una vez**.
- El texto indica que es un mensaje "preparado con IA y revisado por tu técnico" (ley europea de IA, art. 50).
- **El envío lo bloquea el código**, no el prompt.

## 8. Mapa de módulos (`mvp/src/diario/`)
| Módulo | Función | Estado compartido |
|---|---|---|
| `modelo.py` | Tipos: Nivel, Ficha, Parcela, FALTA | — |
| `catalogo.py` | `cargar_catalogo`, `buscar_parcela` → 0, 1 o N coincidencias | catálogo (solo lectura) |
| `validacion.py` | `validar_ficha` (catálogo, rangos, fechas) | catálogo, config |
| `semaforo.py` | `calcular_nivel(parcela, zonas, fichas, clima, config, hoy)` | zonas y fichas (lectura) |
| `almacen.py` | SQLite: fichas, mensajes vistos, borradores, aprobaciones, envíos | **la base de datos es el estado compartido** |
| `avisos.py` | `crear_borrador`, `aprobar`, `enviar` (con un emisor inyectable) | tablas de avisos |
| `exportar.py` | `exportar_libro_xlsx`, `exportar_rifex_csv` | fichas confirmadas |
| `extraccion.py` | Transcripción → JSON con esquema vía LLM | **[ABIERTO]** proveedor y modelo |
| `cli.py` | Fase A: procesar, confirmar, semáforo, exportar | — |

## 9. Casos límite (cada uno con su test)
1. **Catálogo:**
   - vacío;
   - una coincidencia;
   - varias coincidencias (alias repetido entre socios);
   - el mismo recinto con distinta escritura ("12" frente a "012").
2. **Ficha:**
   - sin parcela;
   - dos parcelas en un audio (dos fichas);
   - capturas negativas o por encima del máximo plausible;
   - fecha futura;
   - días de exposición 0 o ausentes.
3. **Semáforo:**
   - sin zona y sin conteo;
   - zona caducada;
   - conteo caducado;
   - conteo de otra parcela;
   - clima ausente;
   - base ROJO con clima favorable (no pasa de ROJO);
   - una ficha BORRADOR no cuenta.
4. **Mensajes:**
   - el mismo `mensaje_id` dos veces;
   - un audio que llega horas después de grabarse (se usa `fecha_grabacion`).
5. **Avisos:**
   - enviar sin aprobar;
   - aprobar quien no es el técnico;
   - editar después de aprobar;
   - aprobación de hace 49 h;
   - enviar dos veces;
   - fallo del emisor: no se marca como enviado y se puede reintentar.
6. **Exportación:**
   - sin fichas confirmadas: Excel con cabecera y aviso, no un archivo vacío silencioso;
   - los borradores no aparecen.

## 10. Abierto
1. **Transcripción** (Whisper local, API externa…): coste y privacidad. Se decide midiendo en la fase A.
2. **Modelo LLM y salida estructurada:** hay que verificarlo con la documentación de la API de Claude antes de escribir `extraccion.py`.
3. **Formato real de importación de RIFEX:** hay que preguntarlo a Sanidad Vegetal. Hasta entonces, CSV propio.
4. **Marca de tiempo de WhatsApp: RESUELTO [DATO].** La documentación de Meta (webhooks/reference/messages) dice que `timestamp` es el momento en que se dispara el webhook, **no** el de la grabación. Un audio grabado sin cobertura llega con la hora de llegada, así que el plazo real de 24 h para RIFEX puede ser menor que el calculado. Mitigación: el técnico dice la hora en el audio si la grabación es antigua (pendiente de añadir como campo).
5. **Contrato de encargado del tratamiento con cada ATESVE** antes de recibir datos reales.

## 11. Tareas (en orden)
| # | Tarea | Terminada cuando |
|---|---|---|
| T1 | Estructura del proyecto con dependencias fijadas | `pytest` se ejecuta |
| T2 | `modelo` + `catalogo` | tests del caso límite 1 en verde |
| T3 | `semaforo` | tests del caso límite 3 en verde, con mutaciones a mano detectadas |
| T4 | `almacen` + `avisos` | tests de los casos límite 4 y 5 en verde contra SQLite real |
| T5 | `validacion` | tests del caso límite 2 en verde |
| T6 | `exportar` | test del caso límite 6 abriendo el `.xlsx` real |
| T7 | Test de extremo a extremo con la historia de Juan | A8 en verde |
| T8 | `extraccion` (tras revisar la documentación de la API) + CLI de la fase A | 10 audios de prueba procesados |
| T9 | Conjunto de prueba con 50 audios + script `evaluar` | A2 medido |
| T10 | Borrador de la memoria anual (anexo VII) en `.xlsx`: resumen, clima mensual de SiAR (apartado 3), conteos semanales con gráfica (4.4 y 9.2), libro de visitas del año (7) y lista de apartados que completa el técnico | Test que abre el `.xlsx` real. Sin datos, cada hoja lo dice; nunca sale vacía |

**Estado (3 dic 2026):**
- T1–T10 terminadas (la herramienta de T9 lista; faltan los 50 audios reales), el clima de SiAR y la fase B (WhatsApp, §12): 209 tests en verde y en CI, con imagen Docker de despliegue probada, con la demo de Juan ejecutada (`mvp/ejemplo/demo_juan.sh`).
- Mutaciones a mano: 96 de 98 detectadas. Las 2 que sobreviven son equivalentes: hay otra comprobación que ya bloquea lo mismo.
- **Sin probar:** las llamadas reales a Claude, SiAR y Meta (faltan credenciales) y la transcripción de audio (§10.1).
- **Pendiente:** recoger los 50 audios reales y pasarlos por `diario-evaluar` para medir A2. Requiere contrato con la ATESVE antes de recibir datos reales.

## 12. Fase B: WhatsApp (implementada, sin desplegar)
- **Fuente:** documentación oficial de Meta consultada el 3 dic 2026: create-webhook-endpoint, webhooks/reference/messages, business-phone-numbers/media y send-messages. Graph API v27.0.
- **Reglas:**
  - **firma HMAC-SHA256** del cuerpo crudo con el app secret; si no es válida, 401;
  - **verify token** comparado en tiempo constante; si está vacío, se rechaza;
  - **remitentes:** solo los técnicos de `[whatsapp.tecnicos]`, identificados por `from_user_id` o, si no viene, por `from`;
  - **idempotencia:** Meta reintenta hasta 7 días. Mensaje y fichas se guardan en una sola transacción y, si el mensaje ya se vio, no se vuelve a llamar a Claude;
  - **aprobación por WhatsApp:** `SI <n>-<8 primeros caracteres del hash>`. Si el hash no coincide, no se envía;
  - **aviso al agricultor:** con plantilla, porque fuera de la ventana de 24 h Meta no permite texto libre. Si el envío falla, el aviso queda pendiente y se informa al técnico;
  - **respuestas HTTP:** 200 si el error ya se ha comunicado al técnico; 500 solo si es inesperado, para que Meta reintente sin duplicar;
  - **log sin query string:** el GET de verificación lleva el verify token en la URL.
- **Pendiente:**
  - transcripción de audio (§10.1);
  - verificación de la empresa en Meta y aprobación de la plantilla;
  - despliegue con HTTPS;
  - pasar de `wsgiref` a un servidor de producción;
  - un campo "hora de grabación" dicha por el técnico (§10.4).
