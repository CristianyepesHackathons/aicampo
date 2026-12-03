# IA para la agricultura en España: competidores, hueco de mercado y cómo aterrizar la idea

> Documento de trabajo del grupo 4. Investigación hecha el 2 de diciembre de 2026 con búsquedas web.
> Base: la lluvia de ideas del equipo, las notas del mentor, el documento *"Idea asistente preventivo para cultivos"* y la charla de Carlos Laguna (*IA en la empresa*).
>
> **Cómo leerlo.** Cada dato lleva una etiqueta:
> - **[DATO]** lo dice una fuente, enlazada al final.
> - **[DECLARADO]** lo dice la propia empresa y nadie lo ha verificado de forma independiente.
> - **[HIPÓTESIS]** es una idea nuestra que hay que validar con agricultores.
> - **[SIN COMPROBAR]** no lo he podido verificar.
>
> No hay ningún precio ni cifra inventados. Donde falta el dato, se dice.

---

## 0. Resumen en 10 líneas

1. **Lo que queremos hacer ya existe en parte, y algunos lo hacen en España.** BASF (xarvio, con versión para viña en España), Bayer (SAPIA, presentada en España en 2025) e Hispatec (Margaret, que funciona por WhatsApp) ya ofrecen asistentes de IA para el campo. También hay apps pequeñas como HelpMeAgro (Almería y Murcia) y AIgro.
2. **"Trazar todos los cultivos de España" no nos diferencia.** Los grandes ya adaptan sus modelos al país, y abarcar todos los cultivos a la vez es imposible para un MVP. El propio docx del equipo lo dice: **un cultivo y una zona**.
3. **Donde vemos hueco [HIPÓTESIS]:** el **pequeño agricultor**, con un asistente **neutral** (que no vende fitosanitarios ni semillas), por **WhatsApp y voz**, conectado a los **datos públicos españoles** (AEMET, SiAR, RAIF) y que **guarde el conocimiento de los agricultores que se jubilan**.
4. **El dolor más fuerte y con fecha es el cuaderno digital.** Los tratamientos fitosanitarios tendrán que anotarse en formato digital desde el **1 de enero de 2027** [DATO, con matices entre fuentes]. Un asistente al que le dictas por voz "he echado X en la parcela 3" y te rellena el cuaderno resuelve un problema obligatorio. Un consejo sobre el tiempo es solo algo "útil de tener".
5. **Hay un límite legal.** En España, recomendar tratamientos fitosanitarios corresponde a un **asesor GIP inscrito en el ROPO** (RD 1311/2012), salvo en cultivos exentos. La IA **no puede recetar**: informa, avisa y deriva al asesor.
6. **El mejor canal es probablemente la cooperativa [HIPÓTESIS].** En España hay unas **3.669 cooperativas** con casi **1,2 millones de socios** [DATO MAPA 2026]. Venderles a ellas resuelve la confianza, la distribución y el asesor GIP de una vez.
7. **Pendiente:** hablar con 10–15 agricultores y 3 técnicos de cooperativa antes de escribir más código.

---

## 1. La idea, tal como está hoy

**Problema en una línea [HIPÓTESIS]:** el pequeño agricultor toma decisiones diarias (regar, tratar, cosechar) con información dispersa (el tiempo, los avisos de plagas, la experiencia de los mayores) que no consigue convertir en acciones para *su* parcela. Además, ese conocimiento se pierde con cada jubilación.

**Datos que respaldan el contexto:**
- España tenía **914.871 explotaciones agrícolas** en 2020, un 7,6 % menos que en 2009 [DATO INE].
- El **41,27 %** de los titulares que además eran jefes de explotación tenía **65 años o más**. Los **menores de 40 eran el 8,6 %** [DATO MAPA / Maldita].
- Solo el **10 %** de los socios de cooperativas tiene menos de 40 años [DATO MAPA 2026].
- El **94 %** de los agricultores españoles usa smartphone, pero solo el **21 %** usa software agrario especializado [DATO de una presentación que cita al JRC y al MAPA; habría que ir al informe original].

Ese hueco entre el 94 % que tiene móvil y el 21 % que usa software agrario es la oportunidad: el agricultor ya tiene el móvil y WhatsApp, pero no usa apps agrícolas.

**Lo que dijo el mentor (de las notas):**
- Vender soluciones, no producto: "la piedra en el zapato" tiene que ser grande.
- El MVP sirve para validar la hipótesis, no es un producto a medias.
- Distinguir entre **usuario** (el agricultor) y **cliente** (quien paga, que puede ser otro).
- Que el cliente lo vea como un retorno (ROI) y no como un gasto.
- Hacer estudio de competidores y de mercado (TAM/SAM/SOM).
- Validar con el cliente cinco cosas: el problema, sus necesidades, qué usa hoy, cuánto pagaría y si nuestra solución le sirve.

---

## 2. Competidores: qué ofrecen

