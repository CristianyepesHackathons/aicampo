# 🌱 Un ayudante con IA para el médico de las plantas

**En una frase:** el técnico habla al móvil en el campo, la IA le hace el papeleo y el agricultor recibe un aviso por WhatsApp **antes** de que llegue la plaga.

> ✅ = comprobado en una fuente oficial · 🧮 = cuenta nuestra · 🤔 = lo tenemos que comprobar

---

## 1. Los personajes

| | Quién es | Qué le pasa |
|---|---|---|
| 👩‍🌾 **El técnico** | El "médico de las plantas" de un grupo de agricultores pequeños. La Junta de Extremadura le paga el sueldo ✅ | Pasa horas escribiendo informes en vez de en el campo 🤔 |
| 👨‍🌾 **El agricultor** | Tiene una finca pequeña o mediana (olivos, viñas, frutales…) | Se entera tarde de las plagas y pierde cosecha 🤔 |
| 🏛️ **La Junta** | Tiene RIFEX, el "mapa del tiempo de las plagas" ✅ | Necesita que los técnicos le manden datos rápido ✅ |
| 🏢 **Las cooperativas grandes** | Ya tienen dinero, técnicos y programas | **No son nuestro cliente.** Vamos a por los pequeños |

---

## 2. El problema, como un cuento

Cada técnico cuida, como mínimo, de **40 agricultores de olivar en 1.500 hectáreas** ✅. Para cobrar su sueldo tiene que hacer **tres deberes** ✅:

1. 📒 **Un diario de cada visita** con 13 datos: quién, dónde, qué cultivo, qué vio, qué recomendó, cuánto tardó…
2. 🗺️ **Mandar lo que cuenta en sus trampas a RIFEX en menos de 24 horas.**
3. 📚 **Un libro gordo a final de año** con el clima, gráficas de plagas y los tratamientos.

Si los deberes no están bien, **la Junta puede quitar la ayuda** ✅.

**Resultado:** el médico de las plantas pasa mucho tiempo escribiendo y menos tiempo curando 🤔 (lo vamos a medir en entrevistas).

---

## 3. ¿Qué es RIFEX? El mapa del tiempo, pero de plagas

- Es la web oficial de la Junta de Extremadura para vigilar plagas. Se presentó en 2024 ✅.
- Los técnicos ponen trampas, cuentan bichos y suben los datos. La Junta pinta un **mapa por zonas**: verde (tranquilo), amarillo, rojo (peligro) ✅.
- Hay mapas de olivar, frutales, tomate y tabaco ✅. Solo en olivar hay **406 capas de mapa**, por ejemplo una por semana para la mosca del olivo ✅ (lo hemos visto en el visor público).

**Pero hay un "pero":** RIFEX dice lo que pasa **en la zona**, no **en TU finca**. Es como el hombre del tiempo: dice "lloverá en Badajoz", no "lloverá en tu huerto a las 5".

---

## 4. Cómo lo hacemos "para ti": individualizar

Juntamos **4 piezas**, como un puzzle:

| Pieza | De dónde sale | Qué nos dice | Precio |
|---|---|---|---|
| 🗺️ **La zona** | RIFEX (Junta) | "En tu zona la mosca está en amarillo" | Gratis |
| 📍 **Tu finca** | SIGPAC (el "DNI" de cada parcela) ✅ | Dónde está, cuánto mide, cuánta pendiente tiene, si es de regadío | Gratis |
| 🌡️ **Tu tiempo** | Estaciones públicas del tiempo (AEMET, SiAR) | Calor, lluvia y humedad cerca de tu finca | Gratis |
| 🎙️ **Tu historia** | Audios y fotos por WhatsApp del técnico y del agricultor | Qué variedad tienes, qué echaste, qué pasó el año pasado | Gratis |

**Zona + finca + tiempo + historia = un aviso solo para ti.**

> **Sin aparatos caros.** No hace falta comprar sensores. El "sensor" es el móvil que el agricultor ya tiene y las trampas que el técnico ya revisa. Si no hay cobertura en el campo, WhatsApp guarda el audio y lo manda cuando vuelve.

---

## 5. Cómo avisa ANTES de la complicación: el semáforo

**Ejemplo: Juan tiene olivos en Don Benito.**

