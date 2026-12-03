# Oportunidad Extremadura: RIFEX + técnicos ATESVE (pymes agrícolas pagadas con ayudas)

Fecha: 3 dic 2026 · Etiquetas: **[DATO]** (fuente oficial leída), **[CÁLCULO]** (sale de datos), **[HIPÓTESIS]** (hay que validarla), **[SIN COMPROBAR]**.

## 1. Resumen
- **El hueco [DATO].** Extremadura paga con ayudas un técnico de sanidad vegetal para agrupaciones de **pymes agrícolas**: las ATESVE (Decreto 69/2016). Las grandes cooperativas tienen técnicos propios y software; las ATESVE pequeñas, no.
- **El dolor [DATO].** Para cobrar la ayuda, cada técnico debe:
  - llevar un **libro de visitas** con 13 campos;
  - subir sus conteos de campo a la **Red de Información Fitosanitaria (RIFEX) en menos de 24 h**;
  - entregar una **memoria anual** con 9 apartados: clima, conteos, gráficas, histórico de fitosanitarios…

  Si la justificación es insuficiente, la agrupación devuelve la ayuda.
- **El producto.** Copiloto de IA para ese técnico. Habla al móvil en la parcela y la IA genera:
  - el registro del libro de visitas;
  - los datos listos para RIFEX;
  - el aviso por WhatsApp al agricultor;
  - a final de año, el borrador de la memoria.
- **Cómo se paga con ayudas.** La ayuda **solo paga el salario del técnico [DATO]**: no se puede comprar software con ella. Hay dos palancas indirectas:
  - **+50 % de ayuda mensual y +10 puntos** si la agrupación hace un ensayo innovador de gestión integrada de plagas (Anexo IX). Podemos ser ese ensayo (ver §5);
  - ser proveedor tecnológico de las entidades que cobran las ayudas FEGA de asesoramiento digital.
- **Tamaño honesto.** Extremadura sola es pequeña: **119 ATESVE** pidieron la ayuda en 2026 [DATO, DOE nº 60 de 27/03/2026; ver `lista-atesve.md`]. Mi estimación anterior de ~54 técnicos era errónea. Sirve de **laboratorio regulado** con dinero público asegurado. El negocio está en replicarlo en las ATRIA y agrupaciones equivalentes de otras comunidades, y en el cuaderno digital (CUE) de esos mismos agricultores.

## 2. Qué es RIFEX (verificado vs no)
| Afirmación (del texto que nos pasaron) | Estado |
|---|---|
| Plataforma oficial de sanidad vegetal de la Junta: vigilancia, detección precoz, avisos | [DATO] Junta de Extremadura, documento FEADER 1342204 |
| Presentada en junio de 2024 (Don Benito, 55 aniversario de la Estación de Avisos Agrícolas) | [DATO] |
| Hay un contrato 2024–2025 para construirla y mantenerla | [DATO] FEADER 1342204 |
| Visor público del estado de plagas en tiempo real | [DATO] según la Junta; no he abierto el visor |
| Ejecución técnica por Tragsatec | [SIN COMPROBAR] |
| Mapas en ArcGIS | [SIN COMPROBAR] |
| ¿Tiene API o importación de datos para terceros? | **[SIN COMPROBAR]**: es la primera pregunta para Sanidad Vegetal |

**Conclusión:** RIFEX **no es competidor**. Es el **destino obligatorio** de los datos del técnico, y además una fuente de avisos. Nosotros no sustituimos RIFEX: le quitamos trabajo a quien lo alimenta.

## 3. El cliente: ATESVE (agrupaciones de pymes)
- **Qué son [DATO].** Agrupaciones de productores reconocidas por la Junta. Sus beneficiarios finales deben ser **explotaciones PYME** inscritas en el Registro de Explotaciones Agrarias. Fuente: Resolución de 3 dic 2025, DOE nº 7, 13 ene 2026.
- **Convocatoria 2026 [DATO]:**
  - presupuesto: **1.550.000 €**;
  - tope: **3.199,20 € al mes** por técnico, **9 meses como máximo**;
  - actividad del 1 de febrero al 15 de diciembre, justificación antes del 25 de diciembre;
  - régimen de concurrencia competitiva, con plazo de 20 días hábiles desde la publicación.