### 2.1 Tabla resumen

| Empresa / producto | País | Para quién | Canal | Foto → diagnóstico | Tiempo / alertas | Conocimiento / comunidad | En España | Precio |
|---|---|---|---|---|---|---|---|---|
| **Plantix** (PEAT) | Alemania / India | Pequeño agricultor | App | Sí (≈780 daños en 30 cultivos [DECLARADO por terceros]) | Tiempo local, alertas de enfermedad | Foro de la comunidad | No consta foco | Gratis o freemium [fuentes contradictorias] |
| **Agrio** (Saillog) + chatbot *Harvie* | Israel | Agricultor, asesor, jardinero | App | Sí | Alertas de plagas y riesgo según el tiempo, GDD, previsión hiperlocal | Chat multimodal | [SIN COMPROBAR] | Gratis con compras dentro de la app; precios no públicos |
| **xarvio FIELD MANAGER** (BASF) | Alemania | Agricultor mediano y grande | App y web | No es el foco | Momento óptimo de tratamiento por zona, mapas de dosis variable por satélite | No | **Sí: "xarvio para Viña" desde dic. 2025** | App gratis con compras; el servicio de protección se cobra por ha y campaña; sin tarifa pública en España |
| **Climate FieldView** (Bayer) | EE. UU. | Gran cultivo extensivo | App, web y maquinaria | No | Rendimiento, dosis variable, mapas | No | No consta | Canadá: prueba gratis y planes **desde 499 $/año** [DATO]; sin precio en Europa |
| **SAPIA** (Bayer España) + asistente *Harvie* | España (Bayer) | Agricultor + técnico | Plataforma | Sí (imágenes de campo) | Avisos y consulta 24/7 | **Conecta al agricultor con su técnico**; recetas digitales; catálogo de variedades y fitosanitarios | **Sí, presentada en Fruit Attraction 2025** | [SIN COMPROBAR] |
| **Cropwise AI** (Syngenta) | Suiza | Agricultor y asesor | App | — | Recomendaciones agronómicas y de semilla | Chatbot generativo (**2 M de usuarios** [DECLARADO, ene. 2026]) | Europa "prevista" en 2024 [SIN COMPROBAR hoy] | [SIN COMPROBAR] |
| **Margaret Professional Assistant** (Hispatec) | **España** (Almería) | **Empresas** hortofrutícolas | **WhatsApp (texto y voz)**, ERP | Reconocimiento de imagen (VR) | Satélite (SatData), planificador | Informes que usan el registro oficial de fitosanitarios | Sí, es española | Sin precio público |
| **HelpMeAgro** | España | Hortofrutícola de invernadero (Almería, Andalucía, Murcia) | Plataforma con asistente | Identificación de plagas y enfermedades | Riego, plan de fertilización | — | Sí, en una sola región | [SIN COMPROBAR] |
| **AIgro** | España [SIN COMPROBAR] | Agricultor con estación meteorológica | App iPhone (gratis) | — | Estado de las estaciones, plagas probables | Recomienda productos "validados por el MAPAMA" | Sí | Gratis |
| **xFarm** (+ *xFarm Agent*) | Italia (filial en España) | Agricultor y técnico | App + **asistente en WhatsApp** | — | Cuaderno de campo, agricultura de precisión | Inscrito como cuaderno digital comercial (País Vasco) | Sí | Su web muestra *xFarm Agent* con **150 €/año** y **99 €/año por número de teléfono** [DATO; no queda claro qué incluye cada uno] |
| **Agroptima** (del **Grupo Isagri** desde dic. 2022) | España / Francia | Agricultor | App (**funciona sin cobertura**) | No | No | Cuaderno de explotación oficial, PAC, SIGPAC | Sí | Por presupuesto; Capterra indica "desde 498 $" sin periodo [DATO poco fiable] |
| **Cesens** (Encore Lab, Logroño) | España | Viña y frutales | Estación + app | No | **Más de 50 modelos predictivos de enfermedades** [DECLARADO] | No | Sí | Pago único o SaaS, sin cifras públicas |
| **Farmer.Chat** (Digital Green) | India / ONG | Pequeño agricultor y técnicos de extensión | **WhatsApp y Telegram, texto y audio** | — | Recomendaciones por cultivo y lugar | RAG sobre vídeos y guías oficiales | No (India, Etiopía, Kenia, Nigeria, Nepal) | Gratis para el agricultor; **de 35 $ a 0,35 $ por agricultor** frente a la extensión tradicional [DECLARADO] |
| **Instacrops** | Chile | Frutales | **WhatsApp ("seremos 100 % WhatsApp")** | Conteo de fruta | Riego autónomo (InstaDrop, más de 250 predios, **25–30 % de ahorro de agua** [DECLARADO]), heladas | Agentes personalizables | No | Anunciaron un agente gratuito [fecha SIN COMPROBAR] |
| **Kilimo** | Argentina | Regadío | Plataforma | No | Riego por satélite + tiempo (ET) | — | No consta en España | Ha pasado de SaaS a **pagar al agricultor por el agua ahorrada** (créditos de agua) |
| **Tellia** (Tellia Lite) | EE. UU. | Asesor independiente y agricultor | **Voz, sin conexión** | No | No | **Notas de campo por voz y preguntas sobre el propio historial** | No | **20 $/usuario/mes** (oct. 2026) [DATO] |
| **Asymetree** (spin-off del CSIC) | España | Olivar, almendro, pistacho, viña, cítricos | Sensores + IA | No | Riego árbol a árbol | — | Sí | [SIN COMPROBAR] |
| **GO SmartOlivar** (UPA) | España | Olivar | — | — | Predicción de cosecha + recomendaciones | — | Proyecto 2026–2029, aún no es producto | Financiación pública |

