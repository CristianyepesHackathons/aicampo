# KANBAN · aicampo

Actualizado: 3 dic 2026. Para mover una tarjeta, se corta y se pega en otra columna, con fecha y responsable.
Etiquetas: 🔴 bloquea a otras · 👤 equipo · 🤖 Claude/código · ⛔ bloqueada (dice por qué).

> ## ✅ v0.1.0 TERMINADA
> El producto funciona de principio a fin. Está probado (214 tests en CI), se puede desplegar (Docker + Caddy, imagen probada) y se puede presentar (`diario-demo` + `panel.html`).
> Lo que queda **no es código nuevo del v0**: es pasar lo **simulado** a real (🎭), sacar a configuración lo **fijado a mano en el código** (🔧) y **validar con técnicos reales** (🗣️).

---

## 🔥 Esta semana (equipo)
- [ ] 🔴👤 **Llamar a Sanidad Vegetal (924 002000)** y preguntar por la persona responsable de RIFEX y de las ATESVE.
  - **Hecha cuando:** tenemos nombre y email de esa persona.
- [ ] 🔴👤 **Enviar el email A** (`desarrollo/contacto-sanidad-vegetal.md`, solo en local). Pide tres cosas: API o formato de RIFEX, si aceptarían el Anexo IX y cuándo sale la convocatoria de 2027. Además, **10 minutos en la reunión de coordinación de olivar**.
  - **Hecha cuando:** está enviado y guardada la fecha.
- [ ] 👤 **Decidir en equipo el email B** del mismo archivo local: si se envía y quién lo firma.
- [ ] 🔴👤 **Llamar a UPA-UCE (6 ATESVE) y APAG-ASAJA (8 ATESVE)** para pedir contacto con sus técnicos de olivar (`desarrollo/lista-atesve.md`, solo en local).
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

## 🎭 De simulado a real (lo que la demo simula: `mvp/src/diario/simulacion.py`)
| Simulado hoy | Pieza real que ya existe | Qué falta para hacerlo real | Quién |
|---|---|---|---|
| `extraer_simulado`: reglas fijas en lugar de IA | `extraccion.extraer_fichas` (Claude, esquema estricto) | `ANTHROPIC_API_KEY`, probar con 10 frases y medir el coste por ficha | 👤 clave → 🤖 prueba |
| `transcribir_simulado`: el "audio" ya es texto | Hueco `transcribir` en `servidor.py` | Decidir el proveedor de transcripción e implementar el adaptador con sus tests | 👤 decisión → 🤖 código |
| `siar_simulado`: temperaturas sintéticas | `clima.temp_media_siar` y `clima_mensual_siar` | `SIAR_TOKEN` (REGEUS) y los códigos de estación en `[clima.estaciones]` | 👤 → 🤖 prueba |
| `WhatsAppSimulado`: imprime en vez de enviar | `whatsapp.ClienteWhatsApp` + `diario-servidor` | Alta de empresa en Meta, plantilla `aviso_plaga` aprobada, 4 secretos y HTTPS público | 👤 Meta → 🤖 despliegue |
| Zona RIFEX apuntada a mano | `zonas.csv` / `Zona` | Acuerdo con Sanidad Vegetal y su API o formato. Hasta entonces se apunta a mano | 👤 Junta → 🤖 conector |
| CSV propio para RIFEX | `exportar_rifex_csv` | Formato oficial de importación de RIFEX | 👤 Junta → 🤖 |
| Catálogo, agricultores y umbrales inventados | `catalogo.csv` + `config.toml` | Lista real de socios de la ATESVE piloto y umbrales fijados por su técnico. **Requiere el contrato RGPD** | 👤 ATESVE |
| Fecha y hora de la demo fijas | Reloj real (`datetime.now`) en `diario-servidor` | Nada: en el servidor real ya se usa la hora real | ✅ |

