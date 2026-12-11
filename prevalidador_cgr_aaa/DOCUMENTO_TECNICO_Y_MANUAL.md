# Prevalidador AAA – Contraloría General de la República
## Documento técnico, catálogo de reglas y manual de uso (versión 1.0 – diciembre de 2026)

**Archivos entregados (carpeta `prevalidador_cgr_aaa/`):**

| Archivo | Contenido |
|---|---|
| `Prevalidador_AAA_CGR_MAESTRO.xlsx` | Archivo maestro **vacío**, cerrado y protegido (entregable oficial). |
| `Prevalidador_AAA_CGR_EJEMPLO_FICTICIO.xlsx` | Copia aparte con datos **ficticios**, rotulada en cada hoja; incluye 10 errores sembrados a propósito. |
| `build_prevalidador.py` | Generador reproducible: regenera ambos libros con `python build_prevalidador.py`. |
| `DOCUMENTO_TECNICO_Y_MANUAL.md` | Este documento. |

**Contraseña de desprotección (hojas y estructura del libro):** `CGR.Prevalida.2026`
*Entregarla solo al administrador funcional de la CGR. No está escrita dentro del libro. Para cambiarla, edite la constante `PASSWORD` del generador y vuelva a generar los libros.*

---

## (a) Estructura del libro hoja por hoja

Convenciones comunes a todas las hojas (letra Arial Narrow; paleta verde institucional definida en las constantes `VERDE_*` del generador):

- **Amarillo claro con borde grueso**: casilla diligenciable. Es la **única** celda desbloqueada.
- **Verde claro**: etiqueta pre-impresa y bloqueada (servicio, vigencia, rubro, segmento).
- **Gris**: cálculo automático bloqueado. Las fórmulas son visibles para que puedan auditarse.
- **Gris oscuro "N/A"**: no aplica al servicio. Está bloqueada.
- **Columnas `H-xx`**: cada una es una regla. Muestra el código de hallazgo cuando la regla se incumple y queda vacía cuando se cumple.
- **Semáforo por fila**: ROJO si hay un hallazgo de severidad Alta, AMARILLO si es Media o Baja, VERDE si no hay hallazgos.
- **Ayuda en cada casilla**: al seleccionarla aparece un mensaje con el tipo de dato, el formato y la norma asociada. El encabezado de la columna tiene una nota con la misma información.