### 2.2 Qué nos enseña cada grupo

**Grandes del sector (BASF, Bayer, Syngenta).** Tienen dinero, datos y presencia en España, y adaptan sus modelos al país (por ejemplo, la viña). Su punto débil, que es nuestra [HIPÓTESIS], es que **venden fitosanitarios y semillas**, así que su consejo no es neutral. Además, se centran en explotaciones medianas y grandes.

**Software de gestión español (Hispatec, Agroptima, xFarm).** Dominan el cuaderno de campo y la gestión. Hispatec ya usa WhatsApp, pero vende a **empresas**, no al pequeño agricultor.

**Diagnóstico por foto (Plantix, Agrio).** Es una función casi gratuita y comoditizada. **Si lo único que hacemos es "foto → consejo", competimos contra apps gratis.** Sirve como gancho, no como negocio.

**WhatsApp y voz (Farmer.Chat, Instacrops, Tellia, xFarm Agent).** Confirman que el canal funciona y ya se cobra: entre 20 $ al mes y 99–150 € al año. La lección de Farmer.Chat: **empezaron dando la herramienta a los técnicos y no directamente al agricultor**, para reducir el riesgo de dar consejos equivocados.

**Riego (Kilimo, Instacrops, Asymetree).** El ahorro de agua es medible: el **ROI** que pedía el mentor. Kilimo incluso cobra a terceros por el agua ahorrada.

---

## 3. Dónde está nuestro hueco (y dónde no)

### 3.1 Lo que NO nos diferencia
- "Usamos IA" o "un modelo predictivo": todos lo dicen.
- "Foto → diagnóstico": Plantix y Agrio lo dan gratis.
- "Adaptado a España": BASF, Bayer, Hispatec y Cesens ya lo están.
- "Todos los cultivos de España": no se puede validar ni construir a la vez, y nadie compra cobertura, compra la solución a **su** problema.

### 3.2 Lo que SÍ podría diferenciarnos [HIPÓTESIS a validar]

| # | Diferencial | Por qué podría ser defendible |
|---|---|---|
| 1 | **Neutralidad**: no vendemos productos | Los grandes tienen conflicto de interés. A la cooperativa y al agricultor les interesa un consejo neutral. |
| 2 | **Pensado para el pequeño agricultor de más de 50 años**: WhatsApp, voz, castellano y lenguaje del campo, sin app nueva | Es el 94 % que tiene móvil frente al 21 % que usa software agrario. |
| 3 | **Voz → cuaderno digital** con la obligación de 2027 como gancho | Es un dolor obligatorio, con fecha y con multa. Tellia demuestra que dictar por voz funciona, pero no existe en castellano ni conectado al cuaderno español [SIN COMPROBAR que no exista]. |
| 4 | **Memoria del campo**: capturar el saber de los agricultores mayores (notas de voz, "en esta zona nunca se siembra antes de…") y usarlo para el asistente | Es el activo que nadie tiene y crece con cada usuario (efecto red de datos). Encaja con el relevo generacional. |
| 5 | **Datos públicos españoles integrados** (AEMET, SiAR, RAIF y los avisos de cada comunidad autónoma) | Están dispersos y en formatos poco amables. Juntarlos por parcela es trabajo pesado que da ventaja. |
| 6 | **Canal cooperativa**: la herramienta es para el técnico de la cooperativa y el agricultor la recibe por WhatsApp | Resuelve la confianza, la distribución, el asesor GIP legal y quién paga. |

**Propuesta de posicionamiento (borrador):**
> *"El técnico de bolsillo de tu cooperativa: le hablas por WhatsApp, te avisa antes de que pase algo en tu parcela, te rellena el cuaderno y guarda lo que sabes para quien venga detrás."*

---

## 4. Qué datos necesitamos y de dónde salen

### 4.1 Datos públicos (para arrancar)