- **Programa completo [DATO].** Ayuda de Estado SA.109847: 10.537.260 € para 2023–2029.
- **Técnicos financiados [DATO, corregido].** En 2025 cobraron **117 ATESVE**, que suman exactamente 1.550.000 €. La mayoría recibió 12.937,07 € (≈ 1.437 €/mes): el dinero se **reparte**, muy por debajo del tope de 3.199,20 €/mes. Mi cálculo anterior (presupuesto / tope ≈ 54) era erróneo. Pueden ser más si hay contratos parciales.
- **Mínimo por técnico [DATO, Anexo I de las bases].** Por grupo de cultivo, por ejemplo:
  - olivar: 1.500 ha y 40 titulares;
  - viñedo: 900 ha y 40 titulares;
  - cereal: 5.000 ha y 40 titulares;
  - dehesa: 10.000 ha y 40 titulares;
  - cerezo y hortícolas: 200 ha y 20 titulares.
- **Alcance [CÁLCULO].** 119 ATESVE × 20–40 titulares mínimos = **2.380–4.760 explotaciones pyme como mínimo**. Puntúa más quien supera esos mínimos, así que probablemente son más.
- **Agricultores no socios [DATO].** También pueden recibir el asesoramiento si pagan ellos el servicio. Es una vía directa de cobro al agricultor.
- **Restricción [DATO].** El técnico no puede compaginar el asesoramiento con otros servicios agrarios para la misma agrupación. Nuestro producto es una herramienta suya, no otro servicio.

## 4. El dolor, con fuente (lo que el técnico tiene que hacer para cobrar)
Fuentes: Orden de 17 oct 2023 (DOE nº 204), anexos V y VII, y anexo III de la convocatoria 2026.

| Obligación | Qué hace la IA |
|---|---|
| **Libro de visitas** (anexo V) con, cuando proceda, 13 campos: actividad, fecha, persona asesorada (nombre, NIF, sexo, contacto), parcela (municipio, polígono, parcela, recinto), cultivo y variedad, superficie, motivo, diagnóstico, recomendación, tiempo empleado y firma del no socio | El técnico manda un audio y la IA rellena los campos; los datos de parcela salen de un catálogo cargado una vez |
| **Conteos en RIFEX en tiempo real o en menos de 24 h** | Un audio o foto de la trampa se convierte en conteo estructurado y pasa a RIFEX: por API si existe y, si no, con formato listo para pegar |
| **Reuniones de coordinación** con los conteos de campo | Resumen automático de la semana |
| **Memoria anual** (anexo VII): clima (temperaturas y lluvias), fenología, conteos y gráficas, histórico de fitosanitarios, estrategia de la última década, fauna auxiliar, libro de visitas, apéndices | Borrador automático con datos de AEMET y SiAR y los registros del año; el técnico revisa y firma |
| **Avisos y divulgación a los socios** | El aviso de RIFEX o del boletín se traduce a un WhatsApp por cultivo y zona |

Lo que **no hace** la IA: recetar. La recomendación la firma el técnico GIP (RD 1311/2012). Esto ya estaba en el plan.

**Hipótesis a medir en entrevistas [HIPÓTESIS]:**
1. horas por semana que el técnico dedica a libro, RIFEX y memoria;
2. si la memoria se le acumula en diciembre;
3. si ha perdido o reducido alguna vez una ayuda por la justificación.