## 📈 Cómo escala (para explicarlo y planificarlo)
1. **Extremadura (laboratorio):** de 1 a 3 ATESVE de olivar, luego las 27 de olivar y después las 119 con todos sus cultivos.
   - El código no cambia, solo la configuración: cultivo, plaga, umbrales y catálogo.
   - **Pendiente técnico:** soporte multi-plaga por cultivo (hoy el MVP asume una plaga en el semáforo) y un catálogo por técnico dentro de la misma ATESVE.
2. **Otras comunidades:** ATRIA (Aragón, Madrid, Castilla y León…) y la red RAIF de Andalucía.
   - **Pendiente de investigación:** leer sus obligaciones (libro de visitas, red de avisos, memoria) y adaptar `exportar` y `memoria` a cada formato.
   - El núcleo (voz → ficha → semáforo → aviso aprobado) se reutiliza.
3. **Agricultor (segundo cliente):** cuaderno digital (CUE) por WhatsApp con el mismo historial de parcela.
   - Requiere inscribirse en el Registro de Entidades Habilitadas de CUE Comerciales.
4. **Europa:** la gestión integrada de plagas es obligatoria en toda la UE (Directiva 2009/128/CE).
   - Por cada país: idioma, red oficial de avisos y formatos.
5. **Técnico para escalar** (después del piloto):
   - servidor de producción en lugar de `wsgiref`;
   - Postgres en lugar de SQLite cuando haya varias ATESVE;
   - colas para procesar audios;
   - monitorización;
   - copias de seguridad;
   - multi-tenant (un espacio por ATESVE).

## 🔧 Fijado a mano en el código (hardcodeado): sacarlo a configuración o decidirlo
| Qué está fijo | Dónde | Riesgo si no se toca | Propuesta |
|---|---|---|---|
| Versión de Graph API `v27.0` | `whatsapp.py:22` | Meta retira versiones antiguas y el envío deja de funcionar | Variable `WHATSAPP_API_VERSION` y revisión cada trimestre |
| Modelo `claude-opus-5-5`, `effort: medium`, `max_tokens 16000` | `extraccion.py:12, 61, 64` | Coste y calidad no medidos | Ya se puede cambiar con `DIARIO_MODELO`. Medir con `diario-evaluar` (Opus frente a Haiku y effort) y decidir |
| Prompt `SISTEMA` en español y para olivar de Extremadura | `extraccion.py:33` | Con otros cultivos o regiones extrae peor | Prompt por cultivo o región en `config.toml`, con su conjunto de evaluación |
| Campos de la ficha (`_CAMPOS`) | `extraccion.py:16` | Otras comunidades piden otros campos | Esquema por formato oficial (ATRIA, RAIF…) |
| Comandos `OK n` / `SI n-código` y respuestas en español | `servidor.py:27-28, 131` | Rígido para el técnico; un solo idioma | Más formas de decirlo y botones interactivos de WhatsApp |
| Parámetro de plantilla `mensaje` y nombre `aviso_plaga` | `servidor.py:100`, `config [whatsapp]` | Si Meta aprueba otra plantilla, hay que tocar código | Nombre de parámetro configurable |
| Validez de la aprobación: 48 h | `avisos.py:12` | Puede no encajar con el ritmo del técnico | Pasarlo a `config.toml` |
| Texto del aviso "preparado con IA…" | `avisos.py:11` | Debe revisarlo un abogado (ley europea de IA, art. 50) | Validarlo y hacerlo configurable |
| Una plaga por semáforo y por cultivo | `semaforo.py` | Olivar tiene más plagas (prays, repilo…) | Umbrales por plaga en `config.toml` y un nivel por plaga |
| Regla "mitad de los días con dato" para el clima; 7 días por defecto | `clima.py:54, 107`, `cli.py:175` | Criterio nuestro, no agronómico | Que lo valide un técnico y pasarlo a config |
| URL de SiAR y tiempos de espera (20 s / 30 s) | `clima.py:17-18`, `whatsapp.py:23` | Si cambia la URL, falla | Config + reintentos con espera creciente |
| Servidor `wsgiref` (un hilo) | `servidor.py:182` | No soporta carga ni llamadas lentas a Claude en paralelo | Servidor WSGI de producción y cola para procesar audios |
| SQLite en un archivo | `almacen.py:37` | Una sola máquina; copias de seguridad manuales | Copia diaria automatizada → Postgres cuando haya varias ATESVE |
| Transcripción desactivada | `servidor.py:224` | Los audios responden "envía el texto" | Adaptador del proveedor elegido |
| Catálogo y umbrales de la demo | `simulacion.py` (`CATALOGO`, `CFG`) | Solo valen para la demo | Nada: la demo es así a propósito |