| Día | Qué pasa | Semáforo de Juan |
|---|---|---|
| Lunes | RIFEX: la mosca sube en su zona | 🟢 → 🟡 |
| Martes | La previsión anuncia temperaturas suaves que le gustan a la mosca, y la variedad de Juan es de las que más ataca 🤔 | 🟡 → 🟠 |
| Miércoles | El técnico cuenta las trampas cerca de Juan, manda un audio y la IA lo apunta todo | 🟠 → 🔴 |
| Miércoles tarde | Juan recibe por WhatsApp: *"Juan, tu técnico Ana dice: revisa tus olivos de la parcela 12 esta semana. Te llama mañana."* | 🔴 Aviso |

**Muy importante:** la IA **avisa del riesgo**, pero **quien decide el tratamiento es el técnico**, porque lo dice la ley ✅. La IA es el ayudante, no el médico.

---

## 6. Qué hace la IA (lo mágico, en 4 pasos)

1. 🎙️ **El técnico habla:** *"Parcela 12 de Juan, 8 moscas en la trampa, olivo picual"*
2. 🧠 **La IA entiende:** parcela, plaga, número, variedad.
3. 📒 **La IA escribe:** el diario de visitas + los datos para RIFEX + el borrador del libro de fin de año (el técnico lo revisa).
4. 📲 **La IA avisa:** un mensaje sencillo al agricultor, que el técnico aprueba.

El técnico ahorra tiempo y el agricultor se entera antes. **Ganan los dos.**

---

## 7. ¿Nos podemos conectar a RIFEX?

| Pregunta | Respuesta |
|---|---|
| ¿Tiene RIFEX una API oficial (un "enchufe" para otros programas)? | **No hemos encontrado ninguna** publicada ✅ |
| ¿Se puede leer el mapa público con un programa? | **Técnicamente sí:** el visor está hecho con ArcGIS y sus capas responden a consultas ✅ |
| ¿Podemos usarlo sin pedir permiso? | **No.** No hemos visto licencia de uso, y hay datos de personas. **Primero, acuerdo con la Junta** 🤔 |
| ¿Cuál es el plan? | Pedir al Servicio de Sanidad Vegetal que nos deje **leer** los mapas de zona y **ayudar a los técnicos a subir** sus datos |
| Mientras tanto | Una persona mira el visor público y el boletín y **apunta a mano** el color de cada zona. Leerlo con un programa, solo con permiso de la Junta. El técnico sigue subiendo él sus datos |

**¿Y el INE (estadística oficial)?**
- El INE solo publica **totales** (por ejemplo, cuántas fincas hay en una región), nunca datos de una finca o de una persona ✅.
- **Lo hemos probado:** su API tiene la encuesta de explotaciones agrícolas, pero **hoy no devuelve ninguna tabla**. Esas cifras se descargan a mano de su web ✅.
- **Para qué nos sirve:** contar el mercado. **No** sirve para avisar de plagas ni para conocer una finca.

---

## 8. Lo que ya está construido (el MVP)

**Un solo cultivo (olivo), una sola plaga (la mosca del olivo).** El programa ya existe y se ha probado con datos de ejemplo ✅.

| Paso | Qué hace | Estado |
|---|---|---|
| 1 | El técnico manda un mensaje por WhatsApp | ✅ Construido · 🤔 falta conectarlo a WhatsApp de verdad (alta en Meta) |
| 2 | La IA rellena la ficha de la visita y pone **"falta"** en lo que no oyó (nunca se lo inventa) | ✅ Construido · 🤔 falta medirlo con audios reales |
| 3 | El programa comprueba que la parcela existe y que el número tiene sentido | ✅ Construido y probado |
| 4 | Calcula el **semáforo** de cada finca, con el tiempo de las estaciones públicas | ✅ Construido y probado · 🤔 falta conectarlo a las estaciones reales (clave de SiAR) |
| 5 | Prepara el Excel del diario, los datos para RIFEX y el **borrador del libro de fin de año** con gráficas | ✅ Construido y probado · 🤔 el formato oficial de RIFEX hay que pedirlo a la Junta |
| 6 | Escribe el aviso al agricultor, que **solo sale si el técnico dice "Sí"** | ✅ Construido y probado |