## 5. Cómo se paga, siendo honestos
1. **La ayuda ATESVE no paga software [DATO].** Su artículo 3.3 dice que es subvencionable *"exclusivamente"* el salario del técnico. Quien diga lo contrario se equivoca.
2. **Palanca Anexo IX: ensayo innovador [DATO].**
   - Si la agrupación hace *"trabajos de investigación, ensayos, puesta a punto o implantación de nuevos modelos y técnicas para la gestión integrada de plagas"*, gana **+10 puntos**, +5 más si aumenta la fauna auxiliar o la biodiversidad, y la ayuda **mensual sube un 50 %**.
   - Valor real [DATO + CÁLCULO, corregido]: en 2025, **8 ATESVE cobraron ×1,5** (19.405,62 € frente a 12.937,07 €). Con el reparto actual, el extra es **≈ 6.468 €/año**, no los 14.396 € que calculé con el tope. Que la causa sea el Anexo IX es inferencia: el anuncio no lo dice.
   - Requisitos [DATO]:
     - responder a un problema de plaga real de Extremadura;
     - mejorar el medio ambiente;
     - hacerse con medios propios o con I+D o Sanidad Vegetal;
     - ser supervisable;
     - **no** ser un ensayo para obtener patentes de un tercero.
   - Por tanto el ensayo debe ser *"seguimiento digital de [plaga] con registro por voz y alerta temprana"*, cuyo objetivo es la plaga, no nuestro producto. La agrupación es la titular del ensayo y nosotros aportamos la herramienta.
   - **Riesgo:** que Sanidad Vegetal no lo acepte como innovación. Hay que preguntarlo antes.
3. **Los puntos deciden quién cobra [DATO].** Es concurrencia competitiva, con un mínimo de 2 agrupaciones por provincia y grupo de cultivo. Ayudar a una ATESVE a puntuar vale dinero real para ella.
4. **Ayudas FEGA de asesoramiento digital [DATO].**
   - Base: RD 251/2024. Beneficiarios: entidades sin ánimo de lucro o de economía social de ámbito nacional o supraautonómico.
   - Hasta 5.000 € por asesoramiento integral y hasta 200.000 € para crear sistemas de asesoramiento.
   - Segunda convocatoria: 4,7 M€, resuelta en junio de 2026; COAG-IR recibió 4,45 M€; se ejecuta hasta mayo de 2028.
   - Nosotros no podemos pedirla, pero sí ser el **proveedor tecnológico** de quien la cobra [HIPÓTESIS: hay que leer si se puede subcontratar].
5. **Kit Digital para explotaciones en 2026:** no encontré convocatoria vigente [SIN COMPROBAR].
6. **Precio orientativo [HIPÓTESIS].** 30–60 € al mes por técnico. Con las 119 ATESVE de Extremadura serían ~43–86 k€ al año [CÁLCULO]. Equivale a un 3–6 % de los 12.937 € que recibió la mayoría de las ATESVE en 2025. Es suficiente como piloto, insuficiente como empresa: la escala viene de §7.

## 6. Puertas legales que ya existen (poco visibles)
- **Registro de Entidades Habilitadas o Gestoras de CUE-Comerciales [DATO].** Plazo permanente, actualizado el 17/6/2026. Una empresa de servicios agrarios inscrita puede:
  - acceder al Registro de Explotaciones Agrícolas (REA) de Extremadura;
  - **rellenar el cuaderno digital (CUE) de los agricultores**.

  Es la puerta para pasar del técnico al agricultor sin pedir permiso a nadie más.
- **Calendario de ATESVE [DATO].** Reconocimiento de nuevas ATESVE y altas o bajas de socios: del 1 de octubre al 15 de diciembre de cada año. El cambio de técnico se puede hacer todo el año.
- **Calendario de venta [HIPÓTESIS].** La convocatoria de 2026 se aprobó el 3 dic 2025. Si la de 2027 sigue el mismo ritmo, **sale ahora** (diciembre 2026 o enero 2027) y las solicitudes se presentan en 20 días hábiles. Para que una ATESVE meta el ensayo del Anexo IX en 2027, hay que hablar con ella **ya**.
- **RGPD.** El libro de visitas contiene NIF, teléfono y parcela. Seremos *encargados del tratamiento*: contrato con cada ATESVE y datos alojados en la UE.