| Fuente | Qué da | Acceso | Coste | Estado |
|---|---|---|---|---|
| **AEMET OpenData** | Observación, predicción y climatologías históricas. Histórico de unas **12.000 estaciones, ~3.300 activas** | API REST con API key gratuita | Gratis (algunos productos no) | [DATO] |
| **SiAR (MAPA)** | Datos agroclimáticos de regadío: semihorarios, diarios, semanales y mensuales; **ET0 (evapotranspiración)**, déficit hídrico | Web, CSV y **API** | Gratis | [DATO] 461 estaciones según una presentación del MAPA; ">500" según una nota de 2021 |
| **RAIF (Andalucía)** | Seguimiento de plagas por cultivo y provincia, informes semanales, más de 200 estaciones | Web, boletines y app | Gratis | [DATO]. Solo Andalucía; otras comunidades tienen redes propias [SIN COMPROBAR] |
| **Registro oficial de productos fitosanitarios (MAPA)** | Qué producto está autorizado en qué cultivo | Web | Gratis | Hispatec lo usa [DATO]; acceso por API [SIN COMPROBAR] |
| **SIGPAC** | Parcelas y recintos | Visor / servicios | Gratis | [SIN COMPROBAR en esta búsqueda] |
| **Copernicus / Sentinel-2** | Índices de vegetación por satélite | API | Gratis | [SIN COMPROBAR en esta búsqueda] |
| **Estadísticas del MAPA (ESYRCE, anuario)** | Superficies y rendimientos por provincia | Descarga | Gratis | [SIN COMPROBAR en esta búsqueda] |

### 4.2 Datos propios (el foso a largo plazo)
- Perfil de la parcela: cultivo, variedad, riego o secano, superficie, ubicación.
- **Lo que hace el agricultor**: tratamientos, riegos y fechas (sale del cuaderno por voz).
- **Lo que pasa**: incidencias, fotos con etiqueta confirmada por un técnico, cosecha real.
- **El saber de los mayores**: notas de voz transcritas y validadas.

**Qué se puede prometer y cuándo:** "predecir rendimiento" o "optimizar la cosecha" exige años de datos de cosecha real por parcela, que **hoy no tenemos**. El orden realista es:
1. Avisos con datos públicos.
2. Cuaderno por voz, que nos da datos propios.
3. Modelos predictivos entrenados con esos datos.

---

## 5. Límites legales y de riesgo (no negociables)

1. **Fitosanitarios.** El RD 1311/2012 obliga a las explotaciones a contar con un **asesor en Gestión Integrada de Plagas inscrito en el ROPO**, salvo en los cultivos exentos que lista el MAPA. El asesor deja constancia escrita de cada asesoramiento [DATO].
   **En el producto:** la IA **no receta tratamientos**. Avisa del riesgo, cita la fuente y deriva al asesor, o se lo prepara al técnico de la cooperativa para que firme. Esto es justo lo que hace SAPIA con sus recetas digitales del técnico.
2. **Cuaderno digital (CUE / SIEX).** El calendario de las fuentes [DATO, con discrepancias]:
   - Registro de abonados: 1 de enero de 2026.
   - Plan de abonado: 1 de septiembre de 2026.
   - **Fitosanitarios en digital: 1 de enero de 2027.**
   - Cuaderno completo para explotaciones grandes (>30 ha, >5 ha de regadío o >0,1 ha de invernadero): 1 de enero de 2028.

   La Junta de Andalucía es más restrictiva y la norma citada varía según la fuente (RD 1054/2022, 1039/2025, 34/2025). **Hay que confirmarlo en el BOE antes de usarlo en el pitch.**
   Para integrarnos como cuaderno comercial hay **registros autonómicos de desarrolladores** (xFarm aparece en el del País Vasco) [DATO].
3. **Errores de la IA.** Un consejo equivocado puede costar una cosecha. Cada respuesta debe llevar su **fuente**, sus **límites** ("no tengo datos de tu parcela") y la opción de **consultar a una persona**. El docx del equipo ya lo plantea bien.
4. **AI Act.** No he comprobado si el asesoramiento agrícola entra en alguna categoría de riesgo. Es probable que no sea de alto riesgo, pero está **[SIN COMPROBAR]**. Como mínimo aplica la transparencia: el usuario debe saber que habla con una IA.
5. **Datos personales.** La ubicación de la finca, la voz y el teléfono son datos personales, así que aplica el RGPD. El **90,2 %** de los agricultores está dispuesto a compartir datos, y más si a cambio reciben un beneficio [DATO, Observatorio del MAPA].

---

## 6. Modelo de negocio: opciones

