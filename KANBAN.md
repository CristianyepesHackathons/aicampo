# KANBAN · aicampo

Actualizado: 3 dic 2026. Para mover una tarjeta, se corta y se pega en otra columna, con fecha y responsable.
Etiquetas: 🔴 bloquea a otras · 👤 equipo · 🤖 Claude/código · ⛔ bloqueada (dice por qué).

---

## 🔥 Esta semana (equipo)
- [ ] 🔴👤 **Llamar a Sanidad Vegetal (924 002000)** y preguntar por la persona responsable de RIFEX y de las ATESVE.
  - **Hecha cuando:** tenemos nombre y email de esa persona.
- [ ] 🔴👤 **Enviar el email A** (archivo local `contacto-sanidad-vegetal.md`). Pide tres cosas: API o formato de RIFEX, si aceptarían el Anexo IX y cuándo sale la convocatoria de 2027. Además, **10 minutos en la reunión de coordinación de olivar**.
  - **Hecha cuando:** está enviado y guardada la fecha.
- [ ] 👤 **Decidir en equipo el email B** del mismo archivo local: si se envía y quién lo firma.
- [ ] 🔴👤 **Llamar a UPA-UCE (6 ATESVE) y APAG-ASAJA (8 ATESVE)** para pedir contacto con sus técnicos de olivar (`lista-atesve.md`).
  - **Hecha cuando:** tenemos 5 técnicos con fecha de entrevista.
- [ ] 👤 **Pasar a Claude los usuarios de GitHub** de los compañeros para darles acceso al repo.
- [ ] 👤 **Si se compartió el PDF v1, enviar la v2** (`~/Desktop/Idea-negocio-IA-campo-FINAL-v2.pdf`), que tiene las cifras corregidas.

## 🔑 Accesos que desbloquean código (equipo)
- [ ] 🔴👤 **Clave de la API de Claude:** `export ANTHROPIC_API_KEY=…` en vuestra terminal. **Nunca en el chat ni en el repo.**
  - **Desbloquea:** probar la extracción real y medir el coste por ficha.
- [ ] 👤 **Token de SiAR:** alta en REGEUS del MAPA, luego `SIAR_TOKEN`, y apuntar los códigos de estación de los municipios del piloto.
  - **Desbloquea:** el clima real en el semáforo y en la memoria.
- [ ] 🔴👤 **Decidir cómo pasar el audio a texto:** servicio externo de pago, o local (gratis y más lento).
  - **Desbloquea:** procesar audios de WhatsApp.
- [ ] 👤 **Meta / WhatsApp Business:** verificar la empresa, conseguir el número, pedir la aprobación de la plantilla `aviso_plaga` y obtener los 4 secretos.
  - **Tarda**, así que conviene empezar ya.

## 🗣️ Validación (semanas 2–3, equipo)
- [ ] 🔴👤 **5 entrevistas a técnicos de ATESVE de olivar**, con la demo (`bash mvp/ejemplo/demo_juan.sh`). Preguntar por hechos, no por opiniones:
  - horas de papeleo a la semana;
  - cómo suben los datos a RIFEX;
  - si alguna vez han tenido problemas al justificar la ayuda;
  - salario frente a ayuda;
  - si harían el ensayo del Anexo IX.
- [ ] 👤 **Presentar en la reunión de coordinación de olivar** si Sanidad Vegetal da los 10 minutos.
- [ ] 🔴👤 **Decisión de fin de la semana 3.** ¿Hay 3 o más agrupaciones que digan *"lo quiero y lo pago"*, con carta de intención?
  - **Sí:** se hace el piloto.
  - **No:** se revisa qué dolor apareció en las entrevistas y se decide otra entrada.
- [ ] 👤 **Contrato de encargado del tratamiento (RGPD)** con la ATESVE del piloto, revisado por un abogado, **antes** de recibir datos reales.

## ⛔ Código pendiente (Claude, bloqueado)
- [ ] 🤖 ⛔ (falta API key) **Probar la extracción real con 10 frases de técnico.**
  - **Hecha cuando:** las 10 salen bien o con "falta", sin datos inventados, y conocemos el coste por ficha.
- [ ] 🤖 ⛔ (falta token SiAR) **Probar el clima real**, en el semáforo y en la memoria.
- [ ] 🤖 ⛔ (falta la decisión de transcripción) **Conectar la transcripción** en `servidor.py` (hoy los audios responden "envía el texto").
- [ ] 🤖 ⛔ (falta Meta) **Desplegar el webhook con HTTPS** y probar un mensaje real de principio a fin.
- [ ] 🤖 ⛔ (falta respuesta de la Junta) **Adaptar `exportar_rifex_csv` al formato oficial de RIFEX.**
- [ ] 🤖 ⛔ (falta contrato y piloto) **Medir A2 con 50 audios reales** usando `diario-evaluar`.
  - **Hecha cuando:** el técnico corrige como mucho el 10 % de los campos y hay 0 datos inventados.

## 🧊 Después del piloto
- [ ] 🤖 **Servidor de producción:** sustituir `wsgiref`, monitorización y copias de seguridad de SQLite.
- [ ] 🤖👤 **Campo "hora de grabación"** dicho por el técnico. WhatsApp solo da la hora de llegada (SPEC §10.4). Antes hay que decidir el diseño, porque hoy las fechas no las pone la IA.
- [ ] 👤 **Revisar la licencia de SIGPAC** antes de automatizar descargas.
- [ ] 👤 **Rellenar el plan para inversores** (`plan-negocio-inversor.md`): nombre, equipo y cuánto pedimos.
- [ ] 👤 **Repetir el modelo en otras comunidades:** ATRIA de Aragón, Madrid y Castilla y León, y RAIF en Andalucía. Hay que leer sus obligaciones.

---

## ✅ Hecho
- [x] Investigación: competidores, normativa, RIFEX, ayudas ATESVE (`oportunidad-extremadura-rifex-atesve.md`).
- [x] Plan de negocio y PDF sencillo para inversores, v2 con las cifras corregidas.
- [x] Lista oficial de las **119 ATESVE** (27 de olivar), con importes de 2025 y contactos encontrados (`lista-atesve.md`, `atesve-extremadura.csv`).
- [x] Borradores de emails a Sanidad Vegetal, con contactos verificados (archivo local, fuera del repo).
- [x] SPEC del MVP (`SPEC-mvp.md`).
- [x] **MVP T1–T10:**
  - catálogo SIGPAC;
  - validación;
  - semáforo explicable;
  - base de datos;
  - avisos con aprobación del técnico;
  - Excel del libro de visitas y CSV para RIFEX;
  - extracción con Claude;
  - CLI;
  - `diario-evaluar`;
  - borrador de la memoria anual.
- [x] Clima automático de SiAR (código hecho; la conexión real está bloqueada, ver arriba).
- [x] Fase B, webhook de WhatsApp (código hecho y probado como proceso real; falta Meta).
- [x] **196 tests**, tests de mutación y CI de GitHub en verde en cada push.
- [x] Repo privado `CristianyepesHackathons/aicampo`.