| Hoja | Diligenciable (amarillo) | Bloqueado / calculado |
|---|---|---|
| **0_INSTRUCTIVO** | Nada | Objeto, pasos de uso, convenciones de color, protección, severidades, glosario, fundamento normativo y advertencia de confidencialidad. |
| **M0_IDENTIFICACION** | C6:C32 (25 campos): NIT, DV, razón social, sigla, naturaleza, ID SUI, representante legal, cédula, departamento, municipio, código DANE, clasificación CRA, presta/suscriptores por servicio, fecha de corte, responsable, cargo, correo, teléfono, radicado SUI y fecha de diligenciamiento | DV calculado con el algoritmo módulo 11 de la DIAN, clasificación calculada (más de 5.000 suscriptores = Grande), clasificación aplicada a M5, columna E de validación por campo y tabla de reglas H-M0-01 a 05 |
| **M1_PRESUPUESTO** | 225 filas pre-impresas (3 servicios × 5 vigencias × 15 rubros). Columnas F a N: código presupuestal, inicial, adiciones, reducciones, compromisos/reconocimientos, obligaciones, pagos/recaudo y acto de soporte | Definitivo = Inicial + Adiciones − Reducciones, Ejecución $, Ejecución %, reglas H-M1-01 a 06 y semáforo. A la derecha, resumen de equilibrio presupuestal por servicio y vigencia (H-M1-07) |
| **M2_TARIFAS** | **2A** (Acu/Alc × vigencia): marco CRA, CMA, CMO, CMI, CMT, cargo fijo, cargo por consumo, acto y fecha. **2C** (3 servicios × 5 vigencias × 11 segmentos): cargo fijo y de consumo plenos, factor (−subsidio/+contribución), cargos aplicados, consumo de referencia, tarifa final y acto | Reconstrucción tarifaria (CF = CMA; CC = CMO + CMI + CMT; tarifa = CFA + CCA × consumo), factor implícito, tope y mínimo del segmento, cargo adoptado (2A o CFT de M6), reglas H-M2-01 a 11 y semáforo |
| **M3_SUBSIDIOS** | 165 filas (servicio × vigencia × estrato/uso): suscriptores, consumo, subsidio, contribución, fuente del recurso y soporte | Balance (contribución − subsidio), tipo de segmento, reglas H-M3-01 a 04 y semáforo. A la derecha, balance del FSRI por servicio y vigencia (superávit o déficit) |
| **M4_EEFF** | Zona de captura de 2.000 filas: servicio (incluye Consolidado), periodo (2022-DIC a 2026-DIC, 2026-MAR y 2026-JUN), estado financiero, código CGN o elemento XBRL, descripción, concepto clave, valor SUI, valor certificado y radicado | Valor para análisis, diferencia y % frente al SUI, vigencia, clase esperada y reglas H-M4-01, 02, 03 y 08. A la derecha, agregados por concepto (28 combinaciones servicio × periodo), EBITDA, resultado calculado, Activo − (Pasivo + Patrimonio), y reglas H-M4-04, 05 (separación contable SUCG), 06 y 07 |
| **M5_INDICADORES** | Nada | 336 filas (4 servicios × 7 periodos × 12 indicadores): fórmula, numerador, denominador, resultado, estándar, límites (la banda de RDP depende de la clasificación), semáforo CUMPLE / NO CUMPLE / SIN DATOS, interpretación y código de hallazgo H-M5-01 a 12 |
| **M6_ASEO** | 5 filas (vigencias): marco, CCS, CLUS, CBLS, CFT, CRT, CDF, CTL, CVNA, VBA, CVA, tarifa final, toneladas dispuestas y aprovechadas, suscriptores, frecuencia, km barridos, acto y fecha | CFT, CVNA y tarifa calculados, t/suscriptor-mes, $/tonelada, % de aprovechamiento, reglas H-M6-01 a 08 y semáforo |
| **M7_OPERATIVOS** | 15 filas (servicio × vigencia): suscriptores facturados y activos, m³ producidos y facturados, IPUF reportado, consumo por estratos 1 a 6, continuidad, IRCA, pérdidas, toneladas, km de red y soporte. Las casillas que no aplican al servicio quedan en "N/A" | IPUF calculado = (producido − facturado)/(suscriptores × 12), pérdidas calculadas, reglas H-M7-01 a 08 y semáforo |
| **M8_RESULTADOS** | Nada | **A** Identificación · **B** Conclusión (APROBADO / CON OBSERVACIONES / RECHAZADO; "SIN INFORMACIÓN" si el archivo está vacío) y conteo Alta/Media/Baja · **C** Semáforo módulo × servicio · **D** Lista compacta de hallazgos presentados · **E** Tabla de hallazgos (código, módulo, servicio, descripción, norma, severidad, acción, ocurrencias por vigencia 2022–2026) · **F** Completitud (servicio prestado × módulo × vigencia/periodo) · **G** Cruces entre módulos (H-X-01 a 06) |
| **CATALOGO_REGLAS** | Nada | Catálogo completo con la ubicación exacta (hoja!rango) de cada fórmula |
| **PARAMETROS** (oculta) | Nada | Listas (servicios, vigencias, periodos, segmentos, rubros, conceptos, departamentos, marcos CRA, fuentes), topes de subsidio y factores mínimos de contribución, tolerancias, estándares de indicadores y límites de M6 |

**Decisiones de diseño que conviene conocer:**

1. **Filas pre-impresas en M1, M2, M3, M6 y M7.** Servicio, vigencia y rubro/segmento vienen impresos y bloqueados, en lugar de listas que el prestador elige. Así se cumple el requisito de "filas bloqueadas con los rubros", no hay errores de clasificación y la completitud se puede medir. M4 sí usa listas, porque el número de cuentas varía de un prestador a otro.
2. **Sin tablas dinámicas.** Una tabla dinámica no se puede actualizar en una hoja protegida. Los paneles de M8 usan SUMIFS/COUNTIFS e INDEX/MATCH, que se recalculan solos y funcionan en Excel 2010 o posterior sin macros.
3. **Componentes de aseo solo en M6.** No se capturan dos veces. La tabla 2C de M2 los cruza automáticamente con el CFT de M6.
4. **Ayuda en las casillas.** Cada una de las 22.475 casillas diligenciables tiene un mensaje de entrada con el tipo, el formato y la norma. Además, cada encabezado de columna y cada campo de M0 tienen una nota de Excel (147 notas). No se usa una nota por celda porque haría el libro inmanejable.
5. **Fórmulas visibles.** No se ocultan, para que cada validación se pueda rastrear y auditar.
6. **2026 parcial.** En 2026, presupuesto, subsidios y operativos se comparan con lo acumulado a la fecha de corte. Los periodos posteriores a esa fecha quedan como "NO EXIGIBLE" en el control de completitud.