| Modelo | Quién paga | Ejemplo real | A favor | En contra |
|---|---|---|---|---|
| **A. Suscripción al agricultor (B2C)** | Agricultor | Tellia Lite 20 $/mes; xFarm Agent 99–150 €/año | Simple | Alta resistencia al pago; el mentor avisó de que no lo vean como un gasto |
| **B. Licencia a cooperativa o asesoría (B2B2C)** ⭐ | Cooperativa, por socio o por técnico | Farmer.Chat (vía técnicos), SAPIA (agricultor + técnico) | Un cliente trae a cientos de usuarios; el técnico GIP cubre lo legal; la confianza ya existe | Ventas más lentas; hay que demostrar el ahorro de tiempo del técnico |
| **C. Freemium + cuaderno de pago** | Agricultor | Plantix y Agrio gratis; cuadernos de pago | El gancho gratis (avisos) atrae, y el cuaderno obligatorio monetiza | Compite con Agroptima y xFarm |
| **D. Pago por resultado** | Tercero (comunidad de regantes, empresa con objetivos de agua o carbono) | Kilimo | ROI clarísimo | Necesita mediciones fiables; es tarde para un MVP |
| **E. Datos y conocimiento agregados** | Aseguradoras, administración, industria | — | Escala con la base de datos | Solo cuando haya volumen; cuidado con el RGPD y la confianza |

**Recomendación [HIPÓTESIS]:** empezar con **B** (cooperativa) y un freemium **C** para el agricultor. Estudiar **D** y **E** cuando haya datos.

**ROI que hay que poder enseñar (para medir en el piloto, no para prometer):**
- Horas que ahorra el técnico de la cooperativa por semana: menos llamadas repetidas y avisos masivos personalizados.
- Horas que ahorra el agricultor en el cuaderno y riesgo de sanción por no cumplir.
- Agua ahorrada (m³/ha) si entramos en riego.
- Tratamientos evitados o mejor colocados.

---

## 7. Tamaño de mercado (TAM / SAM / SOM): cómo calcularlo

No hay cifras propias todavía. Este es el método y los datos que faltan.

| Nivel | Definición propuesta | Dato que tenemos | Dato que falta |
|---|---|---|---|
| **TAM** | Todas las explotaciones agrícolas de España × precio anual | 914.871 explotaciones (2020) [DATO] | Precio validado con clientes |
| **SAM** | Explotaciones obligadas a llevar cuaderno digital de fitosanitarios en 2027 y socias de cooperativa | 3.669 cooperativas, ~1,2 M de socios [DATO; un socio puede estar en varias] | Cuántas explotaciones caen dentro de la obligación; qué parte ya tiene software |
| **SOM** | Lo que podemos conseguir en 2–3 años: un cultivo y una o dos regiones vía N cooperativas | — | Número de explotaciones del cultivo y la región elegidos; tasa de conversión del piloto |

**Fórmula:** `SOM = nº cooperativas que firmamos × socios activos por cooperativa × precio por socio y año`.
Rellenarla **solo con datos del piloto y de las entrevistas**, no con supuestos.

---

## 8. Del brainstorming al piloto (método de la charla de Carlos Laguna)

### 8.1 Diez fricciones detectadas (de vuestras notas)

| # | Fricción | De dónde sale |
|---|---|---|
| 1 | No saber si regar hoy ("no riegues hoy por esto") | Notas del equipo |
| 2 | Enterarse tarde de un riesgo de tiempo (calor, helada, granizo) | Docx |
| 3 | Plagas y enfermedades detectadas tarde | Notas y docx |
| 4 | **Rellenar el cuaderno de campo y cumplir la normativa digital de 2027** | Investigación |
| 5 | Mermas y pérdidas en la poscosecha | Notas ("mermas y poscosecha") |
| 6 | No saber cuándo cosechar ("optimizador de recolecta") | Notas |
| 7 | No poder estimar la producción o el rendimiento | Notas |
| 8 | Conocimiento que se pierde con la jubilación | Contexto del equipo |
| 9 | Brecha digital: apps complicadas | Notas |
| 10 | Sin cobertura en la finca (Starlink, conectividad) | Notas |

### 8.2 Priorizar: impacto × viabilidad

| | Viabilidad baja | Viabilidad alta |
|---|---|---|
| **Impacto alto** | **Preparar:** 7 (rendimiento), 5 (poscosecha), 6 (cosecha). Faltan datos propios. | **Acelerar:** **4 (cuaderno por voz)**, **2 (alertas de tiempo por parcela)**, **8 (memoria del campo)** |
| **Impacto bajo** | **Descartar por ahora:** 10 (conectividad: es infraestructura, no nuestro producto; diseñar *offline-first* como Agroptima y Tellia) | **Experimentar:** 3 (foto → posible plaga, solo como gancho y siempre derivando al técnico), 1 (riego con ET0 del SiAR) |

**Las tres oportunidades priorizadas [HIPÓTESIS]:**
1. **Avisos de riesgo por parcela por WhatsApp**: AEMET + SiAR + RAIF. Es el gancho gratis.
2. **Cuaderno de campo por voz**: el dolor obligatorio de 2027 y lo que se cobra.
3. **Memoria del campo**: notas de voz de los agricultores con experiencia, validadas por el técnico. Es el foso a largo plazo.

