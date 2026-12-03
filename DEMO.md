# Guion de la demo (presentación)

**Duración:** unos 5 minutos de demo dentro de una presentación de 10.
**Apoyo:** `Idea-negocio-IA-campo-FINAL.pdf` (la v2 está en tu Escritorio).

## Preparar (la noche antes, 5 min)
```bash
cd grupo4/mvp
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"   # solo la primera vez
.venv/bin/pytest -q                                          # debe decir "214 passed"
.venv/bin/diario-demo --salida demo_salida --pausa 2         # ensayo
```
- **Terminal:** letra grande y fondo claro.
- **Plan B:** ten abiertos `demo_salida/panel.html`, `demo_salida/libro_visitas.xlsx` y `demo_salida/memoria_2026.xlsx` por si algo falla en directo.

## Durante la demo
Ejecuta `.venv/bin/diario-demo --salida demo_salida --pausa 2` y ve narrando cada bloque:

| En pantalla | Qué decir |
|---|---|
| **Lunes**: zona AMARILLO | "RIFEX, el mapa de plagas de la Junta, dice que la mosca sube en la zona de Juan. Pero eso es la zona, no su finca." |
| **Martes**: SiAR 24 °C → NARANJA | "Cruzamos con el tiempo de la estación más cercana: hace un calor que le gusta a la mosca. El riesgo sube." |
| **Miércoles**: audio → ficha | "Ana, la técnica, manda un audio desde la parcela. La IA rellena la ficha oficial: parcela, plaga, capturas. Lo que no dijo queda en blanco: **nunca se inventa**." |
| **Reintento → no duplica** | "WhatsApp a veces repite mensajes. El sistema no crea fichas dobles." |
| **OK 1** | "Ana confirma con un mensaje. La ficha ya está en el libro de visitas que pide la Junta." |
| **ROJO** | "Con el conteo real de su trampa, el semáforo de Juan se pone en rojo. Y cada color tiene su porqué." |
| **SI 1-xxxx → aviso a Juan** | "La IA prepara el aviso, pero **no sale sin el Sí de la técnica**. El código garantiza que aprueba exactamente ese texto." |
| **Segundo SI → no reenvía** | "Si responde dos veces, Juan no recibe dos avisos." |
| **Excel y memoria** | "Y el papeleo de todo el año (libro de visitas, datos para RIFEX y borrador de la memoria con gráficas) sale solo." Abre `memoria_2026.xlsx`. |
| **Panel** (`demo_salida/panel.html`) | Ábrelo en el navegador: **la mejor toma del vídeo**. "Así ve la técnica todas sus fincas: Juan en rojo y ya avisado, María en naranja sin aviso preparado y Pedro sin datos, que no es lo mismo que «todo bien»." |
| **Qué es real y qué es simulado** | Leerlo tal cual. **Ser honestos aquí da credibilidad.** |

## Frases clave
- "El técnico ya está obligado a recoger estos datos. Nosotros le quitamos el papeleo y lo convertimos en avisos para el agricultor."
- "119 agrupaciones de pymes en Extremadura reciben ayuda para pagar a su técnico; 27 son de olivar. Es nuestro laboratorio."
- "La IA ayuda; **el técnico decide**. Lo dice la ley, y el sistema lo impone."

## Preguntas probables
| Pregunta | Respuesta honesta |
|---|---|
| "¿Esto funciona ya con WhatsApp de verdad?" | "El servidor está construido y probado. Falta el alta de empresa en Meta. Hoy el envío se simula." |
| "¿La IA acierta?" | "La demo usa una simulación. Lo vamos a medir con 50 audios reales de un piloto: el objetivo es que el técnico corrija como mucho 1 de cada 10 datos y que la IA no invente ninguno." |
| "¿Tenéis permiso de la Junta para RIFEX?" | "Todavía no, y por eso no nos conectamos. Ya tenemos el contacto del Servicio de Sanidad Vegetal y vamos a pedirlo. Mientras tanto, el color de la zona se apunta a mano." |
| "¿Quién paga?" | "La agrupación: 30–60 € al mes, un 3–6 % de la ayuda que recibe. Y les ayudamos a optar al +50 % de ayuda por ensayo innovador (unos 6.500 € al año)." |
| "¿Cómo escala?" | "Las mismas obligaciones existen en otras comunidades (ATRIA, RAIF en Andalucía) y la gestión integrada de plagas es obligatoria en toda la UE. Ver KANBAN → «Cómo escala»." |
| "¿Y los datos de los agricultores?" | "Son de la agrupación. Nosotros somos encargados del tratamiento: servidores en la UE y sin vender datos." |