---

## (b) Catálogo de validaciones y códigos de hallazgo

Severidad → efecto: **Alta** = ROJO y la conclusión es RECHAZADO · **Media** = AMARILLO, CON OBSERVACIONES · **Baja** = AMARILLO, CON OBSERVACIONES (alerta de trazabilidad o analítica).
La lógica exacta, la acción requerida y la ubicación de cada fórmula están en la hoja `CATALOGO_REGLAS`.

| Código | Módulo | Tipo | Descripción | Norma | Severidad |
|---|---|---|---|---|---|
| H-M0-01 | M0 | Completitud | Campo obligatorio de identificación sin diligenciar | Ley 142/1994 art. 53; Ley 1474/2011; Res. SSPD 20261000382725/2026 | Alta |
| H-M0-02 | M0 | Aritmética | Dígito de verificación (DV) no corresponde al NIT | Estatuto Tributario art. 555-1 (RUT); Ley 1474/2011 | Alta |
| H-M0-03 | M0 | Regulatoria | Clasificación CRA incoherente con el número de suscriptores | Res. CRA 688/2014; Res. CRA 825/2017; Res. CRA 720/2015 | Media |
| H-M0-04 | M0 | Consistencia | Servicio declarado como no prestado con suscriptores reportados | Ley 142/1994 art. 53; Decreto 1077/2015 | Media |
| H-M0-05 | M0 | Trazabilidad | Sin radicado SUI o certificación de soporte | Ley 1474/2011; Ley 1755/2015 | Baja |
| H-M1-01 | M1 | Completitud | Rubro con ejecución pero sin presupuesto inicial | Ley 142/1994 art. 50; Ley 1474/2011 | Media |
| H-M1-02 | M1 | Aritmética | Presupuesto definitivo negativo | Ley 142/1994 art. 50; Ley 610/2000 | Alta |
| H-M1-03 | M1 | Aritmética | Cadena de ejecución incumplida (Pagos ≤ Obligaciones ≤ Compromisos ≤ Definitivo) | Ley 610/2000 art. 6; Ley 1474/2011 | Alta |
| H-M1-04 | M1 | Consistencia | Ejecución presupuestal superior al 100 % | Ley 142/1994 art. 50; Ley 610/2000 | Media |
| H-M1-05 | M1 | Consistencia | Ejecución presupuestal inferior al 50 % (vigencia cerrada) | Ley 1474/2011 (planeación) | Baja |
| H-M1-06 | M1 | Trazabilidad | Rubro sin acto administrativo de soporte | Ley 1474/2011; Ley 1755/2015 | Baja |
| H-M1-07 | M1 | Aritmética | Desequilibrio presupuestal: ingresos definitivos ≠ gastos definitivos | Ley 142/1994 art. 50; principio de equilibrio presupuestal | Media |
| H-M2-01 | M2 | Regulatoria | Cargo fijo adoptado ≠ CMA del estudio de costos | Res. CRA 688/2014; Res. CRA 825/2017; Ley 142/1994 art. 90 | Alta |
| H-M2-02 | M2 | Regulatoria | Cargo por consumo adoptado ≠ CMO + CMI + CMT | Res. CRA 688/2014; Res. CRA 825/2017; Ley 142/1994 art. 90 | Alta |
| H-M2-03 | M2 | Trazabilidad | Costos de referencia sin acto administrativo, fecha o marco tarifario | Ley 142/1994 arts. 87 y 125; Res. CRA 943/2021 | Media |
| H-M2-04 | M2 | Aritmética | Tarifa final facturada ≠ tarifa reconstruida | Ley 142/1994 art. 90; Res. CRA 943/2021 | Alta |
| H-M2-05 | M2 | Regulatoria | Subsidio superior al tope legal del estrato | Ley 142/1994 art. 99.6; Ley 1450/2011 art. 125 | Alta |
| H-M2-06 | M2 | Regulatoria | Subsidio otorgado a estrato 5, 6, comercial o industrial | Ley 142/1994 arts. 89 y 99 | Alta |
| H-M2-07 | M2 | Regulatoria | Factor de contribución inferior al mínimo | Ley 142/1994 art. 89; Decreto 1077/2015 | Media |
| H-M2-08 | M2 | Regulatoria | Factor distinto de cero en estrato 4, oficial o especial | Ley 142/1994 arts. 89 y 99; Decreto 1077/2015 | Media |
| H-M2-09 | M2 | Consistencia | Tarifa aplicada ≠ tarifa adoptada × (1 + factor) | Ley 142/1994 arts. 87, 89 y 90 | Alta |
| H-M2-10 | M2 | Consistencia | Cargo fijo pleno del segmento ≠ cargo fijo adoptado (M2-2A / M6) | Ley 142/1994 art. 90; Res. CRA 688/2014; Res. CRA 720/2015 | Media |
| H-M2-11 | M2 | Completitud | Tarifa por segmento incompleta o sin acto administrativo | Ley 142/1994 art. 87; Ley 1474/2011 | Media |
| H-M3-01 | M3 | Regulatoria | Subsidio registrado a estrato 5, 6, comercial o industrial | Ley 142/1994 arts. 89 y 99 | Alta |
| H-M3-02 | M3 | Regulatoria | Contribución registrada a estratos 1, 2 o 3 | Ley 142/1994 art. 89 | Alta |
| H-M3-03 | M3 | Completitud | Subsidio/contribución sin suscriptores asociados | Ley 142/1994 art. 99; Decreto 1077/2015 | Media |
| H-M3-04 | M3 | Trazabilidad | Subsidio sin fuente del recurso | Ley 142/1994 art. 89; Decreto 1077/2015; Ley 1474/2011 | Media |
| H-M4-01 | M4 | Consistencia | Diferencia entre valor reportado al SUI y valor certificado | Ley 142/1994 art. 53; Res. SSPD 20261000382725/2026 (XBRL) | Media |
| H-M4-02 | M4 | Consistencia | Concepto clave incoherente con la clase del código contable | Res. SSPD 1416 y 1417/1997 (SUCG) | Media |
| H-M4-03 | M4 | Completitud | Registro contable incompleto | Res. SSPD 20261000382725/2026 | Media |
| H-M4-04 | M4 | Aritmética | Ecuación contable: Activo ≠ Pasivo + Patrimonio | Res. SSPD 1416/1997 (SUCG); Marco normativo CGN | Alta |
| H-M4-05 | M4 | Consistencia | Separación contable: Σ servicios ≠ Consolidado | Ley 142/1994 art. 18; Res. SSPD 1416 y 1417/1997 (SUCG) | Alta |
| H-M4-06 | M4 | Aritmética | Resultado del ejercicio reportado ≠ resultado calculado | Res. SSPD 1416/1997 (SUCG) | Media |
| H-M4-07 | M4 | Consistencia | Efectivo del balance ≠ efectivo final del flujo de efectivo | Marco normativo CGN; Res. SSPD 1416/1997 | Media |
| H-M4-08 | M4 | Trazabilidad | Cuenta sin radicado SUI o soporte | Res. SSPD 20261000382725/2026; Ley 1474/2011 | Baja |
| H-M5-01 | M5 | Regulatoria | Liquidez ajustada fuera del estándar (≥ 1,1) | Res. CRA 315/2005; Ley 142/1994 art. 87.4 | Media |
| H-M5-02 | M5 | Regulatoria | Endeudamiento fuera del estándar (≤ 70 % (referencial)) | Res. CRA 315/2005 – referencial CGR; Ley 142/1994 art. 87.4 | Baja |
| H-M5-03 | M5 | Regulatoria | Relación de endeudamiento (Pasivo / Patrimonio) fuera del estándar (0,8 – 1,2 grandes / 0,8 – 1,5 pequeños) | Res. CRA 315/2005; Ley 142/1994 art. 87.4 | Media |
| H-M5-04 | M5 | Regulatoria | Flujos comprometidos fuera del estándar (0 – 3,0 veces (referencial)) | Res. CRA 315/2005 – referencial CGR; Ley 142/1994 art. 87.4 | Media |
| H-M5-05 | M5 | Regulatoria | Cubrimiento de costos y gastos fuera del estándar (≥ 1) | Ley 142/1994 art. 87; Res. CRA 315/2005; Ley 142/1994 art. 87.4 | Alta |
| H-M5-06 | M5 | Regulatoria | Índice de solvencia patrimonial fuera del estándar (≥ 1) | Res. CRA 315/2005; Ley 142/1994 art. 87.4 | Alta |
| H-M5-07 | M5 | Regulatoria | Rotación de cartera (días) fuera del estándar (≤ 60 días (referencial)) | Referencial CGR; Ley 142/1994 art. 87.4 | Baja |
| H-M5-08 | M5 | Regulatoria | Margen bruto fuera del estándar (≥ 0 %) | Referencial CGR; Ley 142/1994 art. 87.4 | Baja |
| H-M5-09 | M5 | Regulatoria | Margen operacional fuera del estándar (≥ 0 %) | Referencial CGR; Ley 142/1994 art. 87.4 | Media |
| H-M5-10 | M5 | Regulatoria | Margen neto fuera del estándar (≥ 0 %) | Referencial CGR; Ley 142/1994 art. 87.4 | Baja |
| H-M5-11 | M5 | Regulatoria | EBITDA ($) fuera del estándar (> 0) | Referencial CGR; Ley 142/1994 art. 87.4 | Media |
| H-M5-12 | M5 | Regulatoria | Margen EBITDA fuera del estándar (≥ 0 %) | Referencial CGR; Ley 142/1994 art. 87.4 | Baja |
| H-M6-01 | M6 | Aritmética | CFT ≠ CCS + CLUS + CBLS | Res. CRA 720/2015 y modificatorias | Alta |
| H-M6-02 | M6 | Aritmética | CVNA ≠ CRT + CDF + CTL | Res. CRA 720/2015 y modificatorias | Alta |
| H-M6-03 | M6 | Aritmética | Tarifa final ≠ CFT + CVNA + CVA | Res. CRA 720/2015; Ley 142/1994 art. 90 | Alta |
| H-M6-04 | M6 | Consistencia | Producción de residuos por suscriptor fuera de rango | Res. CRA 720/2015 | Media |
| H-M6-05 | M6 | Regulatoria | Frecuencia de recolección inferior a la mínima | Decreto 1077/2015 (servicio público de aseo) | Media |
| H-M6-06 | M6 | Regulatoria | Componente tarifario fuera de los límites parametrizados | Res. CRA 720/2015; Res. CRA 751/2016 | Alta |
| H-M6-07 | M6 | Trazabilidad | Tarifa de aseo sin acto administrativo o marco tarifario | Ley 142/1994 art. 87; Res. CRA 720/2015 | Media |
| H-M6-08 | M6 | Consistencia | Incoherencia entre toneladas aprovechadas y CVA/VBA | Res. CRA 720/2015; Decreto 1077/2015 | Baja |
| H-M7-01 | M7 | Aritmética | m³ facturados mayores que m³ producidos | Res. CRA 688/2014 | Alta |
| H-M7-02 | M7 | Consistencia | Suscriptores activos mayores que facturados | Ley 142/1994 art. 146 | Media |
| H-M7-03 | M7 | Regulatoria | IPUF superior al estándar | Res. CRA 688/2014 | Media |
| H-M7-04 | M7 | Consistencia | Pérdidas reportadas ≠ pérdidas calculadas | Res. CRA 688/2014 | Media |
| H-M7-05 | M7 | Regulatoria | IRCA con riesgo (superior al máximo) | Decreto 1575/2007; Res. MinSalud 2115/2007; Ley 142/1994 art. 136 | Alta |
| H-M7-06 | M7 | Regulatoria | Continuidad inferior al estándar | Res. CRA 688/2014; Ley 142/1994 art. 136 | Media |
| H-M7-07 | M7 | Completitud | Datos operativos incompletos para el servicio | Res. SSPD 20261000382725/2026; Ley 142/1994 art. 53 | Media |
| H-M7-08 | M7 | Consistencia | IPUF reportado ≠ IPUF calculado | Res. CRA 688/2014 | Baja |
| H-X-01 | Cruces | Consistencia | Contribuciones M3 ≠ recaudo de contribuciones en M1 | Ley 142/1994 art. 89; Decreto 1077/2015 | Media |
| H-X-02 | Cruces | Consistencia | Déficit de subsidios sin cobertura de transferencias | Ley 142/1994 arts. 89 y 99; Decreto 1077/2015; Decreto 229/2002 | Alta |
| H-X-03 | Cruces | Consistencia | Recaudo de ingresos tarifarios (M1) vs. ingresos operacionales (M4) | Ley 142/1994 art. 50; Res. SSPD 1416/1997 | Baja |
| H-X-04 | Cruces | Consistencia | Toneladas dispuestas M7 ≠ M6 | Res. CRA 720/2015 | Media |
| H-X-05 | Cruces | Consistencia | Suscriptores de aseo M7 ≠ M6 | Res. CRA 720/2015 | Media |
| H-X-06 | Cruces | Consistencia | Suscriptores M0 ≠ suscriptores facturados M7 (año de corte) | Ley 142/1994 art. 53 | Media |
| H-C-01 | Completitud | Completitud | Servicio prestado sin información en el módulo/vigencia | Ley 142/1994 art. 53; Ley 1474/2011; Constitución Política arts. 267, 365 y 367 | Alta |
| H-C-02 | Completitud | Completitud | Corte intermedio 2026 (marzo/junio) sin estados financieros | Res. SSPD 20261000382725/2026 | Media |