### 8.3 Un cultivo y una zona: propuesta
**Olivar en Andalucía (por ejemplo, Jaén) [HIPÓTESIS]**, por estas razones:
- Es donde más datos públicos hay: RAIF (Andalucía) y SiAR.
- El ejemplo del docx ya es una agricultora de olivar.
- Hay interés público (GO SmartOlivar).
- BASF ya va a por la **viña**, así que el olivar es menos frontal.

Alternativa: **viña en La Rioja**, con Cesens y datos regionales, pero hay más competencia.

### 8.4 Piloto de 90 días (estructura de la charla)

| Semanas | Fase | Entregable | Criterio para seguir |
|---|---|---|---|
| 1–2 | **Descubrir** | 10–15 entrevistas a agricultores + 3 técnicos de cooperativa. Línea base: cuánto tardan hoy en el cuaderno y cómo se enteran de los avisos. | Al menos 6 de 10 nombran espontáneamente el cuaderno o los avisos como dolor |
| 3–4 | **Diseñar** | Flujo en WhatsApp; fuentes de datos conectadas; reglas de "no recetar"; KPI | La cooperativa acepta pilotar |
| 5–8 | **Pilotar** | 20–30 agricultores de una cooperativa; el técnico revisa las respuestas | — |
| 9–10 | **Validar** | Comparar con la línea base: tiempo de cuaderno, avisos útiles, errores, uso semanal | Al menos 40 % de uso semanal; el técnico dice que le ahorra tiempo |
| 11–12 | **Escalar o parar** | Decisión con evidencia + precio probado (preventa o carta de intención) | Al menos 1 cooperativa dispuesta a pagar |

Los umbrales son una propuesta para fijar ahora. Si se fijan después de ver los datos, se acaban ajustando al resultado.

---

## 9. Guion de entrevista (validar antes de construir)

Hay que preguntar por el **pasado concreto**, no por opiniones sobre el futuro.

1. ¿Qué cultivas, cuántas hectáreas, secano o regadío, y de qué cooperativa eres?
2. Cuéntame la última vez que perdiste parte de una cosecha o tuviste un susto. ¿Qué pasó? ¿Cuándo te enteraste?
3. ¿Cómo te enteras hoy del tiempo y de los avisos de plagas? (app, cooperativa, vecino, radio…)
4. ¿Cómo llevas el cuaderno de campo? ¿Cuánto tiempo te lleva? ¿Quién lo rellena?
5. ¿Sabes lo de 2027 (fitosanitarios en digital)? ¿Qué vas a hacer?
6. ¿Usas WhatsApp a diario? ¿Mandas audios?
7. ¿Qué apps o servicios agrícolas has probado? ¿Por qué los dejaste?
8. ¿Pagas hoy por algún servicio de asesoramiento o software? ¿Cuánto?
9. ¿Quién te enseñó lo que sabes? ¿Hay alguien que vaya a seguir con tu explotación?
10. *(Al final, enseñando el prototipo)* ¿Qué te sobra? ¿Qué falta? ¿Lo usarías la semana que viene?

**Al técnico de la cooperativa:** cuántas consultas repetidas recibe por semana; cómo manda hoy los avisos; cuánto tiempo dedica a los cuadernos de los socios; qué presupuesto de digitalización tiene la cooperativa (el Kit Digital lo han pedido **6 de cada 10** explotaciones y empresas [DATO]).

---

## 10. MVP para el hackatón (alcance cerrado)

Un único recorrido, como proponía el docx, con dos mejoras:

1. El agricultor escribe por WhatsApp: ubicación + "olivar".
2. Pregunta: "¿me preocupo por el calor de esta semana?"
3. El asistente consulta **AEMET** (predicción) y **SiAR** (ET0 de la estación más cercana).
4. Responde con:
   - el riesgo explicado en lenguaje sencillo;
   - la **fuente**;
   - el **límite** ("no conozco tu riego");
   - "consulta con tu técnico".
5. **Mejora 1:** el agricultor dicta por audio "hoy he regado la parcela 2" y el asistente lo guarda como una **entrada estructurada del cuaderno**.
6. **Mejora 2:** responde con su propia voz y aporta un consejo validado de "memoria del campo", aunque sea de ejemplo y marcado como tal.

**Qué no hacemos en el MVP:** predecir rendimiento, recetar productos, cubrir todos los cultivos ni resolver la conectividad.

---

## 11. Preguntas abiertas para el equipo

1. ¿Quién es el **cliente**: el agricultor o la cooperativa? Recomiendo la cooperativa.
2. ¿**Olivar en Andalucía** u otro cultivo y zona donde tengáis contactos reales? Un contacto real pesa más que mis argumentos.
3. ¿Entramos en el **cuaderno digital** (obliga a un registro autonómico y a ser interoperable con SIEX) o solo exportamos los datos para que los use su cuaderno actual?
4. ¿Tenemos acceso a algún **asesor GIP** o agrónomo que valide las respuestas?
5. ¿Qué tiene de verdad la **memoria del campo**: notas de voz, fichas por zona? ¿Cómo se valida para no propagar mitos?