**Cómo lo sabemos:**
- **199 pruebas automáticas** que se repiten solas cada vez que cambiamos algo ✅;
- la **historia de Juan** (sección 5) funciona de principio a fin en una demo ✅;
- hemos metido **errores a propósito** en el programa y las pruebas los han cazado ✅.

**Lo que falta medir con técnicos reales:**
- con **50 audios reales**, que el técnico corrija como mucho **1 de cada 10 datos** 🤔;
- que de verdad les **ahorre tiempo** 🤔.

---

## 9. ¿Quién paga?

| Quién | Paga por | Cuánto |
|---|---|---|
| 🧑‍🤝‍🧑 El grupo de agricultores (ATESVE) | El ayudante del técnico | 30–60 € al mes por técnico 🤔 |
| 🏛️ Las ayudas, de forma indirecta | Si el grupo hace un **ensayo innovador** contra plagas, gana puntos y su ayuda sube un **50 %** ✅ | Unos **6.500 € más al año** por agrupación: 8 agrupaciones ya cobraron ×1,5 en 2025 ✅ |
| 👨‍🌾 El agricultor, más adelante | Su cuaderno digital por WhatsApp, que será obligatorio ✅ | 🤔 |

**Ojo, para ser honestos:** la ayuda de la Junta **solo paga el sueldo del técnico**, no programas ✅. Por eso la vía de las ayudas es el ensayo innovador, no "que la subvención compre el programa".

---

## 10. ¿Cómo de grande es?

- **Extremadura (el laboratorio):**
    - 1,55 millones de euros al año para pagar técnicos ✅;
    - **119 grupos de técnicos (ATESVE)** la pidieron en 2026 ✅; **27 son de olivar** 🤔 (deducido por el nombre y el número de expediente);
    - cada grupo tiene como mínimo entre 20 y 40 agricultores, así que son **al menos 2.380–4.760 fincas pequeñas** 🧮;
    - la mayoría de los grupos (74 de 117) recibió **12.937 € en 2025** ✅: van justos de dinero, y nuestro precio sería un 3–6 % de eso 🧮.
- **España (el siguiente paso):** otras comunidades tienen grupos parecidos, las ATRIA (Aragón, Madrid, Castilla y León…) ✅, y Andalucía tiene su propia red (RAIF) ✅.
- **Europa:** la ley europea obliga a todos los agricultores a vigilar plagas antes de echar productos ✅. El mismo problema existe en todos los países.

**Para ser claros:** Extremadura sola es pequeña. Es el sitio para **demostrar** que funciona. El dinero grande viene de repetirlo en toda España y luego en Europa.

---

## 11. Lo que puede salir mal (y qué hacemos)

| 😬 Riesgo | 🛟 Qué hacemos |
|---|---|
| La Junta no nos deja conectar con RIFEX | Funcionamos igual: el color de la zona se apunta a mano y el técnico sigue subiendo él sus datos |
| Los técnicos no pierden tanto tiempo como creemos | Lo medimos **antes** de programar, con 5 entrevistas |
| La IA se equivoca | La IA solo apunta y avisa; **el técnico revisa y decide** |
| Alguien grande copia la idea | Nuestra ventaja crece cada año con la historia de cada finca |

---

## 12. Próximos pasos (las próximas 3 semanas)

1. ☎️ Hablar con **5 grupos de técnicos** (ATESVE): ¿cuántas horas pierden con el papeleo?
2. 🏛️ Reunión con **Sanidad Vegetal** de la Junta: ¿nos dejan conectar con RIFEX? ¿Aceptan el ensayo innovador?
3. 🧪 **Piloto con 2–3 técnicos de olivar:** usan el programa ya construido y, con 50 audios reales, medimos si acierta y si les ahorra tiempo.

**Meta:** que 3 grupos digan *"sí, lo quiero y lo pago"*.

---

### 📖 Diccionario rápido
- **RIFEX:** la web de la Junta de Extremadura que vigila las plagas.
- **ATESVE:** grupo de agricultores pequeños que comparte un técnico pagado con ayudas.
- **SIGPAC:** el "DNI" oficial de cada trozo de tierra en España.
- **API:** un "enchufe" para que dos programas hablen entre sí.
- **MCP:** un tipo de enchufe para que una IA pueda consultar una fuente de datos.
- **IA:** el ayudante que entiende audios, ordena datos y escribe por el técnico.