**Parámetros que fijé por criterio y que la CGR debe validar** (hoja PARAMETROS; quedan como "referencial CGR – parametrizable"):

- Tolerancias: aritmética 1 %, SUI 0,5 %, cruces 10 %, recaudo frente a causación 30 %, suscriptores 10 % y contable $1.000.
- Ejecución presupuestal entre 50 % y 100 %.
- Endeudamiento máximo 70 %, flujos comprometidos entre 0 y 3 veces, rotación de cartera máxima 60 días.
- Márgenes y EBITDA mayores o iguales a 0.
- Continuidad mínima 98 %, producción de residuos entre 0,01 y 0,5 t/suscriptor-mes, diferencia de pérdidas máxima 5 p.p.
- Factores mínimos de contribución: estrato 5 50 %, estrato 6 60 %, comercial 50 %, industrial 30 %. Verificar contra el acuerdo municipal vigente.
- **Límites de los componentes de aseo (H-M6-06): quedan en blanco** (la regla no se evalúa) hasta que la CGR los cargue con los techos de la Res. CRA 720/2015 actualizados para cada vigencia.

Tomados del encargo o de la norma: LA ≥ 1,1; RDP 0,8–1,2 (grandes) y 0,8–1,5 (pequeños); CG ≥ 1; topes de subsidio de 70 %, 40 % y 15 %; IPUF ≤ 6; IRCA ≤ 5 %; umbral de 5.000 suscriptores.