---

## Fuentes

**Competidores**
- Plantix: [FAO Agritech Observatory](https://agritechobservatory.review.fao.org/es/plantix-crop-doctor) · [Toolradar](https://toolradar.com/tools/plantix) · [Stork](https://www.stork.ai/en/plantix)
- Agrio: [FAO](https://agritechobservatory.review.fao.org/es/agrio) · [App Store](https://apps.apple.com/us/app/agrio-plant-diagnosis-app/id1239193220) · [agrio.app](https://agrio.app/) · [Flypix review](https://flypix.ai/agrio-tool-review/)
- xarvio: [BASF España, xarvio para Viña (dic. 2025)](https://www.basf.com/es/es/media/news-releases/2025/BASF-impulsa-la-viticultura-digital-en-Espa-a-con-el-lanzamiento-de-xarvio-Field-Manager-para-Vina-) · [BASF nov. 2025](https://www.basf.com/global/en/media/news-releases/2025/11/p-25-227) · [App Store](https://apps.apple.com/us/app/id1344893065)
- Climate FieldView: [Precios Canadá](https://climate.com/en-ca/pricing.html) · [FAO](https://agritechobservatory.review.fao.org/ru/climate-fieldview)
- SAPIA (Bayer): [Bayer España](https://www.bayer.com/es-es/espana/sala-de-prensa/crop-science/sapia-la-plataforma-de-ia-que-conecta-a-agricultores-y-tecnicos-para-resolver-en-tiempo-real-los) · [Alimarket](https://www.alimarket.es/alimentacion/noticia/414499/bayer-presenta-la-plataforma-de-ia--sapia---que-conecta-a-agricultores-y-tecnicos-para-resolver-problemas-del-cultivo)
- Cropwise AI (Syngenta): [BusinessWire 2024](https://businesswire.com/news/home/20240929730485/en/Syngenta-Group-Adds-Cutting-Edge-Generative-Artificial-Intelligence-GenAI-to-Cropwise/) · [Syngenta WEF ene. 2026](https://www.syngentagroup.com/sites/default/files/2026-01/260119_Syngenta%20to%20Address%20Global%20Agricultural%20Challenges%20at%20WEF%2C%20Championing%20AI%20to%20Empower%20Farmers%20and%20Create%20Open%20Technology%20Access_EN_2021984d.pdf) · [Syngenta nov. 2025](https://www.syngenta.com/media/media-releases/2025/syngenta-opens-cropwise-digital-platform-developers-co-innovate-and)
- Hispatec Margaret: [Alimarket](https://www.alimarket.es/alimentacion/noticia/408579/hispatec-avanza-en-la-aplicacion-de-la-ia-al-sector-agro-con-la-comercializacion-de-margaret-professional-assistant) · [FAO](https://agritechobservatory.review.fao.org/fr/hispatec-agrointelligence-ecosystem-efemis-erpagro-agrosales-and-margaret) · [Poscosecha](https://www.poscosecha.com/hispatec-agrointeligencia/hispatec-presenta-en-fruit-attraction-2025-la-ia-que-transforma-la-agricultura)
- HelpMeAgro: [helpmeagro.com](https://www.helpmeagro.com/)
- AIgro: [App Store](https://apps.apple.com/es/app/aigro/id6757850472)
- xFarm: [Versiones y precios](https://xfarm.ag/en/versions-and-prices) · [Registro de cuadernos digitales del País Vasco](https://www.euskadi.eus/contenidos/registro/reg_cuaderno_explotacion/eu_def/adjuntos/Web_Koaderno_digital_komertzialak_garatzen_dituzten_entitateen_erregistroa.pdf)
- Agroptima: [Capterra](https://www.capterra.es/software/147234/agroptima) · [App Store](https://apps.apple.com/es/app/agroptima-software-agr%C3%ADcola/id929585869) · [Hackceleration](https://hackceleration.com/es/labs/mejor/software-gestion-agricola)
- Cesens: [softwaredoit](https://www.softwaredoit.es/cesens/cesens.html) · [Ficha AERTIC](https://aertic.jig.es/wp-content/uploads/2020/12/Encorelab-FichasAsociados_AERTIC-24.pdf)
- Farmer.Chat: [OpenAI customer story](https://openai.com/index/digital-green) · [arXiv](https://arxiv.org/pdf/2409.08916.pdf)
- Instacrops: [Diario Financiero](https://www.df.cl/df-lab/innovacion-y-startups/instacrops-ampliara-su-portafolio-de-agentes-de-ia-que-operan-por-whatsapp) · [Product Hunt](https://www.producthunt.com/p/instacrops/instacrops-ai)
- Kilimo: [TechCrunch](https://techcrunch.com/2024/06/18/kilimo-helps-farmers-save-water-and-get-paid-for-it) · [Forbes Argentina](https://www.forbesargentina.com/negocios/kilimo-startup-usa-inteligencia-artificial-cuidar-agua-levanta-us-75-millones-n54747)
- Tellia: [Vinetur, oct. 2026](https://www.vinetur.com/en/20261023109638/tellia-opens-its-$20-a-month-voice-ai-assistant-to-independent-agronomists-and-growers.html) · [AgNavigator](https://www.agnavigator.com/Article/2026/09/10/tellia-raises-5m-to-make-farm-data-capture-as-easy-as-a-phone-call/)
- Asymetree / CSIC: [La Región](https://www.laregion.es/economia/nueva-tecnologia-utiliza-ia-optimizar_1_20260805-4376429.html)
- GO SmartOlivar: [Infoagro](https://www.infoagro.com/noticias/2026/smartolivar_impulsara_el_uso_de_la_ia_al_servicio_de_un_olivar_mas_ren.asp)

**Mercado y sector**
- [INE, Censo Agrario 2020](https://www.INE.es/prensa/cea_2020.pdf) · [Maldita, relevo generacional](https://maldita.es/prebunking/20260429/faltan-jovenes-en-el-campo-es-el-acceso-a-la-tierra-el-problema/) · [MAPA, diagnóstico de juventud agraria](https://servicio.mapa.gob.es/en/desarrollo-rural/temas/jovenes-rurales/diagnostico_juventud_agraria_cap04_tcm38-696528.pdf)
- [MAPA, cooperativas (mayo 2026)](https://www.mapa.gob.es/dam/mapa/contenido/prensa/notas-de-prensa/documentos/documentos-2026/26-05-21-l-planas-cooperativas.pdf) · [CaixaBank Research](https://www.caixabankresearch.com/es/analisis-sectorial/agroalimentario/escala-integracion-y-valor-retos-del-cooperativismo)
- [MAPA, Observatorio de Digitalización 2026](https://www.mapa.gob.es/dam/mapa/contenido/prensa/notas-de-prensa/documentos/documentos-2026/2026-diagnostico-transformacion-digital-vs4-.pdf) · [Observatorio 2024](https://www.mapa.gob.es/dam/mapa/contenido/desarrollo-rural/temas/innovacion/digitalizacion/jun-2024-observatorio-transformacion-digital.pdf) · [Presentación sobre agricultura digital (cifra del 94 % / 21 %)](http://www.anpromis.pt/images/DiaCampo2026/Agricultura-de-preciso_que-desafios-se-nos-colocam_Constatino-Valero.pdf) · [Revista Campo](https://www.revistacampo.es/portada-app/el-87-de-los-agricultores-ve-que-la-agricultura-de-precision-es-el-futuro-solo-un-33-cambiara-su-forma-de-trabajar/)

**Regulación**
- [BOE, RD 1311/2012](https://www.boe.es/buscar/pdf/2012/BOE-A-2012-11605-consolidado.pdf) · [Junta de Andalucía, asesor GIP](https://www.juntadeandalucia.es/export/drupaljda/Asesor_en_GIP.pdf) · [Aragón, reconocimiento de asesor GIP](https://www.aragon.es/tramitador/-/tramite/reconocimiento-asesor-gestion-integrada-plagas)
- Cuaderno digital: [Junta de Andalucía](https://www.juntadeandalucia.es/organismos/agriculturapescaaguaydesarrollorural/areas/agricultura/cuaderno-explotacion.html) · [Orcelis](https://orcelis.com/ayuda/cuaderno-de-campo-digital/) · [Campodato](https://campodato.es/blog/cuaderno-campo-digital-obligatorio-2026) · [Agro4data](https://agro4data.com/blog/cuaderno-campo-2026-obligatorio-2027-siex) · [MAPA, información sobre el cuaderno digital](https://www.mapa.gob.es/dam/mapa/contenido/reforma-de-la-pac/postura-espanola/informacion-sobre-cuaderno-digital.pdf)

**Datos públicos**
- [AEMET OpenData](https://www.aemet.es/en/datos_abiertos/AEMET_OpenData) · [AEMET, datos y estadísticas](https://www.aemet.es/es/lineas_de_interes/datos_y_estadistica)
- [SiAR (MAPA)](https://www.mapa.gob.es/es/desarrollo-rural/temas/gestion-sostenible-regadios/sistema-informacion-agroclimatica-regadio/presentacion.aspx) · [datos.gob.es, SiAR](https://datos.gob.es/es/blog/el-sistema-de-informacion-agroclimatica-para-el-regadio-siar) · [Presentación 20 años del SiAR](https://www.mapa.gob.es/dam/jcr:1cde255d-81a6-481b-a0a3-50b2b8e71304/presentacion20anossiar.2025-06-09-16-43-02.pdf)
- [RAIF Andalucía](https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/)