## 🚀 Despliegue: pendiente para producción real
- [ ] 👤 **Servidor y dominio** (VPS en la UE) y `docker compose up -d --build` siguiendo el README §2.
- [ ] 🤖 **Probar `compose.yaml` completo con certificado real.** La imagen y el Caddyfile están probados; el compose entero no (no hay servidor con dominio).
- [ ] 🤖 **Copia de seguridad diaria** de `datos/atesve.sqlite`, cifrada y fuera del servidor.
- [ ] 🤖 **Monitorización:** alerta si `/salud` falla, desde un servicio externo (no desde el mismo servidor).
- [ ] 🤖 **Borrado de datos según el RGPD:** plazo de conservación y borrado de fichas y audios.
- [ ] 🤖 **Panel con acceso:** hoy `panel.html` se genera como archivo; servirlo con usuario y contraseña.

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
- [ ] 🤖 **Servidor de producción:** sustituir `wsgiref` (ver 🔧 y 🚀).
- [ ] 🤖👤 **Campo "hora de grabación"** dicho por el técnico. WhatsApp solo da la hora de llegada (SPEC §10.4). Antes hay que decidir el diseño, porque hoy las fechas no las pone la IA.
- [ ] 👤 **Revisar la licencia de SIGPAC** antes de automatizar descargas.
- [ ] 👤 **Rellenar el plan para inversores** (`desarrollo/plan-negocio-inversor.md`): nombre, equipo y cuánto pedimos.
- [ ] 👤 **Repetir el modelo en otras comunidades:** ATRIA de Aragón, Madrid y Castilla y León, y RAIF en Andalucía. Hay que leer sus obligaciones.

---

## ✅ Hecho
- [x] Investigación: competidores, normativa, RIFEX, ayudas ATESVE (`desarrollo/`).
- [x] Plan de negocio y PDF sencillo para inversores, v2 con las cifras corregidas.
- [x] Lista oficial de las **119 ATESVE** (27 de olivar), con importes de 2025 y contactos encontrados (`desarrollo/lista-atesve.md`, `desarrollo/atesve-extremadura.csv`).
- [x] Borradores de emails a Sanidad Vegetal, con contactos verificados (archivo local, fuera del repo).
- [x] SPEC del MVP (`mvp/SPEC.md`).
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
- [x] **214 tests**, tests de mutación y CI de GitHub en verde en cada push.
- [x] **Despliegue preparado:** `mvp/Dockerfile` (base fijada por digest, usuario sin privilegios, healthcheck `/salud`) y `deploy/` (`compose.yaml`, `Caddyfile` con HTTPS automático, `.env.example`, `datos.ejemplo/`).
  - Imagen construida y probada con peticiones HTTP reales.
  - El Caddyfile es válido.
- [x] **README de despliegue** paso a paso.
- [x] Repo privado `CristianyepesHackathons/aicampo`.
- [x] **Modo simulación para la presentación** (`diario-demo`): la historia de Juan completa por WhatsApp simulado, con el núcleo real y todo lo simulado marcado. Guion en `DEMO.md`.