**Fuentes normativas que agregué** porque una regla las necesita: Estatuto Tributario art. 555-1 (DV del NIT), Decreto 1575/2007 y Res. MinSalud 2115/2007 (IRCA), Res. CRA 853/2018 (aseo, hasta 5.000 suscriptores), Ley 1176/2007 (SGP-APSB). La cita de la Res. SSPD 20261000382725 de 2026 (XBRL) se usa tal como venía en el encargo.

---

## (c) Instrucciones para construir el archivo protegido con solo casillas editables

### Opción recomendada: generar el libro con el script (reproducible y auditable)

```bash
python build_prevalidador.py
```

El script solo necesita Python 3 y `openpyxl`. Hace lo siguiente:

1. Crea la hoja `PARAMETROS` con las listas y define nombres de rango (`L_SERVICIOS`, `P_TOL_ARIT`, `M0_NIT`…). Todas las validaciones y fórmulas usan esos nombres.
2. En cada hoja, deja todas las celdas bloqueadas (es el estado por defecto de Excel). Solo las casillas de captura se marcan con `Protección → Bloqueada = No`, relleno amarillo claro y borde.
3. Asigna una validación de datos a cada casilla de captura: listas cerradas, enteros o decimales con rango, fechas con rango, longitud de texto, o reglas personalizadas (correo, teléfono de 10 dígitos). El estilo de error es "Detener", con mensaje de entrada.
4. Escribe las fórmulas de cálculo y las reglas (columnas `H-xx`) y aplica el formato condicional del semáforo.
5. Protege cada hoja con la contraseña. Solo se permite seleccionar celdas, ajustar el ancho y alto de filas y columnas y, en M4, M5, M8 y el catálogo, usar el autofiltro. Insertar o eliminar filas y columnas, ordenar y dar formato a celdas queda bloqueado.
6. Oculta `PARAMETROS` y protege la **estructura del libro** con la misma contraseña. Así no se pueden agregar, eliminar, renombrar, mover, ocultar ni mostrar hojas.
7. Genera la copia de ejemplo con los datos ficticios en un archivo aparte. El maestro queda vacío.