## 7. Escalado (por qué no es solo Extremadura)
- **Otras comunidades [DATO parcial].** Aragón, Madrid y Castilla y León tienen ATRIA o figuras de asesoramiento subvencionado (páginas oficiales en las fuentes). Andalucía tiene la RAIF. **No he leído sus obligaciones** [SIN COMPROBAR]: es el siguiente trabajo de investigación.
- **Secuencia:**
  1. técnico ATESVE en Extremadura;
  2. técnicos ATRIA de otras comunidades;
  3. CUE de sus agricultores pyme (obligatorio desde 2027–2028, ver plan);
  4. Europa, donde la Directiva 2009/128/CE obliga a la gestión integrada de plagas en toda la UE.

## 8. Riesgos
| Riesgo | Mitigación |
|---|---|
| La Junta o su proveedor añade a RIFEX una app de campo con voz | Ser multi-región y multi-red; la Junta no hará el CUE comercial ni WhatsApp a socios |
| RIFEX no tiene API | Exportación asistida; pedir el formato a Sanidad Vegetal |
| Mercado pequeño en Extremadura | Usarlo como piloto y como referencia pública, y saltar a otras comunidades |
| El Anexo IX no acepta el ensayo | Preguntarlo antes de presentarlo; si no, vender por ahorro de horas |
| La IA da una recomendación errónea | Solo redacta y estructura; el técnico valida y firma |

## 9. Próximos pasos (esta semana)
1. **Lista de ATESVE.** Sacar las agrupaciones beneficiarias de 2024–2026 de la BDNS o infosubvenciones y del DOE; las resoluciones de concesión suelen publicarse. Con eso tenemos la lista de contactos real.
2. **Llamar a 5 ATESVE** con 3 preguntas:
   - horas que dedican a libro, RIFEX y memoria;
   - salario del técnico frente al tope;
   - si han hecho alguna vez el Anexo IX.
3. **Escribir a Sanidad Vegetal**, con 3 preguntas:
   - ¿tiene RIFEX API o formato de importación?
   - ¿aceptarían como Anexo IX un ensayo de seguimiento digital?
   - ¿cuándo sale la convocatoria de 2027?
4. **Prototipo de 2 semanas.** Audio → registro del libro de visitas (13 campos) + borrador del apartado 3 de la memoria (clima con AEMET/SiAR).

## Fuentes
- Convocatoria 2026, extracto: https://doe.juntaex.es/pdfs/doe/2026/70o/26060040.pdf
- Convocatoria 2026, texto completo con anexo III: https://doe.juntaex.es/pdfs/doe/2026/70o/25064379.pdf
- Bases reguladoras (Orden de 17 oct 2023), con art. 3 y anexos I, V, VII y IX: https://doe.juntaex.es/pdfs/doe/2023/2040o/23050187.pdf
- RIFEX (FEADER 1342204): https://juntaex.es/documents/77055/25853544/FEADER_1342204.pdf
- Plan PEXSAVE: https://www.juntaex.es/w/pexsave
- Trámite ATESVE: https://www.juntaex.es/w/5630
- Ficha de la ayuda: https://www.juntaex.es/w/5341
- Registro de CUE-Comerciales: https://www.juntaex.es/es/w/0716125
- Ayudas FEGA de asesoramiento digital: https://www.mapa.gob.es/es/desarrollo-rural/temas/innovacion-medio-rural/ayudas-asesoramiento-digitalizacion/default.aspx y https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/agricultura/paginas/2026/170626-ayudas-iniciativas-asesoramiento-digital.aspx
- SILVA-F (CICYTEX, alerta de la seca, otra fuente de avisos): https://www.juntaex.es/w/20260406-cicytex-desarrolla-un-sistema-de-alerta-online-seca
- Programa SA.109847 (registro de ayudas de la Comisión): https://ec.europa.eu/competition/state_aid/cases/265552/265552_1772936_6_1.pdf
- ATRIA en otras comunidades: https://www.aragon.es/sanidad-y-certificacion-vegetal/gestion-integrada-de-plagas/atrias · https://sede.comunidad.madrid/ayudas-becas-subvenciones/ayudas-atrias-2025