### Opción manual en Excel (para replicar o modificar)

1. **Revisar → Desproteger hoja** y **Revisar → Proteger libro** (con la contraseña) en cada hoja que vaya a modificar.
2. Seleccione toda la hoja (Ctrl+A) → **Formato de celdas → Protección → marcar "Bloqueada"**.
3. Seleccione solo las casillas de captura → **Formato de celdas → Protección → desmarcar "Bloqueada"** → relleno amarillo claro (#FFF9C4) y borde.
4. Con las mismas casillas seleccionadas: **Datos → Validación de datos**. Elija el tipo (Lista con `=L_xxx`, Número entero, Decimal, Fecha, Longitud del texto o Personalizada), escriba el **Mensaje de entrada** (tipo, formato y norma) y en **Mensaje de error** elija estilo "Detener".
5. **Revisar → Proteger hoja**, con la contraseña. Deje marcadas solo "Seleccionar celdas bloqueadas", "Seleccionar celdas desbloqueadas", "Formato de columnas", "Formato de filas" y, si aplica, "Usar Autofiltro".
6. Clic derecho en la pestaña `PARAMETROS` → **Ocultar**.
7. **Revisar → Proteger libro** → marcar "Estructura" → contraseña.
8. Guarde como `.xlsx`, que no admite macros.
9. Calcule y registre el hash SHA-256 del maestro como control de integridad:
   ```bash
   sha256sum Prevalidador_AAA_CGR_MAESTRO.xlsx
   ```
   En Windows: `certutil -hashfile Prevalidador_AAA_CGR_MAESTRO.xlsx SHA256`.

> La protección de Excel evita cambios accidentales o no autorizados en el uso normal, pero **no es cifrado**. La integridad del archivo recibido debe verificarse por hash y por la consistencia de las fórmulas.

---

## Manual breve de uso (para el prestador y para el analista de la CGR)

**Prestador:**

1. Abra el archivo maestro y lea la hoja `0_INSTRUCTIVO`.
2. Diligencie **solo las casillas amarillas**, en este orden: M0 → M1 → M2 → M3 → M4 → M6 → M7. M5 y M8 se calculan solos.
3. Para pegar datos, use **Pegado especial → Valores**. El pegado normal puede reemplazar la validación de la celda.
4. Escriba los valores en pesos corrientes. Costos y gastos en M4 van **en positivo**. Los porcentajes se escriben como porcentaje (15 % o 0,15) y las fechas como dd/mm/aaaa.
5. En M4, use un "Concepto clave" en las líneas de total (activo total, pasivo total, ingresos operacionales, etc.) y "Detalle (no agrega)" en las cuentas auxiliares, para no sumar dos veces.
6. Revise **M8**. Corrija cada hallazgo de la lista compacta (sección D) o justifíquelo. Envíe el archivo cuando la conclusión sea APROBADO o CON OBSERVACIONES debidamente justificadas.

**Analista de la CGR:**

1. Verifique el hash del archivo recibido contra el del maestro distribuido.
2. Lea la conclusión (M8-B) y el semáforo (M8-C). Use el autofiltro de la tabla E por severidad o servicio.
3. Para cada código, la hoja `CATALOGO_REGLAS` indica la lógica, la norma y la celda exacta de la regla.
4. Para ajustar tolerancias o estándares: desproteja el libro con la contraseña, muestre `PARAMETROS`, edite los valores, vuelva a ocultar la hoja y protéjala de nuevo. Registre el cambio en el expediente.

**Ejemplo ficticio.** El ejemplo da **RECHAZADO** porque detecta exactamente los 10 errores sembrados y ningún otro:

- **Alta (5):** H-M1-03, H-M2-02, H-M2-05, H-M2-06 y H-M6-01.
- **Media (4):** H-M3-04, H-M4-01, H-M7-03 y H-X-01.
- **Baja (1):** H-M1-05.

Sirve para capacitación y para comprobar que el motor funciona.
