# -*- coding: utf-8 -*-
"""
Generador del PREVALIDADOR AAA – Contraloría General de la República.

Produce dos libros:
  1. Prevalidador_AAA_CGR_MAESTRO.xlsx           -> archivo maestro VACÍO, cerrado y protegido.
  2. Prevalidador_AAA_CGR_EJEMPLO_FICTICIO.xlsx  -> copia aparte con datos FICTICIOS.

Sin macros: validación de datos, formato condicional y fórmulas nativas de Excel.
Uso:  python build_prevalidador.py  [carpeta_salida]
"""
import sys
import os
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment, Protection
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.comments import Comment
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.workbook.protection import WorkbookProtection
from openpyxl.utils import get_column_letter as CL, column_index_from_string as CI

PASSWORD = "CGR.Prevalida.2026"
VERSION = "1.0 – diciembre de 2026"

# ---------------------------------------------------------------------------
# CATÁLOGOS BASE
# ---------------------------------------------------------------------------
SERVICIOS = ["Acueducto", "Alcantarillado", "Aseo"]
SERV_EEFF = SERVICIOS + ["Consolidado"]
SERV_AA = ["Acueducto", "Alcantarillado"]
VIGENCIAS = [2022, 2023, 2024, 2025, 2026]
PERIODOS = [  # (código, fecha fin, días)
    ("2022-DIC", date(2022, 12, 31), 365),
    ("2023-DIC", date(2023, 12, 31), 365),
    ("2024-DIC", date(2024, 12, 31), 366),
    ("2025-DIC", date(2025, 12, 31), 365),
    ("2026-MAR", date(2026, 3, 31), 90),
    ("2026-JUN", date(2026, 6, 30), 181),
    ("2026-DIC", date(2026, 12, 31), 365),
]
# Segmento, tipo, tope de subsidio, factor mínimo de contribución
SEGMENTOS = [
    ("Estrato 1", "Subsidiable", 0.70, None),
    ("Estrato 2", "Subsidiable", 0.40, None),
    ("Estrato 3", "Subsidiable", 0.15, None),
    ("Estrato 4", "Neutro", None, None),
    ("Estrato 5", "Contribuyente", None, 0.50),
    ("Estrato 6", "Contribuyente", None, 0.60),
    ("Comercial", "Contribuyente", None, 0.50),
    ("Industrial", "Contribuyente", None, 0.30),
    ("Oficial", "Neutro", None, None),
    ("Especial", "Neutro", None, None),
    ("Aforado", "Según uso", None, None),
]
SEG_NAMES = [s[0] for s in SEGMENTOS]
RUBROS = [
    ("ING - Ingresos tarifarios (venta de servicios)", "Ingreso"),
    ("ING - Subsidios (transferencias FSRI / SGP-APSB)", "Ingreso"),
    ("ING - Contribuciones (aporte solidario)", "Ingreso"),
    ("ING - Otros ingresos", "Ingreso"),
    ("ING - Recursos de capital", "Ingreso"),
    ("GAS - Gastos de personal", "Gasto"),
    ("GAS - Gastos de operación", "Gasto"),
    ("GAS - Mantenimiento", "Gasto"),
    ("GAS - Energía", "Gasto"),
    ("GAS - Insumos químicos", "Gasto"),
    ("GAS - Comercialización", "Gasto"),
    ("GAS - Inversión", "Gasto"),
    ("GAS - Servicio de la deuda", "Gasto"),
    ("GAS - Transferencias", "Gasto"),
    ("GAS - Gastos generales", "Gasto"),
]
R_TARIF, R_SUBS, R_CONTR = RUBROS[0][0], RUBROS[1][0], RUBROS[2][0]

# Conceptos clave de estados financieros: (etiqueta, clase esperada CGN/SUCG, clave, agrega)
CONCEPTOS = [
    ("Efectivo y equivalentes", "1", "EFE", True),
    ("Cuentas por cobrar servicios públicos", "1", "CXC", True),
    ("Inventarios", "1", "INV", True),
    ("Activo corriente", "1", "ACT_C", True),
    ("Activo total", "1", "ACT", True),
    ("Pasivo corriente", "2", "PAS_C", True),
    ("Obligaciones financieras", "2", "OBF", True),
    ("Pasivo total", "2", "PAS", True),
    ("Patrimonio total", "3", "PAT", True),
    ("Resultado del ejercicio", "3", "RES", True),
    ("Ingresos operacionales", "4", "ING", True),
    ("Otros ingresos", "4", "OING", True),
    ("Costo de ventas y operación", "6", "COS", True),
    ("Gastos de administración", "5", "GA", True),
    ("Otros gastos operacionales", "5", "GOP", True),
    ("Depreciaciones, amortizaciones y provisiones", "5", "DEP", True),
    ("Gastos financieros", "5", "GFIN", True),
    ("Otros gastos no operacionales", "5", "GNO", True),
    ("Impuesto de renta", "5", "IMP", True),
    ("Flujo neto de actividades de operación", "N/A", "FOP", True),
    ("Flujo neto de actividades de inversión", "N/A", "FINV", True),
    ("Flujo neto de actividades de financiación", "N/A", "FFIN", True),
    ("Efectivo al final del periodo (EFE)", "N/A", "EFEF", True),
    ("Nota / revelación", "N/A", "NOTA", False),
    ("Detalle (no agrega)", "N/A", "DET", False),
]
CONC_BY_KEY = {c[2]: c[0] for c in CONCEPTOS}
ESTADOS_FIN = ["Estado de situación financiera", "Estado de resultados",
               "Estado de flujos de efectivo", "Notas a los estados financieros"]
FUENTES = ["Contribuciones de solidaridad (FSRI)", "Transferencias SGP-APSB",
           "Recursos propios del ente territorial", "Otra fuente (detallar en soporte)"]
MARCO_AA = ["Res. CRA 688/2014 (más de 5.000 suscriptores)",
            "Res. CRA 688/2014 mod. Res. CRA 735/2015",
            "Res. CRA 825/2017 (hasta 5.000 suscriptores)",
            "Otra (detallar en acto administrativo)"]
MARCO_ASEO = ["Res. CRA 720/2015 (más de 5.000 suscriptores)",
              "Res. CRA 720/2015 mod. Res. CRA 751/2016",
              "Res. CRA 853/2018 (hasta 5.000 suscriptores)",
              "Otra (detallar en acto administrativo)"]
NATURALEZA = ["Oficial", "Mixta", "Privada", "Empresa Industrial y Comercial del Estado (EICE)",
              "Municipio prestador directo", "Organización autorizada (comunitaria)"]
DEPARTAMENTOS = ["Amazonas", "Antioquia", "Arauca", "Archipiélago de San Andrés", "Atlántico",
                 "Bogotá D.C.", "Bolívar", "Boyacá", "Caldas", "Caquetá", "Casanare", "Cauca",
                 "Cesar", "Chocó", "Córdoba", "Cundinamarca", "Guainía", "Guaviare", "Huila",
                 "La Guajira", "Magdalena", "Meta", "Nariño", "Norte de Santander", "Putumayo",
                 "Quindío", "Risaralda", "Santander", "Sucre", "Tolima", "Valle del Cauca",
                 "Vaupés", "Vichada"]

# Parámetros escalares: nombre, valor, descripción, fuente
ESCALARES = [
    ("P_UMBRAL_GRANDE", 5000, "Umbral de suscriptores para clasificar como prestador grande (más de)",
     "Res. CRA 688/2014, 720/2015 y 825/2017"),
    ("P_TOL_ARIT", 0.01, "Tolerancia relativa para cuadres aritméticos y reconstrucción tarifaria",
     "Criterio CGR – parametrizable"),
    ("P_TOL_EC", 1000, "Tolerancia absoluta ($) para igualdades contables",
     "Criterio CGR – redondeo"),
    ("P_TOL_SUI", 0.005, "Tolerancia relativa valor SUI vs. valor certificado",
     "Criterio CGR – parametrizable"),
    ("P_TOL_CRUCE", 0.10, "Tolerancia relativa para cruces entre módulos",
     "Criterio CGR – parametrizable"),
    ("P_TOL_ING", 0.30, "Tolerancia recaudo presupuestal vs. ingresos contables (causación)",
     "Criterio CGR – parametrizable"),
    ("P_TOL_SUSC", 0.10, "Tolerancia suscriptores M0 vs. M7",
     "Criterio CGR – parametrizable"),
    ("P_EJEC_MAX", 1.0, "Ejecución presupuestal máxima esperada", "Criterio CGR"),
    ("P_EJEC_MIN", 0.5, "Ejecución presupuestal mínima esperada (vigencias cerradas)", "Criterio CGR"),
    ("P_VIG_PARCIAL", 2026, "Primera vigencia en curso (no se evalúa ejecución mínima)",
     "Criterio CGR"),
    ("P_IPUF_MAX", 6, "Estándar IPUF (m³/suscriptor/mes)", "Res. CRA 688/2014"),
    ("P_IRCA_MAX", 0.05, "IRCA máximo sin riesgo", "Decreto 1575/2007; Res. MinSalud 2115/2007"),
    ("P_CONT_MIN", 0.98, "Continuidad mínima del servicio de acueducto (referencial)",
     "Res. CRA 688/2014 – referencial CGR"),
    ("P_PERD_DIF", 0.05, "Diferencia máxima (p.p.) pérdidas reportadas vs. calculadas",
     "Criterio CGR"),
    ("P_TON_MIN", 0.01, "Producción mínima plausible (t/suscriptor/mes)", "Criterio CGR"),
    ("P_TON_MAX", 0.50, "Producción máxima plausible (t/suscriptor/mes)", "Criterio CGR"),
    ("P_FREC_MIN", 2, "Frecuencia mínima de recolección (veces/semana)", "Decreto 1077/2015"),
]

# Estándares de indicadores (M5)
# code, nombre, fórmula, min_g, max_g, min_p, max_p, estándar, interp_ok, interp_nok, hallazgo, fuente
INDICADORES = [
    ("LA", "Liquidez ajustada", "Activo corriente / Pasivo corriente", 1.1, None, 1.1, None, "≥ 1,1",
     "Cubre sus obligaciones de corto plazo.", "Riesgo de iliquidez: el activo corriente no cubre 1,1 veces el pasivo corriente.",
     "H-M5-01", "Res. CRA 315/2005"),
    ("E", "Endeudamiento", "Pasivo total / Activo total", None, 0.70, None, 0.70, "≤ 70 % (referencial)",
     "Nivel de endeudamiento aceptable.", "Alta participación de acreedores en el activo.",
     "H-M5-02", "Res. CRA 315/2005 – referencial CGR"),
    ("RDP", "Relación de endeudamiento (Pasivo / Patrimonio)", "Pasivo total / Patrimonio total",
     0.8, 1.2, 0.8, 1.5, "0,8 – 1,2 grandes / 0,8 – 1,5 pequeños",
     "Estructura de capital dentro de la banda.", "Estructura de capital fuera de la banda regulatoria.",
     "H-M5-03", "Res. CRA 315/2005"),
    ("FC", "Flujos comprometidos", "Pasivo total / EBITDA anualizado (EBITDA × 365 / días del periodo)", 0, 3.0, 0, 3.0, "0 – 3,0 veces (referencial)",
     "Capacidad de generación para atender el pasivo.", "El EBITDA no es suficiente frente al pasivo (o es negativo).",
     "H-M5-04", "Res. CRA 315/2005 – referencial CGR"),
    ("CG", "Cubrimiento de costos y gastos", "Ingresos operacionales / (Costo + G. adm. + Otros g. oper. + Depreciaciones)",
     1.0, None, 1.0, None, "≥ 1", "Los ingresos cubren costos y gastos (suficiencia financiera).",
     "Insuficiencia financiera: ingresos no cubren costos y gastos (Ley 142 art. 87.4).",
     "H-M5-05", "Ley 142/1994 art. 87; Res. CRA 315/2005"),
    ("ISP", "Índice de solvencia patrimonial", "Activo total / Pasivo total", 1.0, None, 1.0, None, "≥ 1",
     "El activo respalda el pasivo.", "Patrimonio negativo o insuficiente: el activo no cubre el pasivo.",
     "H-M5-06", "Res. CRA 315/2005"),
    ("RC", "Rotación de cartera (días)", "Cuentas por cobrar servicios × días del periodo / Ingresos operacionales",
     None, 60, None, 60, "≤ 60 días (referencial)", "Recaudo oportuno de la facturación.",
     "Cartera con rotación lenta: riesgo de recaudo (Ley 142 art. 130).", "H-M5-07", "Referencial CGR"),
    ("MB", "Margen bruto", "(Ingresos operacionales − Costo) / Ingresos operacionales", 0, None, 0, None, "≥ 0 %",
     "Margen bruto positivo.", "El costo de prestación supera los ingresos.", "H-M5-08", "Referencial CGR"),
    ("MO", "Margen operacional", "(Ingresos oper. − Costo − G. adm. − Otros g. oper. − Depreciaciones) / Ingresos oper.",
     0, None, 0, None, "≥ 0 %", "Resultado operacional positivo.", "Pérdida operacional.", "H-M5-09", "Referencial CGR"),
    ("MN", "Margen neto", "Resultado calculado / (Ingresos operacionales + Otros ingresos)", 0, None, 0, None, "≥ 0 %",
     "Resultado neto positivo.", "Pérdida neta del ejercicio.", "H-M5-10", "Referencial CGR"),
    ("EBITDA", "EBITDA ($)", "Ingresos oper. − Costo − G. adm. − Otros g. oper.", 0, None, 0, None, "> 0",
     "Generación operativa de caja positiva.", "EBITDA negativo: no hay generación operativa de caja.",
     "H-M5-11", "Referencial CGR"),
    ("ME", "Margen EBITDA", "EBITDA / Ingresos operacionales", 0, None, 0, None, "≥ 0 %",
     "Margen EBITDA positivo.", "Margen EBITDA negativo.", "H-M5-12", "Referencial CGR"),
]

M6_LIMITES = ["CCS", "CLUS", "CBLS", "CRT", "CDF", "CTL", "VBA"]

# ---------------------------------------------------------------------------
# CATÁLOGO DE REGLAS Y HALLAZGOS
# code, módulo, tipo, descripción, lógica, norma, severidad, acción
# ---------------------------------------------------------------------------
N_CONST = "Constitución Política arts. 267, 365 y 367"
CATALOGO = [
    ("H-M0-01", "M0", "Completitud", "Campo obligatorio de identificación sin diligenciar",
     "Columna E = \"OBLIGATORIO\" en M0", "Ley 142/1994 art. 53; Ley 1474/2011; Res. SSPD 20261000382725/2026", "Alta",
     "Diligenciar todos los campos obligatorios de M0."),
    ("H-M0-02", "M0", "Aritmética", "Dígito de verificación (DV) no corresponde al NIT",
     "DV declarado ≠ DV calculado con el algoritmo módulo 11 de la DIAN", "Estatuto Tributario art. 555-1 (RUT); Ley 1474/2011", "Alta",
     "Verificar NIT y DV contra el RUT."),
    ("H-M0-03", "M0", "Regulatoria", "Clasificación CRA incoherente con el número de suscriptores",
     "Declarada ≠ (MAX suscriptores > P_UMBRAL_GRANDE → Grande; si no → Pequeño)",
     "Res. CRA 688/2014; Res. CRA 825/2017; Res. CRA 720/2015", "Media",
     "Revisar la clasificación y el marco tarifario aplicable."),
    ("H-M0-04", "M0", "Consistencia", "Servicio declarado como no prestado con suscriptores reportados",
     "Presta = \"No\" y suscriptores > 0", "Ley 142/1994 art. 53; Decreto 1077/2015", "Media",
     "Corregir la declaración de servicios prestados."),
    ("H-M0-05", "M0", "Trazabilidad", "Sin radicado SUI o certificación de soporte",
     "Radicado/certificación vacío", "Ley 1474/2011; Ley 1755/2015", "Baja",
     "Indicar radicado SUI o certificación del representante legal/revisor fiscal."),

    ("H-M1-01", "M1", "Completitud", "Rubro con ejecución pero sin presupuesto inicial",
     "Inicial vacío y algún valor en Adiciones…Pagos", "Ley 142/1994 art. 50; Ley 1474/2011", "Media",
     "Registrar el presupuesto inicial aprobado."),
    ("H-M1-02", "M1", "Aritmética", "Presupuesto definitivo negativo",
     "Definitivo = Inicial + Adiciones − Reducciones < 0", "Ley 142/1994 art. 50; Ley 610/2000", "Alta",
     "Revisar actos de modificación presupuestal."),
    ("H-M1-03", "M1", "Aritmética", "Cadena de ejecución incumplida (Pagos ≤ Obligaciones ≤ Compromisos ≤ Definitivo)",
     "Gastos: Pagos > Obligaciones, Obligaciones > Compromisos o Compromisos > Definitivo",
     "Ley 610/2000 art. 6; Ley 1474/2011", "Alta",
     "Explicar y soportar la ejecución; posible gestión fiscal antieconómica."),
    ("H-M1-04", "M1", "Consistencia", "Ejecución presupuestal superior al 100 %",
     "Ejecución % > P_EJEC_MAX (gastos: compromisos/definitivo; ingresos: recaudo/definitivo)",
     "Ley 142/1994 art. 50; Ley 610/2000", "Media", "Soportar la sobre-ejecución con actos de adición."),
    ("H-M1-05", "M1", "Consistencia", "Ejecución presupuestal inferior al 50 % (vigencia cerrada)",
     "Ejecución % < P_EJEC_MIN y vigencia < P_VIG_PARCIAL", "Ley 1474/2011 (planeación)", "Baja",
     "Justificar la baja ejecución."),
    ("H-M1-06", "M1", "Trazabilidad", "Rubro sin acto administrativo de soporte",
     "Valores registrados y acto administrativo vacío", "Ley 1474/2011; Ley 1755/2015", "Baja",
     "Indicar el acto que aprobó/modificó el presupuesto."),
    ("H-M1-07", "M1", "Aritmética", "Desequilibrio presupuestal: ingresos definitivos ≠ gastos definitivos",
     "|Σ ingresos def. − Σ gastos def.| > P_TOL_ARIT", "Ley 142/1994 art. 50; principio de equilibrio presupuestal", "Media",
     "Conciliar el presupuesto de ingresos y gastos por servicio."),

    ("H-M2-01", "M2", "Regulatoria", "Cargo fijo adoptado ≠ CMA del estudio de costos",
     "|Cargo fijo − CMA| > P_TOL_ARIT", "Res. CRA 688/2014; Res. CRA 825/2017; Ley 142/1994 art. 90", "Alta",
     "Ajustar el cargo fijo al costo medio de administración."),
    ("H-M2-02", "M2", "Regulatoria", "Cargo por consumo adoptado ≠ CMO + CMI + CMT",
     "|Cargo consumo − (CMO+CMI+CMT)| > P_TOL_ARIT", "Res. CRA 688/2014; Res. CRA 825/2017; Ley 142/1994 art. 90", "Alta",
     "Ajustar el cargo por consumo a los costos de referencia."),
    ("H-M2-03", "M2", "Trazabilidad", "Costos de referencia sin acto administrativo, fecha o marco tarifario",
     "Valores registrados y acto/fecha/marco vacíos", "Ley 142/1994 arts. 87 y 125; Res. CRA 943/2021", "Media",
     "Indicar el acto de adopción tarifaria y su fecha."),
    ("H-M2-04", "M2", "Aritmética", "Tarifa final facturada ≠ tarifa reconstruida",
     "|Tarifa final − (CF aplicado + CC aplicado × consumo ref.)| > P_TOL_ARIT", "Ley 142/1994 art. 90; Res. CRA 943/2021", "Alta",
     "Revisar la liquidación de la factura."),
    ("H-M2-05", "M2", "Regulatoria", "Subsidio superior al tope legal del estrato",
     "Factor < 0 y |factor| > tope (E1 70 %, E2 40 %, E3 15 %)", "Ley 142/1994 art. 99.6; Ley 1450/2011 art. 125", "Alta",
     "Ajustar los factores de subsidio a los topes legales."),
    ("H-M2-06", "M2", "Regulatoria", "Subsidio otorgado a estrato 5, 6, comercial o industrial",
     "Factor < 0 en segmento contribuyente", "Ley 142/1994 arts. 89 y 99", "Alta",
     "Eliminar el subsidio a usuarios no beneficiarios."),
    ("H-M2-07", "M2", "Regulatoria", "Factor de contribución inferior al mínimo",
     "Segmento contribuyente con factor < mínimo parametrizado", "Ley 142/1994 art. 89; Decreto 1077/2015", "Media",
     "Verificar el acuerdo municipal de factores de aporte solidario."),
    ("H-M2-08", "M2", "Regulatoria", "Factor distinto de cero en estrato 4, oficial o especial",
     "Segmento neutro con |factor| > P_TOL_ARIT", "Ley 142/1994 arts. 89 y 99; Decreto 1077/2015", "Media",
     "Aplicar tarifa plena (costo de referencia)."),
    ("H-M2-09", "M2", "Consistencia", "Tarifa aplicada ≠ tarifa adoptada × (1 + factor)",
     "|Cargo aplicado − Cargo pleno × (1+factor)| > P_TOL_ARIT (fijo o consumo)", "Ley 142/1994 arts. 87, 89 y 90", "Alta",
     "Revisar la aplicación del factor de subsidio/contribución."),
    ("H-M2-10", "M2", "Consistencia", "Cargo fijo pleno del segmento ≠ cargo fijo adoptado (M2-2A / M6)",
     "|Cargo fijo pleno − cargo fijo adoptado| > P_TOL_ARIT", "Ley 142/1994 art. 90; Res. CRA 688/2014; Res. CRA 720/2015", "Media",
     "Conciliar la tarifa por segmento con el estudio de costos."),
    ("H-M2-11", "M2", "Completitud", "Tarifa por segmento incompleta o sin acto administrativo",
     "Valores registrados con factor, cargos aplicados, tarifa final o acto vacíos", "Ley 142/1994 art. 87; Ley 1474/2011", "Media",
     "Completar el registro tarifario del segmento."),

    ("H-M3-01", "M3", "Regulatoria", "Subsidio registrado a estrato 5, 6, comercial o industrial",
     "Valor subsidio > 0 en segmento contribuyente", "Ley 142/1994 arts. 89 y 99", "Alta",
     "Reversar el subsidio y reintegrar recursos al FSRI."),
    ("H-M3-02", "M3", "Regulatoria", "Contribución registrada a estratos 1, 2 o 3",
     "Valor contribución > 0 en segmento subsidiable", "Ley 142/1994 art. 89", "Alta",
     "Corregir la facturación de usuarios subsidiables."),
    ("H-M3-03", "M3", "Completitud", "Subsidio/contribución sin suscriptores asociados",
     "Valor > 0 y suscriptores vacío o cero", "Ley 142/1994 art. 99; Decreto 1077/2015", "Media",
     "Reportar suscriptores beneficiarios/aportantes."),
    ("H-M3-04", "M3", "Trazabilidad", "Subsidio sin fuente del recurso",
     "Valor subsidio > 0 y fuente vacía", "Ley 142/1994 art. 89; Decreto 1077/2015; Ley 1474/2011", "Media",
     "Identificar la fuente que financia el subsidio."),

    ("H-M4-01", "M4", "Consistencia", "Diferencia entre valor reportado al SUI y valor certificado",
     "|Certificado − SUI| > P_TOL_SUI", "Ley 142/1994 art. 53; Res. SSPD 20261000382725/2026 (XBRL)", "Media",
     "Conciliar el reporte SUI con los estados certificados."),
    ("H-M4-02", "M4", "Consistencia", "Concepto clave incoherente con la clase del código contable",
     "Primer dígito del código ≠ clase esperada del concepto", "Res. SSPD 1416 y 1417/1997 (SUCG)", "Media",
     "Revisar la homologación de cuentas."),
    ("H-M4-03", "M4", "Completitud", "Registro contable incompleto",
     "Fila con datos y servicio, periodo, estado, código, concepto o valor vacíos", "Res. SSPD 20261000382725/2026", "Media",
     "Completar el registro."),
    ("H-M4-04", "M4", "Aritmética", "Ecuación contable: Activo ≠ Pasivo + Patrimonio",
     "|Activo − Pasivo − Patrimonio| > MAX(P_TOL_EC; P_TOL_ARIT×Activo)", "Res. SSPD 1416/1997 (SUCG); Marco normativo CGN", "Alta",
     "Corregir el estado de situación financiera."),
    ("H-M4-05", "M4", "Consistencia", "Separación contable: Σ servicios ≠ Consolidado",
     "Activo total o ingresos operacionales de Acueducto+Alcantarillado+Aseo ≠ Consolidado",
     "Ley 142/1994 art. 18; Res. SSPD 1416 y 1417/1997 (SUCG)", "Alta",
     "Aplicar la contabilidad separada por servicio."),
    ("H-M4-06", "M4", "Aritmética", "Resultado del ejercicio reportado ≠ resultado calculado",
     "|Resultado − (Ingresos − Costos − Gastos − Impuesto)| > MAX(P_TOL_EC; P_TOL_ARIT×Resultado)",
     "Res. SSPD 1416/1997 (SUCG)", "Media", "Conciliar el estado de resultados."),
    ("H-M4-07", "M4", "Consistencia", "Efectivo del balance ≠ efectivo final del flujo de efectivo",
     "|Efectivo BG − Efectivo final EFE| > P_TOL_EC", "Marco normativo CGN; Res. SSPD 1416/1997", "Media",
     "Conciliar el estado de flujos de efectivo."),
    ("H-M4-08", "M4", "Trazabilidad", "Cuenta sin radicado SUI o soporte",
     "Fila con datos y radicado vacío", "Res. SSPD 20261000382725/2026; Ley 1474/2011", "Baja",
     "Indicar radicado SUI o certificación."),
]
for ind in INDICADORES:
    sev = {"LA": "Media", "E": "Baja", "RDP": "Media", "FC": "Media", "CG": "Alta", "ISP": "Alta", "RC": "Baja",
           "MB": "Baja", "MO": "Media", "MN": "Baja", "EBITDA": "Media", "ME": "Baja"}[ind[0]]
    CATALOGO.append((ind[10], "M5", "Regulatoria", f"{ind[1]} fuera del estándar ({ind[7]})",
                     f"{ind[2]}", ind[11] + "; Ley 142/1994 art. 87.4", sev,
                     "Analizar la causa y presentar plan de mejoramiento."))
CATALOGO += [
    ("H-M6-01", "M6", "Aritmética", "CFT ≠ CCS + CLUS + CBLS", "|CFT − (CCS+CLUS+CBLS)| > P_TOL_ARIT",
     "Res. CRA 720/2015 y modificatorias", "Alta", "Recalcular el costo fijo total."),
    ("H-M6-02", "M6", "Aritmética", "CVNA ≠ CRT + CDF + CTL", "|CVNA − (CRT+CDF+CTL)| > P_TOL_ARIT",
     "Res. CRA 720/2015 y modificatorias", "Alta", "Recalcular el costo variable no aprovechable."),
    ("H-M6-03", "M6", "Aritmética", "Tarifa final ≠ CFT + CVNA + CVA", "|Tarifa − (CFT+CVNA+CVA)| > P_TOL_ARIT",
     "Res. CRA 720/2015; Ley 142/1994 art. 90", "Alta", "Revisar la tarifa adoptada."),
    ("H-M6-04", "M6", "Consistencia", "Producción de residuos por suscriptor fuera de rango",
     "t/(suscriptores×12) fuera de [P_TON_MIN; P_TON_MAX]", "Res. CRA 720/2015", "Media",
     "Verificar toneladas y suscriptores reportados."),
    ("H-M6-05", "M6", "Regulatoria", "Frecuencia de recolección inferior a la mínima",
     "Frecuencia < P_FREC_MIN", "Decreto 1077/2015 (servicio público de aseo)", "Media",
     "Ajustar la frecuencia de recolección."),
    ("H-M6-06", "M6", "Regulatoria", "Componente tarifario fuera de los límites parametrizados",
     "Componente < mínimo o > máximo (hoja PARAMETROS; vacío = no evalúa)", "Res. CRA 720/2015; Res. CRA 751/2016", "Alta",
     "Justificar el componente frente al techo regulatorio."),
    ("H-M6-07", "M6", "Trazabilidad", "Tarifa de aseo sin acto administrativo o marco tarifario",
     "Valores registrados y acto/fecha/marco vacíos", "Ley 142/1994 art. 87; Res. CRA 720/2015", "Media",
     "Indicar el acto de adopción."),
    ("H-M6-08", "M6", "Consistencia", "Incoherencia entre toneladas aprovechadas y CVA/VBA",
     "(Aprovechadas > 0 y CVA = 0) o (CVA > 0 y aprovechadas = 0)", "Res. CRA 720/2015; Decreto 1077/2015", "Baja",
     "Revisar la remuneración de la actividad de aprovechamiento."),

    ("H-M7-01", "M7", "Aritmética", "m³ facturados mayores que m³ producidos",
     "Acueducto: m³ facturados > m³ producidos", "Res. CRA 688/2014", "Alta", "Revisar macro y micromedición."),
    ("H-M7-02", "M7", "Consistencia", "Suscriptores activos mayores que facturados",
     "Activos > Facturados", "Ley 142/1994 art. 146", "Media", "Conciliar el catastro de usuarios."),
    ("H-M7-03", "M7", "Regulatoria", "IPUF superior al estándar", "IPUF calculado > P_IPUF_MAX",
     "Res. CRA 688/2014", "Media", "Presentar plan de reducción de pérdidas."),
    ("H-M7-04", "M7", "Consistencia", "Pérdidas reportadas ≠ pérdidas calculadas",
     "|IANC reportado − (1 − facturado/producido)| > P_PERD_DIF", "Res. CRA 688/2014", "Media",
     "Conciliar el balance hídrico."),
    ("H-M7-05", "M7", "Regulatoria", "IRCA con riesgo (superior al máximo)", "IRCA > P_IRCA_MAX",
     "Decreto 1575/2007; Res. MinSalud 2115/2007; Ley 142/1994 art. 136", "Alta",
     "Informar a la autoridad sanitaria y adoptar acciones correctivas."),
    ("H-M7-06", "M7", "Regulatoria", "Continuidad inferior al estándar", "Continuidad < P_CONT_MIN",
     "Res. CRA 688/2014; Ley 142/1994 art. 136", "Media", "Presentar plan de mejora de continuidad."),
    ("H-M7-07", "M7", "Completitud", "Datos operativos incompletos para el servicio",
     "Fila con datos y campos obligatorios del servicio vacíos", "Res. SSPD 20261000382725/2026; Ley 142/1994 art. 53", "Media",
     "Completar los datos operativos."),
    ("H-M7-08", "M7", "Consistencia", "IPUF reportado ≠ IPUF calculado", "|IPUF reportado − calculado| > P_TOL_CRUCE × calculado",
     "Res. CRA 688/2014", "Baja", "Revisar el cálculo del IPUF."),

    ("H-X-01", "Cruces", "Consistencia", "Contribuciones M3 ≠ recaudo de contribuciones en M1",
     "|Σ contribuciones M3 − recaudo rubro Contribuciones M1| > P_TOL_CRUCE", "Ley 142/1994 art. 89; Decreto 1077/2015", "Media",
     "Conciliar facturación de aportes solidarios y presupuesto."),
    ("H-X-02", "Cruces", "Consistencia", "Déficit de subsidios sin cobertura de transferencias",
     "Σ subsidios − Σ contribuciones (M3) > recaudo rubro Subsidios M1 × (1 + P_TOL_CRUCE)",
     "Ley 142/1994 arts. 89 y 99; Decreto 1077/2015; Decreto 229/2002", "Alta",
     "Soportar el giro del FSRI o del SGP-APSB que cubre el déficit."),
    ("H-X-03", "Cruces", "Consistencia", "Recaudo de ingresos tarifarios (M1) vs. ingresos operacionales (M4)",
     "|Recaudo − Ingresos oper. DIC| > P_TOL_ING × Ingresos oper.", "Ley 142/1994 art. 50; Res. SSPD 1416/1997", "Baja",
     "Explicar la diferencia (cartera, causación)."),
    ("H-X-04", "Cruces", "Consistencia", "Toneladas dispuestas M7 ≠ M6", "|M7 − M6| > P_TOL_ARIT",
     "Res. CRA 720/2015", "Media", "Conciliar toneladas dispuestas."),
    ("H-X-05", "Cruces", "Consistencia", "Suscriptores de aseo M7 ≠ M6", "|M7 − M6| > P_TOL_ARIT",
     "Res. CRA 720/2015", "Media", "Conciliar suscriptores de aseo."),
    ("H-X-06", "Cruces", "Consistencia", "Suscriptores M0 ≠ suscriptores facturados M7 (año de corte)",
     "|M0 − M7| > P_TOL_SUSC × M7", "Ley 142/1994 art. 53", "Media", "Conciliar el catastro de suscriptores."),
    ("H-C-01", "Completitud", "Completitud", "Servicio prestado sin información en el módulo/vigencia",
     "Presta = Sí, vigencia ≤ año de corte y 0 registros", "Ley 142/1994 art. 53; Ley 1474/2011; " + N_CONST, "Alta",
     "Diligenciar la información faltante."),
    ("H-C-02", "Completitud", "Completitud", "Corte intermedio 2026 (marzo/junio) sin estados financieros",
     "Periodo 2026-MAR / 2026-JUN ≤ fecha de corte y 0 registros en M4", "Res. SSPD 20261000382725/2026", "Media",
     "Cargar los estados financieros intermedios."),
]
SEV = {c[0]: c[6] for c in CATALOGO}
CAT = {c[0]: c for c in CATALOGO}

# ---------------------------------------------------------------------------
# ESTILOS
# ---------------------------------------------------------------------------
FN = "Arial Narrow"

# Paleta institucional (verde CGR). Cambiar aquí para ajustar el tono exacto del manual de identidad.
VERDE_OSC = "003D2B"     # banda de título
VERDE_INST = "00573F"    # verde institucional: encabezados y títulos de sección
VERDE_MED = "2E7D5B"     # pestañas de captura y acentos
VERDE_CLARO = "E3F1EA"   # etiquetas pre-impresas
DORADO = "C9A227"        # línea de acento bajo el título


def font(size=10, bold=False, color="000000", italic=False):
    return Font(name=FN, size=size, bold=bold, color=color, italic=italic)


THIN = Side(style="thin", color="B4C7BC")
MED = Side(style="medium", color="BF9000")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_IN = Border(left=MED, right=MED, top=MED, bottom=MED)
FILL_IN = PatternFill("solid", fgColor="FFF9C4")      # amarillo claro: diligenciable
FILL_CALC = PatternFill("solid", fgColor="F2F2F2")    # gris: calculado
FILL_LBL = PatternFill("solid", fgColor=VERDE_CLARO)  # verde claro: etiqueta pre-impresa
FILL_HDR = PatternFill("solid", fgColor=VERDE_INST)     # encabezado
FILL_HDR_IN = PatternFill("solid", fgColor="7F6000")  # encabezado de columna diligenciable
FILL_HDR_CHK = PatternFill("solid", fgColor="595959")  # encabezado de regla
FILL_NA = PatternFill("solid", fgColor="BFBFBF")
FILL_TITLE = PatternFill("solid", fgColor=VERDE_OSC)
FILL_WARN = PatternFill("solid", fgColor="C00000")
LOCK = Protection(locked=True, hidden=False)
UNLOCK = Protection(locked=False, hidden=False)
WRAP = Alignment(wrap_text=True, vertical="center")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

FMT_MON = '#,##0;(#,##0);"-"'
FMT_DEC = '#,##0.00;(#,##0.00);"-"'
FMT_PCT = '0.0%;(0.0%);"-"'
FMT_RAT = '0.00;(0.00);"-"'
FMT_INT = '#,##0;(#,##0);"-"'
FMT_DATE = 'dd/mm/yyyy'
FMT_YEAR = '0'

SEM_COLORS = {
    "ROJO": ("C00000", "FFFFFF"), "AMARILLO": ("FFC000", "000000"), "VERDE": ("00B050", "FFFFFF"),
    "CUMPLE": ("00B050", "FFFFFF"), "NO CUMPLE": ("C00000", "FFFFFF"), "SIN DATOS": ("BFBFBF", "000000"),
    "NO CALCULABLE": ("FFC000", "000000"), "OK": ("C6EFCE", "006100"), "FALTA": ("C00000", "FFFFFF"),
    "ALERTA": ("FFC000", "000000"), "PRESENTA": ("C00000", "FFFFFF"), "NO APLICA": ("D9D9D9", "000000"),
    "NO EXIGIBLE": ("D9D9D9", "000000"), "OBLIGATORIO": ("C00000", "FFFFFF"),
    "RECHAZADO": ("C00000", "FFFFFF"), "CON OBSERVACIONES": ("FFC000", "000000"), "APROBADO": ("00B050", "FFFFFF"),
}


def date_serial(d):
    return (d - date(1899, 12, 30)).days


# ---------------------------------------------------------------------------
# UTILIDADES DE HOJA
# ---------------------------------------------------------------------------
class Ctx:
    def __init__(self, wb, example):
        self.wb = wb
        self.example = example
        self.reg = {}          # registro de posiciones para el ejemplo y las referencias cruzadas
        self.src = {}          # código de hallazgo -> fuente de conteo


def name(wb, nm, ref):
    wb.defined_names[nm] = DefinedName(nm, attr_text=ref)


def set_widths(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w


def title_block(ctx, ws, title, subtitle, ncols):
    last = CL(ncols)
    ws.merge_cells(f"A1:{last}1")
    c = ws["A1"]
    c.value = f"CONTRALORÍA GENERAL DE LA REPÚBLICA · PREVALIDADOR AAA · {title}"
    c.font = font(15, True, "FFFFFF")
    c.fill = FILL_TITLE
    c.alignment = Alignment(vertical="center", indent=1)
    c.border = Border(bottom=Side(style="thick", color=DORADO))
    for j in range(1, ncols + 1):
        ws.cell(row=1, column=j).border = Border(bottom=Side(style="thick", color=DORADO))
    ws.row_dimensions[1].height = 34
    ws.merge_cells(f"A2:{last}2")
    c = ws["A2"]
    if ctx.example:
        c.value = ("EJEMPLO CON DATOS FICTICIOS – NO CORRESPONDE A NINGÚN PRESTADOR REAL – "
                   "USO EXCLUSIVO DE CAPACITACIÓN. " + subtitle)
        c.font = font(9, True, "FFFFFF")
        c.fill = FILL_WARN
    else:
        c.value = subtitle
        c.font = font(10, False, VERDE_INST, italic=True)
    c.alignment = WRAP
    ws.row_dimensions[2].height = 30
    ws.merge_cells(f"A3:{last}3")
    c = ws["A3"]
    c.value = ("Convenciones: AMARILLO = casilla diligenciable · VERDE CLARO = etiqueta pre-impresa (bloqueada) · "
               "GRIS = cálculo automático (bloqueado) · columnas H-xx = reglas de prevalidación (muestran el código "
               "de hallazgo cuando la regla se incumple) · Semáforo: ROJO severidad Alta, AMARILLO Media/Baja, VERDE sin hallazgos.")
    c.font = font(9, False, "3A4A42", italic=True)
    c.alignment = WRAP
    ws.row_dimensions[3].height = 26


def protect(ws, autofilter=False):
    p = ws.protection
    p.sheet = True
    p.password = PASSWORD
    p.selectLockedCells = False
    p.selectUnlockedCells = False
    p.formatColumns = False   # se permite ajustar el ancho de columnas
    p.formatRows = False      # se permite ajustar el alto de filas
    p.formatCells = True
    p.insertColumns = True
    p.insertRows = True
    p.deleteColumns = True
    p.deleteRows = True
    p.insertHyperlinks = True
    p.sort = True
    p.autoFilter = not autofilter
    p.objects = True
    p.scenarios = True


def add_dv(ws, sqref, spec, prompt_title, prompt):
    kind = spec[0]
    err = "Valor no permitido. "
    if kind == "list":
        dv = DataValidation(type="list", formula1=spec[1], allow_blank=True)
        err += "Seleccione un valor de la lista desplegable."
    elif kind == "dec":
        dv = DataValidation(type="decimal", operator="between", formula1=str(spec[1]), formula2=str(spec[2]),
                            allow_blank=True)
        err += f"Debe ser un número entre {spec[1]:,} y {spec[2]:,}.".replace(",", ".")
    elif kind == "whole":
        dv = DataValidation(type="whole", operator="between", formula1=str(spec[1]), formula2=str(spec[2]),
                            allow_blank=True)
        err += f"Debe ser un número entero entre {spec[1]:,} y {spec[2]:,}.".replace(",", ".")
    elif kind == "len":
        dv = DataValidation(type="textLength", operator="between", formula1=str(spec[1]), formula2=str(spec[2]),
                            allow_blank=True)
        err += f"Texto de {spec[1]} a {spec[2]} caracteres."
    elif kind == "date":
        dv = DataValidation(type="date", operator="between", formula1=str(date_serial(spec[1])),
                            formula2=str(date_serial(spec[2])), allow_blank=True)
        err += f"Fecha entre {spec[1]:%d/%m/%Y} y {spec[2]:%d/%m/%Y} (dd/mm/aaaa)."
    elif kind == "custom":
        dv = DataValidation(type="custom", formula1=spec[1], allow_blank=True)
        err += spec[2]
    else:
        raise ValueError(kind)
    dv.error = err[:255]
    dv.errorTitle = "Prevalidador CGR"
    dv.errorStyle = "stop"
    dv.showErrorMessage = True
    dv.promptTitle = prompt_title[:32]
    dv.prompt = prompt[:255]
    dv.showInputMessage = True
    ws.add_data_validation(dv)
    dv.add(sqref)
    return dv


def style_input(cell, fmt=None):
    cell.fill = FILL_IN
    cell.border = BORDER_IN
    cell.protection = UNLOCK
    cell.font = font(10, color="000000")
    cell.alignment = Alignment(vertical="center")
    if fmt:
        cell.number_format = fmt


def style_calc(cell, fmt=None, bold=False):
    cell.fill = FILL_CALC
    cell.border = BORDER
    cell.protection = LOCK
    cell.font = font(9, bold)
    cell.alignment = Alignment(vertical="center")
    if fmt:
        cell.number_format = fmt


def style_label(cell, fmt=None):
    cell.fill = FILL_LBL
    cell.border = BORDER
    cell.protection = LOCK
    cell.font = font(10)
    cell.alignment = Alignment(vertical="center")
    if fmt:
        cell.number_format = fmt


def style_na(cell):
    cell.value = "N/A"
    cell.fill = FILL_NA
    cell.border = BORDER
    cell.protection = LOCK
    cell.font = font(8, color="595959")
    cell.alignment = CENTER


def sem_cf(ws, rng):
    for k, (bg, fg) in SEM_COLORS.items():
        ws.conditional_formatting.add(
            rng, CellIsRule(operator="equal", formula=[f'"{k}"'],
                            fill=PatternFill("solid", fgColor=bg), font=Font(name=FN, color=fg, bold=True)))


def chk_cf(ws, rng, first):
    ws.conditional_formatting.add(
        rng, FormulaRule(formula=[f'LEN({first})>0'], fill=PatternFill("solid", fgColor="F4B6B6"),
                         font=Font(name=FN, color="9C0006", bold=True)))


def build_table(ctx, ws, hdr_row, first_row, n_rows, cols, row_info=None, start_col=1):
    """Construye una tabla de captura/cálculo.

    cols: lista de dicts con claves:
      key, header, width, kind ('num','label','input','calc','check','sem'),
      fmt, dv (spec), note (comentario de encabezado), f (lambda r, c, i -> fórmula),
      v (lambda i -> valor etiqueta), na (lambda i -> bool, sólo inputs), code (para checks)
    """
    c = {}
    for j, col in enumerate(cols):
        c[col["key"]] = CL(start_col + j)
    last_row = first_row + n_rows - 1
    for j, col in enumerate(cols):
        L = c[col["key"]]
        hc = ws[f"{L}{hdr_row}"]
        hc.value = col["header"]
        kind = col["kind"]
        hc.fill = {"input": FILL_HDR_IN, "check": FILL_HDR_CHK}.get(kind, FILL_HDR)
        hc.font = font(9, True, "FFFFFF")
        hc.alignment = CENTER
        hc.border = BORDER
        hc.protection = LOCK
        if col.get("note"):
            cm = Comment(col["note"], "CGR – Prevalidador")
            cm.width, cm.height = 320, 160
            hc.comment = cm
        ws.column_dimensions[L].width = col.get("width", 12)
        input_cells = []
        for i in range(n_rows):
            r = first_row + i
            cell = ws[f"{L}{r}"]
            if kind == "num":
                cell.value = i + 1
                style_calc(cell, "0")
                cell.alignment = CENTER
            elif kind == "label":
                cell.value = col["v"](i)
                style_label(cell, col.get("fmt"))
            elif kind == "input":
                if col.get("na") and col["na"](i):
                    style_na(cell)
                else:
                    style_input(cell, col.get("fmt"))
                    input_cells.append(f"{L}{r}")
            elif kind in ("calc", "check", "sem"):
                cell.value = col["f"](r, c, i)
                style_calc(cell, col.get("fmt"), bold=(kind == "sem"))
                if kind in ("check", "sem"):
                    cell.alignment = CENTER
        if kind == "input" and col.get("dv") and input_cells:
            sq = " ".join(merge_ranges(input_cells))
            add_dv(ws, sq, col["dv"], col.get("pt", col["header"]), col.get("prompt", col.get("note", "")))
        if kind == "check":
            chk_cf(ws, f"{L}{first_row}:{L}{last_row}", f"{L}{first_row}")
        if kind == "sem":
            sem_cf(ws, f"{L}{first_row}:{L}{last_row}")
    ws.row_dimensions[hdr_row].height = 54
    return c


def merge_ranges(cells):
    """Agrupa celdas consecutivas de una misma columna en rangos."""
    out = []
    cur = None
    for a in cells:
        col = "".join(ch for ch in a if ch.isalpha())
        row = int("".join(ch for ch in a if ch.isdigit()))
        if cur and cur[0] == col and row == cur[2] + 1:
            cur[2] = row
        else:
            if cur:
                out.append(f"{cur[0]}{cur[1]}:{cur[0]}{cur[2]}" if cur[1] != cur[2] else f"{cur[0]}{cur[1]}")
            cur = [col, row, row]
    if cur:
        out.append(f"{cur[0]}{cur[1]}:{cur[0]}{cur[2]}" if cur[1] != cur[2] else f"{cur[0]}{cur[1]}")
    return out


def sem_formula(r, c, empty_expr, checks):
    alta = [f'{c[k]}{r}<>""' for k, code in checks if SEV[code] == "Alta"]
    otras = [f'{c[k]}{r}<>""' for k, code in checks if SEV[code] != "Alta"]
    f = f'=IF({empty_expr},"",'
    n = 1
    if alta:
        f += f'IF(OR({",".join(alta)}),"ROJO",'
        n += 1
    if otras:
        f += f'IF(OR({",".join(otras)}),"AMARILLO",'
        n += 1
    return f + '"VERDE"' + ")" * n


def check_col(key, code, header, f, width=9):
    return {"key": key, "header": f"{code}\n{header}", "kind": "check", "code": code, "width": width,
            "f": f, "note": f"{code} – {CAT[code][3]}\nLógica: {CAT[code][4]}\nNorma: {CAT[code][5]}\n"
                            f"Severidad: {CAT[code][6]}"}


def rel_diff(a, b, tol="P_TOL_ARIT"):
    """Condición de diferencia relativa |a-b| > tol*MAX(|b|,1)."""
    return f"ABS(({a})-({b}))>{tol}*MAX(ABS({b}),1)"


# ---------------------------------------------------------------------------
# HOJA PARAMETROS (oculta)
# ---------------------------------------------------------------------------
def build_parametros(ctx):
    wb = ctx.wb
    ws = wb.create_sheet("PARAMETROS")
    ws.sheet_properties.tabColor = "808080"

    def put_list(col, header, values, nm, extra=None):
        ws[f"{col}1"] = header
        ws[f"{col}1"].font = font(9, True, "FFFFFF")
        ws[f"{col}1"].fill = FILL_HDR
        for i, v in enumerate(values):
            ws[f"{col}{i + 2}"] = v
            ws[f"{col}{i + 2}"].font = font(9)
        ref = f"PARAMETROS!${col}$2:${col}${len(values) + 1}"
        name(wb, nm, ref)
        ws.column_dimensions[col].width = 30
        return ref

    put_list("A", "Servicios", SERVICIOS, "L_SERVICIOS")
    put_list("B", "Servicios EEFF", SERV_EEFF, "L_SERV_EEFF")
    put_list("C", "Servicios Acu/Alc", SERV_AA, "L_SERV_AA")
    put_list("D", "Vigencias", VIGENCIAS, "L_VIGENCIAS")
    put_list("E", "Periodos EEFF", [p[0] for p in PERIODOS], "L_PERIODOS")
    put_list("F", "Fecha fin periodo", [p[1] for p in PERIODOS], "P_PER_FIN")
    for i in range(len(PERIODOS)):
        ws[f"F{i + 2}"].number_format = FMT_DATE
    put_list("G", "Días del periodo", [p[2] for p in PERIODOS], "P_PER_DIAS")
    put_list("H", "Segmentos (estrato/uso)", SEG_NAMES, "L_SEGMENTOS")
    put_list("I", "Tipo de segmento", [s[1] for s in SEGMENTOS], "P_SEG_TIPO")
    put_list("J", "Tope de subsidio", [s[2] if s[2] is not None else "" for s in SEGMENTOS], "P_SEG_TOPE")
    put_list("K", "Factor mínimo de contribución", [s[3] if s[3] is not None else "" for s in SEGMENTOS], "P_SEG_CMIN")
    for i in range(len(SEGMENTOS)):
        for col in "JK":
            ws[f"{col}{i + 2}"].number_format = "0%"
    put_list("L", "Rubros presupuestales", [r[0] for r in RUBROS], "L_RUBROS")
    put_list("M", "Tipo de rubro", [r[1] for r in RUBROS], "P_RUB_TIPO")
    put_list("N", "Conceptos clave EEFF", [k[0] for k in CONCEPTOS], "L_CONCEPTOS")
    put_list("O", "Clase esperada (1er dígito)", [k[1] for k in CONCEPTOS], "P_CONC_CLASE")
    put_list("P", "Clasificación CRA", ["Grande", "Pequeño"], "L_CLASIF")
    put_list("Q", "Sí/No", ["Sí", "No"], "L_SINO")
    put_list("R", "Naturaleza jurídica", NATURALEZA, "L_NATURALEZA")
    put_list("S", "Departamentos", DEPARTAMENTOS, "L_DEPTOS")
    put_list("T", "Estados financieros", ESTADOS_FIN, "L_EF")
    put_list("U", "Fuente del recurso", FUENTES, "L_FUENTES")
    put_list("V", "Marco tarifario Acu/Alc", MARCO_AA, "L_MARCO_AA")
    put_list("W", "Marco tarifario Aseo", MARCO_ASEO, "L_MARCO_ASEO")
    ws["J14"] = ("Topes de subsidio: Ley 142/1994 art. 99.6 y Ley 1450/2011 art. 125. Factores mínimos de "
                 "contribución: Ley 142/1994 art. 89 y Decreto 1077/2015 – VERIFICAR contra el acuerdo municipal vigente.")
    ws["J14"].font = font(8, italic=True)

    # escalares
    ws["Y1"], ws["Z1"], ws["AA1"], ws["AB1"] = "Parámetro", "Valor", "Descripción", "Fuente"
    for col in ("Y", "Z", "AA", "AB"):
        ws[f"{col}1"].font = font(9, True, "FFFFFF")
        ws[f"{col}1"].fill = FILL_HDR
    for i, (nm, val, desc, src) in enumerate(ESCALARES):
        r = i + 2
        ws[f"Y{r}"], ws[f"Z{r}"], ws[f"AA{r}"], ws[f"AB{r}"] = nm, val, desc, src
        if isinstance(val, float) and val < 1.5 and nm not in ("P_TON_MIN", "P_TON_MAX"):
            ws[f"Z{r}"].number_format = "0.0%"
        name(wb, nm, f"PARAMETROS!$Z${r}")
    set_widths(ws, {"Y": 18, "Z": 10, "AA": 60, "AB": 40})

    # estándares de indicadores
    hdr = ["Código", "Indicador", "Fórmula", "Mín. grandes", "Máx. grandes", "Mín. pequeños", "Máx. pequeños",
           "Estándar", "Interpretación si cumple", "Interpretación si no cumple", "Hallazgo", "Fuente"]
    base = CI("AD")
    for j, h in enumerate(hdr):
        cc = ws.cell(row=1, column=base + j, value=h)
        cc.font = font(9, True, "FFFFFF")
        cc.fill = FILL_HDR
    ctx.reg["ind_rows"] = {}
    for i, ind in enumerate(INDICADORES):
        r = i + 2
        vals = [ind[0], ind[1], ind[2], ind[3], ind[4], ind[5], ind[6], ind[7], ind[8], ind[9], ind[10], ind[11]]
        for j, v in enumerate(vals):
            ws.cell(row=r, column=base + j, value=("" if v is None else v)).font = font(9)
        ctx.reg["ind_rows"][ind[0]] = r
    ctx.reg["ind_cols"] = {k: CL(base + j) for j, k in enumerate(
        ["cod", "nom", "for", "ming", "maxg", "minp", "maxp", "std", "ok", "nok", "hal", "src"])}

    # límites M6
    lb = CI("AQ")
    for j, h in enumerate(["Componente M6", "Mínimo ($/susc-mes)", "Máximo ($/susc-mes)", "Fuente / nota"]):
        cc = ws.cell(row=1, column=lb + j, value=h)
        cc.font = font(9, True, "FFFFFF")
        cc.fill = FILL_HDR
    ctx.reg["m6lim"] = {}
    for i, comp in enumerate(M6_LIMITES):
        r = i + 2
        ws.cell(row=r, column=lb, value=comp)
        ws.cell(row=r, column=lb + 3, value="Parametrizar con los techos de la Res. CRA 720/2015 actualizados "
                                             "para la vigencia; en blanco = no se evalúa.")
        ctx.reg["m6lim"][comp] = (f"PARAMETROS!${CL(lb + 1)}${r}", f"PARAMETROS!${CL(lb + 2)}${r}")
    for row in ws.iter_rows():
        for cell in row:
            if cell.value is not None and cell.font.name != FN:
                cell.font = font(9)
    ws.sheet_state = "hidden"
    protect(ws)
    return ws


# ---------------------------------------------------------------------------
# M0 – IDENTIFICACIÓN
# ---------------------------------------------------------------------------
def build_m0(ctx):
    wb = ctx.wb
    ws = wb.create_sheet("M0_IDENTIFICACION")
    ws.sheet_properties.tabColor = VERDE_MED
    title_block(ctx, ws, "M0 – IDENTIFICACIÓN DEL PRESTADOR",
                "Diligencie únicamente las casillas amarillas de la columna C. La columna E valida cada campo.", 5)
    set_widths(ws, {"A": 4, "B": 42, "C": 44, "D": 58, "E": 30})
    for j, h in enumerate(["N°", "Campo", "Valor (diligenciar)", "Formato / norma asociada", "Validación automática"]):
        cc = ws.cell(row=5, column=j + 1, value=h)
        cc.font = font(9, True, "FFFFFF")
        cc.fill = FILL_HDR_IN if j == 2 else FILL_HDR
        cc.alignment = CENTER
        cc.border = BORDER
    ws.row_dimensions[5].height = 28
    hoy_max = date(2026, 12, 31)
    email_f = ('AND(ISNUMBER(FIND("@",C{r})),ISNUMBER(FIND(".",C{r})),LEN(C{r})<=100,ISERROR(FIND(" ",C{r})))')
    tel_f = 'AND(ISNUMBER(C{r}),LEN(C{r})=10,OR(LEFT(C{r},1)="3",LEFT(C{r},2)="60"))'
    # key, label, dv, nota, validacion ('req'|'opt'|custom formula), fmt
    rows = [
        ("NIT", "NIT del prestador (sin DV)", ("whole", 100000000, 999999999),
         "Número entero de 9 dígitos, sin puntos ni DV. Fuente: RUT (Estatuto Tributario art. 555-1).", "nit", "0"),
        ("DV", "Dígito de verificación (DV) declarado", ("whole", 0, 9),
         "Entero 0–9. Se compara con el DV calculado (algoritmo módulo 11 DIAN).", "dv", "0"),
        ("DVC", "DV calculado (automático)", None, "Cálculo bloqueado: pesos 3,7,13,17,19,23,29,37,41,43,47,53,59,67,71.",
         "calc", "0"),
        ("RAZON", "Razón social", ("len", 3, 200), "Texto 3–200 caracteres, tal como figura en el RUT / RUPS.", "req", None),
        ("SIGLA", "Sigla (opcional)", ("len", 1, 30), "Texto hasta 30 caracteres.", "opt", None),
        ("NAT", "Naturaleza jurídica", ("list", "L_NATURALEZA"), "Lista cerrada. Ley 142/1994 arts. 14 y 15.", "req", None),
        ("SUI", "ID del prestador en el SUI / RUPS", ("whole", 1, 99999999), "Entero. Res. SSPD 20261000382725/2026.",
         "req", "0"),
        ("RL", "Representante legal (nombre completo)", ("len", 5, 120), "Texto 5–120 caracteres.", "req", None),
        ("CCRL", "Cédula del representante legal", ("whole", 1000, 9999999999), "Entero de 4 a 10 dígitos.", "req",
         "0"),
        ("DEPTO", "Departamento", ("list", "L_DEPTOS"), "Lista cerrada (DIVIPOLA – DANE).", "req", None),
        ("MPIO", "Municipio", ("len", 3, 80), "Texto 3–80 caracteres (DIVIPOLA – DANE).", "req", None),
        ("DANE", "Código DANE del municipio (5 dígitos)", ("whole", 5001, 99773), "Entero DIVIPOLA de 5 dígitos.",
         "req", "00000"),
        ("CLASIF", "Clasificación CRA declarada", ("list", "L_CLASIF"),
         "Grande: más de 5.000 suscriptores (Res. CRA 688/2014 y 720/2015). Pequeño: hasta 5.000 (Res. CRA 825/2017 "
         "y 853/2018).", "clasif", None),
        ("CLASIFC", "Clasificación calculada (automática)", None, "MAX(suscriptores) > P_UMBRAL_GRANDE → Grande.",
         "calc", None),
        ("P_ACU", "¿Presta el servicio de acueducto?", ("list", "L_SINO"), "Sí / No.", "req", None),
        ("S_ACU", "Suscriptores de acueducto (a la fecha de corte)", ("whole", 0, 10000000),
         "Entero ≥ 0. Ley 142/1994 art. 14.31.", "susc:P_ACU", "#,##0"),
        ("P_ALC", "¿Presta el servicio de alcantarillado?", ("list", "L_SINO"), "Sí / No.", "req", None),
        ("S_ALC", "Suscriptores de alcantarillado (a la fecha de corte)", ("whole", 0, 10000000), "Entero ≥ 0.",
         "susc:P_ALC", "#,##0"),
        ("P_ASE", "¿Presta el servicio de aseo?", ("list", "L_SINO"), "Sí / No.", "req", None),
        ("S_ASE", "Suscriptores de aseo (a la fecha de corte)", ("whole", 0, 10000000), "Entero ≥ 0.", "susc:P_ASE",
         "#,##0"),
        ("FCORTE", "Fecha de corte de la información", ("date", date(2022, 1, 1), hoy_max),
         "Fecha dd/mm/aaaa entre 01/01/2022 y 31/12/2026.", "req", FMT_DATE),
        ("RESP", "Responsable del reporte (nombre)", ("len", 5, 120), "Texto 5–120 caracteres.", "req", None),
        ("CARGO", "Cargo del responsable", ("len", 3, 80), "Texto 3–80 caracteres.", "req", None),
        ("MAIL", "Correo electrónico institucional", ("custom", None, "Correo con @ y punto, sin espacios, ≤ 100 caracteres."),
         "Formato usuario@dominio.ext. Ley 1755/2015 (notificaciones).", "req", None),
        ("TEL", "Teléfono de contacto (10 dígitos)", ("custom", None, "Número de 10 dígitos iniciando en 3 (móvil) o 60 (fijo)."),
         "10 dígitos: móvil 3XXXXXXXXX o fijo 60XXXXXXXX.", "req", "0"),
        ("RAD", "Radicado SUI / N.° certificación de la información", ("len", 3, 60),
         "Trazabilidad: radicado SUI o número de certificación.", "rad", None),
        ("FDIL", "Fecha de diligenciamiento", ("date", date(2022, 1, 1), date(2027, 12, 31)), "Fecha dd/mm/aaaa.",
         "req", FMT_DATE),
    ]
    cell_of = {}
    r = 6
    for key, *_ in rows:
        cell_of[key] = f"C{r}"
        r += 1
    last = r - 1
    for i, (key, label, dv, nota, val, fmt) in enumerate(rows):
        r = 6 + i
        ws[f"A{r}"] = i + 1
        style_calc(ws[f"A{r}"], "0")
        ws[f"B{r}"] = label
        style_label(ws[f"B{r}"])
        ws[f"D{r}"] = nota
        style_label(ws[f"D{r}"])
        ws[f"D{r}"].alignment = WRAP
        ws[f"D{r}"].font = font(8)
        cc = ws[f"C{r}"]
        if val == "calc":
            if key == "DVC":
                n = cell_of["NIT"]
                t = f'TEXT({n},"000000000000000")'
                s = (f"SUMPRODUCT(--MID({t},{{1,2,3,4,5,6,7,8,9,10,11,12,13,14,15}},1),"
                     f"{{71,67,59,53,47,43,41,37,29,23,19,17,13,7,3}})")
                cc.value = f'=IF({n}="","",IF(MOD({s},11)>1,11-MOD({s},11),MOD({s},11)))'
            else:
                a, b, d = cell_of["S_ACU"], cell_of["S_ALC"], cell_of["S_ASE"]
                cc.value = f'=IF(COUNT({a},{b},{d})=0,"",IF(MAX({a},{b},{d})>P_UMBRAL_GRANDE,"Grande","Pequeño"))'
            style_calc(cc, fmt)
            ws[f"E{r}"] = "Cálculo automático"
            style_calc(ws[f"E{r}"])
        else:
            style_input(cc, fmt)
            spec = dv
            if spec[0] == "custom":
                spec = ("custom", (email_f if key == "MAIL" else tel_f).format(r=r), dv[2])
            add_dv(ws, f"C{r}", spec, label, nota)
            cm = Comment(f"{label}\nFormato: {nota}", "CGR – Prevalidador")
            cm.width, cm.height = 300, 120
            cc.comment = cm
            if val == "req":
                f = f'=IF({cc.coordinate}="","OBLIGATORIO","OK")'
            elif val == "opt":
                f = f'=IF({cc.coordinate}="","OPCIONAL","OK")'
            elif val == "nit":
                f = f'=IF(C{r}="","OBLIGATORIO",IF(LEN(C{r}&"")<>9,"ERROR: 9 DÍGITOS","OK"))'
            elif val == "dv":
                f = f'=IF(C{r}="","OBLIGATORIO",IF({cell_of["DVC"]}="","OK",IF(C{r}={cell_of["DVC"]},"OK","DV NO COINCIDE")))'
            elif val == "clasif":
                f = (f'=IF(C{r}="","OBLIGATORIO",IF({cell_of["CLASIFC"]}="","OK",IF(C{r}={cell_of["CLASIFC"]},'
                     f'"OK","INCOHERENTE CON SUSCRIPTORES")))')
            elif val == "rad":
                f = f'=IF(C{r}="","SIN SOPORTE","OK")'
            elif val.startswith("susc:"):
                p = cell_of[val.split(":")[1]]
                f = (f'=IF({p}="Sí",IF(N(C{r})>0,"OK","OBLIGATORIO"),IF(AND({p}="No",N(C{r})>0),'
                     f'"INCOHERENTE: NO PRESTA","OK"))')
            ws[f"E{r}"] = f
            style_calc(ws[f"E{r}"], bold=True)
            ws[f"E{r}"].alignment = CENTER
        ws.row_dimensions[r].height = 26
    sem_cf(ws, f"E6:E{last}")
    ws.conditional_formatting.add(f"E6:E{last}", FormulaRule(
        formula=[f'OR(LEFT(E6,5)="ERROR",LEFT(E6,2)="DV",LEFT(E6,5)="INCOH",E6="SIN SOPORTE")'],
        fill=PatternFill("solid", fgColor="FFC000"), font=Font(name=FN, bold=True)))
    # Clasificación aplicada
    ra = last + 1
    ws[f"B{ra}"] = "Clasificación aplicada a estándares de M5 (automática)"
    style_label(ws[f"B{ra}"])
    ws[f"C{ra}"] = f'=IF({cell_of["CLASIF"]}<>"",{cell_of["CLASIF"]},IF({cell_of["CLASIFC"]}<>"",{cell_of["CLASIFC"]},"Grande"))'
    style_calc(ws[f"C{ra}"], bold=True)
    ws[f"D{ra}"] = "Declarada; si está vacía, la calculada; por defecto Grande."
    style_label(ws[f"D{ra}"])
    cell_of["CLASIF_APL"] = f"C{ra}"

    for k, nm in [("NIT", "M0_NIT"), ("RAZON", "M0_RAZON"), ("FCORTE", "M0_FCORTE"), ("CLASIF_APL", "M0_CLASIF_APL"),
                  ("P_ACU", "M0_PRESTA_ACU"), ("P_ALC", "M0_PRESTA_ALC"), ("P_ASE", "M0_PRESTA_ASE"),
                  ("S_ACU", "M0_SUSC_ACU"), ("S_ALC", "M0_SUSC_ALC"), ("S_ASE", "M0_SUSC_ASE")]:
        col, row = cell_of[k][0], cell_of[k][1:]
        name(wb, nm, f"M0_IDENTIFICACION!${col}${row}")

    # tabla de reglas M0
    rt = ra + 3
    ws[f"B{rt - 1}"] = "REGLAS DE PREVALIDACIÓN DEL MÓDULO M0 (cálculo automático)"
    ws[f"B{rt - 1}"].font = font(12, True, VERDE_INST)
    for j, h in enumerate(["Código", "Descripción", "Ocurrencias", "Estado"]):
        cc = ws.cell(row=rt, column=2 + j, value=h)
        cc.font = font(9, True, "FFFFFF")
        cc.fill = FILL_HDR
        cc.border = BORDER
    rng = f"$E$6:$E${last}"
    m0rules = [
        ("H-M0-01", f'=COUNTIF({rng},"OBLIGATORIO")+COUNTIF({rng},"ERROR*")'),
        ("H-M0-02", f'=COUNTIF({rng},"DV NO COINCIDE")'),
        ("H-M0-03", f'=COUNTIF({rng},"INCOHERENTE CON SUSCRIPTORES")'),
        ("H-M0-04", f'=COUNTIF({rng},"INCOHERENTE: NO PRESTA")'),
        ("H-M0-05", f'=COUNTIF({rng},"SIN SOPORTE")'),
    ]
    for i, (code, f) in enumerate(m0rules):
        r = rt + 1 + i
        ws[f"B{r}"] = code
        style_label(ws[f"B{r}"])
        ws[f"C{r}"] = CAT[code][3]
        style_label(ws[f"C{r}"])
        ws[f"D{r}"] = f
        style_calc(ws[f"D{r}"], "0")
        ws[f"E{r}"] = f'=IF(D{r}>0,"PRESENTA","OK")'
        style_calc(ws[f"E{r}"], bold=True)
        ctx.src[code] = {"cell": f"M0_IDENTIFICACION!$D${r}"}
    sem_cf(ws, f"E{rt + 1}:E{rt + len(m0rules)}")
    ctx.reg["m0"] = cell_of
    ctx.reg["m0_input_range"] = f"M0_IDENTIFICACION!$C$6:$C${last}"
    ws.freeze_panes = "C6"
    protect(ws)
    return ws


# ---------------------------------------------------------------------------
# M1 – PRESUPUESTO
# ---------------------------------------------------------------------------
def build_m1(ctx):
    ws = ctx.wb.create_sheet("M1_PRESUPUESTO")
    ws.sheet_properties.tabColor = VERDE_MED
    combos = [(s, v, rb) for s in SERVICIOS for v in VIGENCIAS for rb in RUBROS]
    n = len(combos)
    fr, hr = 6, 5
    MON = ("dec", 0, 1e15)
    cols = [
        {"key": "N", "header": "N°", "kind": "num", "width": 5},
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: combos[i][0]},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: combos[i][1], "fmt": FMT_YEAR},
        {"key": "T", "header": "Tipo", "kind": "label", "width": 8, "v": lambda i: combos[i][2][1]},
        {"key": "R", "header": "Rubro", "kind": "label", "width": 40, "v": lambda i: combos[i][2][0]},
        {"key": "COD", "header": "Código presupuestal", "kind": "input", "width": 14, "dv": ("len", 1, 30),
         "note": "Texto hasta 30 caracteres: código del rubro en el presupuesto aprobado."},
        {"key": "INI", "header": "Presupuesto inicial ($)", "kind": "input", "width": 16, "fmt": FMT_MON, "dv": MON,
         "note": "Pesos corrientes, ≥ 0. Presupuesto aprobado por Junta/Concejo. Ley 142/1994 art. 50; CP art. 267."},
        {"key": "ADI", "header": "Adiciones ($)", "kind": "input", "width": 14, "fmt": FMT_MON, "dv": MON,
         "note": "Pesos, ≥ 0. Suma de actos de adición de la vigencia."},
        {"key": "RED", "header": "Reducciones ($)", "kind": "input", "width": 14, "fmt": FMT_MON, "dv": MON,
         "note": "Pesos, ≥ 0 (en positivo). Suma de actos de reducción."},
        {"key": "DEF", "header": "Presupuesto definitivo ($)", "kind": "calc", "width": 16, "fmt": FMT_MON,
         "f": lambda r, c, i: f'=IF(COUNT({c["INI"]}{r}:{c["RED"]}{r})=0,"",N({c["INI"]}{r})+N({c["ADI"]}{r})-N({c["RED"]}{r}))'},
        {"key": "COM", "header": "Compromisos (gastos) / Reconocimientos (ingresos) ($)", "kind": "input", "width": 16,
         "fmt": FMT_MON, "dv": MON, "note": "Pesos, ≥ 0. Gastos: compromisos (registros presupuestales). Ingresos: reconocimientos."},
        {"key": "OBL", "header": "Obligaciones ($)", "kind": "input", "width": 15, "fmt": FMT_MON, "dv": MON,
         "note": "Pesos, ≥ 0. Solo gastos (dejar vacío en ingresos)."},
        {"key": "PAG", "header": "Pagos (gastos) / Recaudo (ingresos) ($)", "kind": "input", "width": 16, "fmt": FMT_MON,
         "dv": MON, "note": "Pesos, ≥ 0. Gastos: pagos efectivos. Ingresos: recaudo efectivo."},
        {"key": "ACTO", "header": "Acto administrativo de soporte", "kind": "input", "width": 24, "dv": ("len", 3, 120),
         "note": "Trazabilidad: acuerdo/resolución que aprueba o modifica el presupuesto (N.° y fecha)."},
        {"key": "EJE", "header": "Ejecución $", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, c, i: f'=IF({c["DEF"]}{r}="","",IF({c["T"]}{r}="Gasto",N({c["COM"]}{r}),N({c["PAG"]}{r})))'},
        {"key": "EJP", "header": "Ejecución %", "kind": "calc", "width": 9, "fmt": FMT_PCT,
         "f": lambda r, c, i: f'=IF(OR({c["DEF"]}{r}="",N({c["DEF"]}{r})=0),"",{c["EJE"]}{r}/{c["DEF"]}{r})'},
        check_col("C1", "H-M1-01", "Sin inicial",
                  lambda r, c, i: f'=IF(AND({c["INI"]}{r}="",COUNT({c["ADI"]}{r}:{c["PAG"]}{r})>0),"H-M1-01","")'),
        check_col("C2", "H-M1-02", "Definitivo < 0",
                  lambda r, c, i: f'=IF({c["DEF"]}{r}="","",IF({c["DEF"]}{r}<0,"H-M1-02",""))'),
        check_col("C3", "H-M1-03", "Cadena P≤O≤C≤D",
                  lambda r, c, i: (f'=IF(OR({c["T"]}{r}<>"Gasto",{c["DEF"]}{r}=""),"",IF(OR(N({c["PAG"]}{r})>N({c["OBL"]}{r}),'
                                   f'N({c["OBL"]}{r})>N({c["COM"]}{r}),N({c["COM"]}{r})>{c["DEF"]}{r}),"H-M1-03",""))')),
        check_col("C4", "H-M1-04", "Ejec. > 100 %",
                  lambda r, c, i: f'=IF({c["EJP"]}{r}="","",IF({c["EJP"]}{r}>P_EJEC_MAX,"H-M1-04",""))'),
        check_col("C5", "H-M1-05", "Ejec. < 50 %",
                  lambda r, c, i: (f'=IF(OR({c["EJP"]}{r}="",{c["V"]}{r}>=P_VIG_PARCIAL),"",'
                                   f'IF({c["EJP"]}{r}<P_EJEC_MIN,"H-M1-05",""))')),
        check_col("C6", "H-M1-06", "Sin soporte",
                  lambda r, c, i: f'=IF(AND(COUNT({c["INI"]}{r}:{c["PAG"]}{r})>0,{c["ACTO"]}{r}=""),"H-M1-06","")'),
    ]
    checks = [("C1", "H-M1-01"), ("C2", "H-M1-02"), ("C3", "H-M1-03"), ("C4", "H-M1-04"), ("C5", "H-M1-05"),
              ("C6", "H-M1-06")]
    cols.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                 "f": lambda r, c, i: sem_formula(r, c, f'COUNT({c["INI"]}{r}:{c["PAG"]}{r})=0', checks)})
    title_block(ctx, ws, "M1 – PRESUPUESTO POR SERVICIO 2022–2026",
                "Filas pre-impresas por servicio, vigencia y rubro (bloqueadas). Diligencie los montos en pesos corrientes. "
                "Reglas: Definitivo = Inicial + Adiciones − Reducciones; Pagos ≤ Obligaciones ≤ Compromisos ≤ Definitivo.",
                len(cols))
    c = build_table(ctx, ws, hr, fr, n, cols)
    lr = fr + n - 1
    ctx.reg["m1"] = {"c": c, "rows": {(s, v, rb[0]): fr + i for i, (s, v, rb) in enumerate(combos)}, "first": fr,
                     "last": lr}
    for k, code in checks:
        ctx.src[code] = {"sheet": "M1_PRESUPUESTO", "code": f"${c[k]}${fr}:${c[k]}${lr}",
                         "serv": f"${c['S']}${fr}:${c['S']}${lr}", "vig": f"${c['V']}${fr}:${c['V']}${lr}"}
    # Resumen de equilibrio presupuestal
    sc = CI(c["SEM"]) + 2
    rng = lambda k: f"${c[k]}${fr}:${c[k]}${lr}"
    combos2 = [(s, v) for s in SERVICIOS for v in VIGENCIAS]
    cols2 = [
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: combos2[i][0]},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: combos2[i][1], "fmt": FMT_YEAR},
        {"key": "ING", "header": "Ingresos definitivos ($)", "kind": "calc", "width": 16, "fmt": FMT_MON,
         "f": lambda r, d, i: f'=SUMIFS({rng("DEF")},{rng("S")},{d["S"]}{r},{rng("V")},{d["V"]}{r},{rng("T")},"Ingreso")'},
        {"key": "GAS", "header": "Gastos definitivos ($)", "kind": "calc", "width": 16, "fmt": FMT_MON,
         "f": lambda r, d, i: f'=SUMIFS({rng("DEF")},{rng("S")},{d["S"]}{r},{rng("V")},{d["V"]}{r},{rng("T")},"Gasto")'},
        {"key": "DIF", "header": "Diferencia ($)", "kind": "calc", "width": 14, "fmt": FMT_MON,
         "f": lambda r, d, i: f'={d["ING"]}{r}-{d["GAS"]}{r}'},
        {"key": "REC", "header": "Recaudo total ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: f'=SUMIFS({rng("PAG")},{rng("S")},{d["S"]}{r},{rng("V")},{d["V"]}{r},{rng("T")},"Ingreso")'},
        {"key": "CMP", "header": "Compromisos totales ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: f'=SUMIFS({rng("COM")},{rng("S")},{d["S"]}{r},{rng("V")},{d["V"]}{r},{rng("T")},"Gasto")'},
        check_col("C7", "H-M1-07", "Equilibrio",
                  lambda r, d, i: (f'=IF(AND({d["ING"]}{r}=0,{d["GAS"]}{r}=0),"",IF({rel_diff(d["ING"] + str(r), d["GAS"] + str(r))},'
                                   f'"H-M1-07",""))')),
    ]
    cols2.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                  "f": lambda r, d, i: sem_formula(r, d, f'AND({d["ING"]}{r}=0,{d["GAS"]}{r}=0)', [("C7", "H-M1-07")])})
    ws.cell(row=4, column=sc, value="RESUMEN DE EQUILIBRIO PRESUPUESTAL POR SERVICIO Y VIGENCIA (calculado)").font = font(12, True, VERDE_INST)
    d = build_table(ctx, ws, hr, fr, len(combos2), cols2, start_col=sc)
    l2 = fr + len(combos2) - 1
    ctx.src["H-M1-07"] = {"sheet": "M1_PRESUPUESTO", "code": f"${d['C7']}${fr}:${d['C7']}${l2}",
                          "serv": f"${d['S']}${fr}:${d['S']}${l2}", "vig": f"${d['V']}${fr}:${d['V']}${l2}"}
    ws.freeze_panes = ws[f"F{fr}"]
    protect(ws)


# ---------------------------------------------------------------------------
# M2 – TARIFAS
# ---------------------------------------------------------------------------
def build_m2(ctx):
    ws = ctx.wb.create_sheet("M2_TARIFAS")
    ws.sheet_properties.tabColor = VERDE_MED
    MONP = ("dec", 0, 1e9)
    # --- 2A
    comb_a = [(s, v) for s in SERV_AA for v in VIGENCIAS]
    hr_a, fr_a = 6, 7
    cols_a = [
        {"key": "N", "header": "N°", "kind": "num", "width": 5},
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: comb_a[i][0]},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: comb_a[i][1], "fmt": FMT_YEAR},
        {"key": "MAR", "header": "Resolución CRA de referencia (marco tarifario)", "kind": "input", "width": 30,
         "dv": ("list", "L_MARCO_AA"), "note": "Lista cerrada. Res. CRA 688/2014, 735/2015, 825/2017."},
        {"key": "CMA", "header": "CMA ($/suscriptor-mes)", "kind": "input", "width": 12, "fmt": FMT_DEC, "dv": MONP,
         "note": "Costo medio de administración, $/suscriptor-mes, ≥ 0. Res. CRA 688/2014."},
        {"key": "CMO", "header": "CMO ($/m³)", "kind": "input", "width": 11, "fmt": FMT_DEC, "dv": MONP,
         "note": "Costo medio de operación, $/m³, ≥ 0. Res. CRA 688/2014."},
        {"key": "CMI", "header": "CMI ($/m³)", "kind": "input", "width": 11, "fmt": FMT_DEC, "dv": MONP,
         "note": "Costo medio de inversión, $/m³, ≥ 0. Res. CRA 688/2014."},
        {"key": "CMT", "header": "CMT ($/m³)", "kind": "input", "width": 11, "fmt": FMT_DEC, "dv": MONP,
         "note": "Costo medio de tasas ambientales, $/m³, ≥ 0. Res. CRA 688/2014."},
        {"key": "CF", "header": "Cargo fijo adoptado ($/susc-mes)", "kind": "input", "width": 13, "fmt": FMT_DEC,
         "dv": MONP, "note": "Cargo fijo del acto de adopción tarifaria, ≥ 0. Ley 142/1994 art. 90."},
        {"key": "CC", "header": "Cargo por consumo adoptado ($/m³)", "kind": "input", "width": 13, "fmt": FMT_DEC,
         "dv": MONP, "note": "Cargo por consumo del acto de adopción tarifaria, ≥ 0. Ley 142/1994 art. 90."},
        {"key": "ACTO", "header": "Acto administrativo de adopción", "kind": "input", "width": 22,
         "dv": ("len", 3, 120), "note": "N.° del acto de la entidad tarifaria local. Ley 142/1994 art. 87."},
        {"key": "FEC", "header": "Fecha del acto", "kind": "input", "width": 11, "fmt": FMT_DATE,
         "dv": ("date", date(2014, 1, 1), date(2026, 12, 31)), "note": "Fecha dd/mm/aaaa entre 2014 y 2026."},
        {"key": "CFR", "header": "Cargo fijo reconstruido (= CMA)", "kind": "calc", "width": 12, "fmt": FMT_DEC,
         "f": lambda r, c, i: f'=IF({c["CMA"]}{r}="","",{c["CMA"]}{r})'},
        {"key": "CCR", "header": "Cargo consumo reconstruido (CMO+CMI+CMT)", "kind": "calc", "width": 13, "fmt": FMT_DEC,
         "f": lambda r, c, i: f'=IF(COUNT({c["CMO"]}{r}:{c["CMT"]}{r})=0,"",N({c["CMO"]}{r})+N({c["CMI"]}{r})+N({c["CMT"]}{r}))'},
        check_col("C1", "H-M2-01", "CF ≠ CMA",
                  lambda r, c, i: (f'=IF(OR({c["CFR"]}{r}="",{c["CF"]}{r}=""),"",IF({rel_diff(c["CF"] + str(r), c["CFR"] + str(r))},'
                                   f'"H-M2-01",""))')),
        check_col("C2", "H-M2-02", "CC ≠ CMO+CMI+CMT",
                  lambda r, c, i: (f'=IF(OR({c["CCR"]}{r}="",{c["CC"]}{r}=""),"",IF({rel_diff(c["CC"] + str(r), c["CCR"] + str(r))},'
                                   f'"H-M2-02",""))')),
        check_col("C3", "H-M2-03", "Sin acto/fecha/marco",
                  lambda r, c, i: (f'=IF(COUNT({c["CMA"]}{r}:{c["CC"]}{r})=0,"",IF(OR({c["ACTO"]}{r}="",{c["FEC"]}{r}="",'
                                   f'{c["MAR"]}{r}=""),"H-M2-03",""))')),
    ]
    ch_a = [("C1", "H-M2-01"), ("C2", "H-M2-02"), ("C3", "H-M2-03")]
    cols_a.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                   "f": lambda r, c, i: sem_formula(r, c, f'COUNT({c["CMA"]}{r}:{c["CC"]}{r})=0', ch_a)})
    title_block(ctx, ws, "M2 – ESTUDIO DE TARIFAS 2022–2026",
                "2A: costos de referencia de acueducto y alcantarillado. 2C: tarifas por segmento (los tres servicios). "
                "Los componentes del costo de aseo (CFT, CCS, CLUS, CBLS, CVNA, CVA) se capturan en M6 y se cruzan aquí.", 27)
    ws["A5"] = "2A. COSTOS DE REFERENCIA Y TARIFA ADOPTADA – ACUEDUCTO Y ALCANTARILLADO (tarifa vigente al cierre de cada vigencia)"
    ws["A5"].font = font(12, True, VERDE_INST)
    ca = build_table(ctx, ws, hr_a, fr_a, len(comb_a), cols_a)
    la = fr_a + len(comb_a) - 1
    for k, code in ch_a:
        ctx.src[code] = {"sheet": "M2_TARIFAS", "code": f"${ca[k]}${fr_a}:${ca[k]}${la}",
                         "serv": f"${ca['S']}${fr_a}:${ca['S']}${la}", "vig": f"${ca['V']}${fr_a}:${ca['V']}${la}"}
    ctx.reg["m2a"] = {"c": ca, "rows": {(s, v): fr_a + i for i, (s, v) in enumerate(comb_a)}}

    # --- 2B nota
    rb = la + 2
    ws[f"A{rb}"] = ("2B. ASEO: los componentes CFT (CCS, CLUS, CBLS), CVNA, CVA, tarifa por suscriptor y por tonelada se "
                    "diligencian en la hoja M6_ASEO (Res. CRA 720/2015). El cargo fijo pleno de aseo de la tabla 2C se "
                    "compara automáticamente con el CFT de M6.")
    ws[f"A{rb}"].font = font(9, True, "7F6000")

    # --- 2C
    comb_c = [(s, v, g) for s in SERVICIOS for v in VIGENCIAS for g in SEG_NAMES]
    hr_c = rb + 3
    fr_c = hr_c + 1
    ws[f"A{hr_c - 1}"] = ("2C. TARIFAS POR SEGMENTO (residencial estratos 1–6, comercial, industrial, oficial, especial y "
                          "aforado). Factor: negativo = subsidio, positivo = contribución (ej.: −50 % ó 60 %).")
    ws[f"A{hr_c - 1}"].font = font(12, True, VERDE_INST)
    m6 = "M6_ASEO"

    def cf_ref(r, c, i):
        s, v, g = comb_c[i]
        if s == "Aseo":
            g6, f6, l6 = ctx.reg["m6"]["c"], ctx.reg["m6"]["first"], ctx.reg["m6"]["last"]
            return f'=SUMIFS({m6}!${g6["CFT"]}${f6}:${g6["CFT"]}${l6},{m6}!${g6["V"]}${f6}:${g6["V"]}${l6},{c["V"]}{r})'
        return f'=SUMIFS(${ca["CF"]}${fr_a}:${ca["CF"]}${la},${ca["S"]}${fr_a}:${ca["S"]}${la},{c["S"]}{r},${ca["V"]}${fr_a}:${ca["V"]}${la},{c["V"]}{r})'

    cols_c = [
        {"key": "N", "header": "N°", "kind": "num", "width": 5},
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: comb_c[i][0]},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: comb_c[i][1], "fmt": FMT_YEAR},
        {"key": "G", "header": "Segmento (estrato / uso)", "kind": "label", "width": 30, "v": lambda i: comb_c[i][2]},
        {"key": "CFP", "header": "Cargo fijo pleno ($/susc-mes)", "kind": "input", "width": 12, "fmt": FMT_DEC, "dv": MONP,
         "note": "Tarifa plena (costo de referencia) del cargo fijo, ≥ 0. Ley 142/1994 art. 90."},
        {"key": "CCP", "header": "Cargo consumo pleno ($/m³; aseo: $/susc variable)", "kind": "input", "width": 12,
         "fmt": FMT_DEC, "dv": MONP, "note": "Tarifa plena del cargo por consumo, ≥ 0. En aseo: componente variable por suscriptor."},
        {"key": "FAC", "header": "Factor subsidio (−) / contribución (+)", "kind": "input", "width": 11, "fmt": "0.0%",
         "dv": ("dec", -1, 2), "note": "Porcentaje entre −100 % y 200 %. Subsidio negativo (E1 ≥ −70 %, E2 ≥ −40 %, "
                                       "E3 ≥ −15 %); contribución positiva. Ley 142/1994 arts. 89 y 99; Ley 1450/2011 art. 125."},
        {"key": "CFA", "header": "Cargo fijo aplicado ($/susc-mes)", "kind": "input", "width": 12, "fmt": FMT_DEC,
         "dv": MONP, "note": "Cargo fijo efectivamente facturado al segmento, ≥ 0."},
        {"key": "CCA", "header": "Cargo consumo aplicado", "kind": "input", "width": 12, "fmt": FMT_DEC, "dv": MONP,
         "note": "Cargo por consumo efectivamente facturado, ≥ 0."},
        {"key": "CON", "header": "Consumo de referencia (m³/mes; aseo = 1)", "kind": "input", "width": 11,
         "fmt": FMT_DEC, "dv": ("dec", 0, 100000), "note": "m³/suscriptor-mes usados para la factura tipo. Aseo: 1."},
        {"key": "TF", "header": "Tarifa final facturada ($/mes)", "kind": "input", "width": 13, "fmt": FMT_DEC,
         "dv": ("dec", 0, 1e10), "note": "Valor de la factura tipo del segmento, ≥ 0. Ley 142/1994 art. 90; Res. CRA 943/2021."},
        {"key": "ACTO", "header": "Acto administrativo", "kind": "input", "width": 18, "dv": ("len", 3, 120),
         "note": "Acto de adopción/actualización y acuerdo de factores de subsidio y contribución."},
        {"key": "TFR", "header": "Tarifa reconstruida (CFA + CCA × consumo)", "kind": "calc", "width": 13, "fmt": FMT_DEC,
         "f": lambda r, c, i: f'=IF(COUNT({c["CFA"]}{r}:{c["CON"]}{r})=0,"",N({c["CFA"]}{r})+N({c["CCA"]}{r})*N({c["CON"]}{r}))'},
        {"key": "FIM", "header": "Factor implícito", "kind": "calc", "width": 10, "fmt": "0.0%",
         "f": lambda r, c, i: (f'=IF(OR({c["TFR"]}{r}="",N({c["CFP"]}{r})+N({c["CCP"]}{r})*N({c["CON"]}{r})=0),"",'
                               f'{c["TFR"]}{r}/(N({c["CFP"]}{r})+N({c["CCP"]}{r})*N({c["CON"]}{r}))-1)')},
        {"key": "TIP", "header": "Tipo de segmento", "kind": "calc", "width": 12,
         "f": lambda r, c, i: f'=INDEX(P_SEG_TIPO,MATCH({c["G"]}{r},L_SEGMENTOS,0))'},
        {"key": "TOP", "header": "Tope subsidio", "kind": "calc", "width": 8, "fmt": "0%",
         "f": lambda r, c, i: (f'=IF(INDEX(P_SEG_TOPE,MATCH({c["G"]}{r},L_SEGMENTOS,0))="","",'
                               f'INDEX(P_SEG_TOPE,MATCH({c["G"]}{r},L_SEGMENTOS,0)))')},
        {"key": "CMN", "header": "Contribución mínima", "kind": "calc", "width": 9, "fmt": "0%",
         "f": lambda r, c, i: (f'=IF(INDEX(P_SEG_CMIN,MATCH({c["G"]}{r},L_SEGMENTOS,0))="","",'
                               f'INDEX(P_SEG_CMIN,MATCH({c["G"]}{r},L_SEGMENTOS,0)))')},
        {"key": "CFREF", "header": "Cargo fijo adoptado (2A / M6 CFT)", "kind": "calc", "width": 12, "fmt": FMT_DEC,
         "f": cf_ref},
    ]
    cols_c += [
        check_col("C4", "H-M2-04", "Tarifa ≠ reconstruida",
                  lambda r, c, i: (f'=IF(OR({c["TF"]}{r}="",{c["TFR"]}{r}=""),"",IF({rel_diff(c["TF"] + str(r), c["TFR"] + str(r))},'
                                   f'"H-M2-04",""))')),
        check_col("C5", "H-M2-05", "Subsidio > tope",
                  lambda r, c, i: (f'=IF(OR({c["FAC"]}{r}="",{c["TOP"]}{r}=""),"",IF(AND({c["FAC"]}{r}<0,'
                                   f'-{c["FAC"]}{r}>{c["TOP"]}{r}+0.0001),"H-M2-05",""))')),
        check_col("C6", "H-M2-06", "Subsidio a contribuyente",
                  lambda r, c, i: (f'=IF({c["FAC"]}{r}="","",IF(AND({c["TIP"]}{r}="Contribuyente",{c["FAC"]}{r}<0),'
                                   f'"H-M2-06",""))')),
        check_col("C7", "H-M2-07", "Contribución < mínimo",
                  lambda r, c, i: (f'=IF(OR({c["FAC"]}{r}="",{c["CMN"]}{r}=""),"",IF(AND({c["FAC"]}{r}>=0,'
                                   f'{c["FAC"]}{r}<{c["CMN"]}{r}-0.0001),"H-M2-07",""))')),
        check_col("C8", "H-M2-08", "Neutro con factor",
                  lambda r, c, i: (f'=IF({c["FAC"]}{r}="","",IF(AND({c["TIP"]}{r}="Neutro",ABS({c["FAC"]}{r})>P_TOL_ARIT),'
                                   f'"H-M2-08",""))')),
        check_col("C9", "H-M2-09", "Aplicada ≠ adoptada",
                  lambda r, c, i: (f'=IF(OR({c["FAC"]}{r}="",{c["CFA"]}{r}="",{c["CFP"]}{r}=""),"",IF(OR('
                                   f'{rel_diff(c["CFA"] + str(r), c["CFP"] + str(r) + "*(1+" + c["FAC"] + str(r) + ")")},'
                                   f'{rel_diff("N(" + c["CCA"] + str(r) + ")", "N(" + c["CCP"] + str(r) + ")*(1+" + c["FAC"] + str(r) + ")")}),'
                                   f'"H-M2-09",""))')),
        check_col("C10", "H-M2-10", "Pleno ≠ adoptado",
                  lambda r, c, i: (f'=IF(OR({c["CFP"]}{r}="",N({c["CFREF"]}{r})=0),"",IF({rel_diff(c["CFP"] + str(r), c["CFREF"] + str(r))},'
                                   f'"H-M2-10",""))')),
        check_col("C11", "H-M2-11", "Incompleto / sin acto",
                  lambda r, c, i: (f'=IF(COUNT({c["CFP"]}{r}:{c["TF"]}{r})=0,"",IF(OR({c["FAC"]}{r}="",{c["CFA"]}{r}="",'
                                   f'{c["TF"]}{r}="",{c["ACTO"]}{r}=""),"H-M2-11",""))')),
    ]
    ch_c = [("C4", "H-M2-04"), ("C5", "H-M2-05"), ("C6", "H-M2-06"), ("C7", "H-M2-07"), ("C8", "H-M2-08"),
            ("C9", "H-M2-09"), ("C10", "H-M2-10"), ("C11", "H-M2-11")]
    cols_c.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                   "f": lambda r, c, i: sem_formula(r, c, f'COUNT({c["CFP"]}{r}:{c["TF"]}{r})=0', ch_c)})
    cc_ = build_table(ctx, ws, hr_c, fr_c, len(comb_c), cols_c)
    lc = fr_c + len(comb_c) - 1
    for k, code in ch_c:
        ctx.src[code] = {"sheet": "M2_TARIFAS", "code": f"${cc_[k]}${fr_c}:${cc_[k]}${lc}",
                         "serv": f"${cc_['S']}${fr_c}:${cc_['S']}${lc}", "vig": f"${cc_['V']}${fr_c}:${cc_['V']}${lc}"}
    ctx.reg["m2c"] = {"c": cc_, "rows": {k: fr_c + i for i, k in enumerate(comb_c)}, "first": fr_c, "last": lc}
    ctx.reg["m2a"]["first"], ctx.reg["m2a"]["last"] = fr_a, la
    ws.freeze_panes = ws[f"E{fr_a}"]
    protect(ws)


# ---------------------------------------------------------------------------
# M3 – SUBSIDIOS Y CONTRIBUCIONES
# ---------------------------------------------------------------------------
def build_m3(ctx):
    ws = ctx.wb.create_sheet("M3_SUBSIDIOS")
    ws.sheet_properties.tabColor = VERDE_MED
    comb = [(s, v, g) for s in SERVICIOS for v in VIGENCIAS for g in SEG_NAMES]
    hr, fr = 5, 6
    MON = ("dec", 0, 1e15)
    cols = [
        {"key": "N", "header": "N°", "kind": "num", "width": 5},
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: comb[i][0]},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: comb[i][1], "fmt": FMT_YEAR},
        {"key": "G", "header": "Estrato / uso", "kind": "label", "width": 14, "v": lambda i: comb[i][2]},
        {"key": "SUS", "header": "Suscriptores (promedio año)", "kind": "input", "width": 12, "fmt": FMT_INT,
         "dv": ("whole", 0, 10000000), "note": "Entero ≥ 0. Promedio de suscriptores facturados del segmento."},
        {"key": "CON", "header": "Consumo facturado (m³/año; aseo: vacío)", "kind": "input", "width": 13, "fmt": FMT_INT,
         "dv": ("dec", 0, 1e12), "note": "m³ facturados en el año, ≥ 0. En aseo dejar vacío."},
        {"key": "SUB", "header": "Valor subsidio otorgado ($)", "kind": "input", "width": 15, "fmt": FMT_MON, "dv": MON,
         "note": "Pesos ≥ 0 (en positivo). Solo estratos 1–3. Ley 142/1994 art. 99; Ley 1450/2011 art. 125."},
        {"key": "CTB", "header": "Valor contribución facturada ($)", "kind": "input", "width": 15, "fmt": FMT_MON,
         "dv": MON, "note": "Pesos ≥ 0. Solo estratos 5–6, comercial e industrial. Ley 142/1994 art. 89."},
        {"key": "FUE", "header": "Fuente del recurso del subsidio", "kind": "input", "width": 24,
         "dv": ("list", "L_FUENTES"), "note": "Lista cerrada. Decreto 1077/2015 (FSRI); Ley 1176/2007 (SGP-APSB)."},
        {"key": "SOP", "header": "Soporte (acuerdo FSRI / convenio)", "kind": "input", "width": 22, "dv": ("len", 3, 120),
         "note": "Trazabilidad: acuerdo del concejo, convenio o acto de giro."},
        {"key": "BAL", "header": "Balance (contribución − subsidio) ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, c, i: f'=IF(COUNT({c["SUB"]}{r}:{c["CTB"]}{r})=0,"",N({c["CTB"]}{r})-N({c["SUB"]}{r}))'},
        {"key": "TIP", "header": "Tipo de segmento", "kind": "calc", "width": 12,
         "f": lambda r, c, i: f'=INDEX(P_SEG_TIPO,MATCH({c["G"]}{r},L_SEGMENTOS,0))'},
        check_col("C1", "H-M3-01", "Subsidio a contribuyente",
                  lambda r, c, i: f'=IF(AND({c["TIP"]}{r}="Contribuyente",N({c["SUB"]}{r})>0),"H-M3-01","")'),
        check_col("C2", "H-M3-02", "Contribución a E1–E3",
                  lambda r, c, i: f'=IF(AND({c["TIP"]}{r}="Subsidiable",N({c["CTB"]}{r})>0),"H-M3-02","")'),
        check_col("C3", "H-M3-03", "Sin suscriptores",
                  lambda r, c, i: f'=IF(AND(N({c["SUB"]}{r})+N({c["CTB"]}{r})>0,N({c["SUS"]}{r})=0),"H-M3-03","")'),
        check_col("C4", "H-M3-04", "Sin fuente",
                  lambda r, c, i: f'=IF(AND(N({c["SUB"]}{r})>0,{c["FUE"]}{r}=""),"H-M3-04","")'),
    ]
    ch = [("C1", "H-M3-01"), ("C2", "H-M3-02"), ("C3", "H-M3-03"), ("C4", "H-M3-04")]
    cols.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                 "f": lambda r, c, i: sem_formula(r, c, f'COUNTA({c["SUS"]}{r}:{c["SOP"]}{r})=0', ch)})
    title_block(ctx, ws, "M3 – SUBSIDIOS Y CONTRIBUCIONES",
                "Filas pre-impresas por servicio, vigencia y estrato/uso. Valores anuales en pesos. A la derecha: balance y "
                "verificación de equilibrio del FSRI por servicio y vigencia.", len(cols))
    c = build_table(ctx, ws, hr, fr, len(comb), cols)
    lr = fr + len(comb) - 1
    for k, code in ch:
        ctx.src[code] = {"sheet": "M3_SUBSIDIOS", "code": f"${c[k]}${fr}:${c[k]}${lr}",
                         "serv": f"${c['S']}${fr}:${c['S']}${lr}", "vig": f"${c['V']}${fr}:${c['V']}${lr}"}
    ctx.reg["m3"] = {"c": c, "rows": {k: fr + i for i, k in enumerate(comb)}, "first": fr, "last": lr}
    rng = lambda k: f"${c[k]}${fr}:${c[k]}${lr}"
    comb2 = [(s, v) for s in SERVICIOS for v in VIGENCIAS]
    sc = CI(c["SEM"]) + 2
    cols2 = [
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: comb2[i][0]},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: comb2[i][1], "fmt": FMT_YEAR},
        {"key": "SUB", "header": "Σ Subsidios ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: f'=SUMIFS({rng("SUB")},{rng("S")},{d["S"]}{r},{rng("V")},{d["V"]}{r})'},
        {"key": "CTB", "header": "Σ Contribuciones ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: f'=SUMIFS({rng("CTB")},{rng("S")},{d["S"]}{r},{rng("V")},{d["V"]}{r})'},
        {"key": "BAL", "header": "Balance ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: f'={d["CTB"]}{r}-{d["SUB"]}{r}'},
        {"key": "EQ", "header": "Verificación de equilibrio", "kind": "calc", "width": 30,
         "f": lambda r, d, i: (f'=IF(AND({d["SUB"]}{r}=0,{d["CTB"]}{r}=0),"SIN DATOS",IF({d["BAL"]}{r}>=0,'
                               f'"SUPERÁVIT: giro al FSRI","DÉFICIT: requiere transferencia FSRI/SGP (ver H-X-02)"))')},
    ]
    ws.cell(row=4, column=sc, value="BALANCE DEL FONDO DE SOLIDARIDAD POR SERVICIO Y VIGENCIA (calculado)").font = font(12, True, VERDE_INST)
    d = build_table(ctx, ws, hr, fr, len(comb2), cols2, start_col=sc)
    ctx.reg["m3sum"] = {"c": d, "rows": {k: fr + i for i, k in enumerate(comb2)}}
    ws.freeze_panes = ws[f"E{fr}"]
    protect(ws)


# ---------------------------------------------------------------------------
# M4 – ESTADOS FINANCIEROS
# ---------------------------------------------------------------------------
M4_ROWS = 2000


def build_m4(ctx):
    ws = ctx.wb.create_sheet("M4_EEFF")
    ws.sheet_properties.tabColor = VERDE_MED
    hr, fr = 5, 6
    n = M4_ROWS
    VAL = ("dec", -1e15, 1e15)
    cols = [
        {"key": "N", "header": "N°", "kind": "num", "width": 6},
        {"key": "S", "header": "Servicio", "kind": "input", "width": 13, "dv": ("list", "L_SERV_EEFF"),
         "note": "Lista: Acueducto, Alcantarillado, Aseo o Consolidado (empresa). Separación contable SUCG – Res. SSPD 1416/1997."},
        {"key": "P", "header": "Periodo de corte", "kind": "input", "width": 10, "dv": ("list", "L_PERIODOS"),
         "note": "Lista: 2022-DIC … 2025-DIC, 2026-MAR, 2026-JUN, 2026-DIC."},
        {"key": "EF", "header": "Estado financiero", "kind": "input", "width": 22, "dv": ("list", "L_EF"),
         "note": "Lista: situación financiera, resultados, flujos de efectivo o notas."},
        {"key": "COD", "header": "Código cuenta / elemento XBRL", "kind": "input", "width": 20, "dv": ("len", 1, 60),
         "note": "Código del catálogo (CGN/SUCG) o elemento de la taxonomía XBRL SSPD. Texto hasta 60 caracteres. "
                 "Res. SSPD 20261000382725/2026."},
        {"key": "DES", "header": "Descripción", "kind": "input", "width": 30, "dv": ("len", 1, 200),
         "note": "Nombre de la cuenta o del elemento, hasta 200 caracteres."},
        {"key": "CON", "header": "Concepto clave (para indicadores)", "kind": "input", "width": 28,
         "dv": ("list", "L_CONCEPTOS"),
         "note": "Lista cerrada. Homologa la cuenta con el concepto que alimenta M5. Use 'Detalle (no agrega)' para "
                 "cuentas auxiliares que no deben sumarse. Costos y gastos se registran en positivo."},
        {"key": "SUI", "header": "Valor reportado SUI ($)", "kind": "input", "width": 16, "fmt": FMT_MON, "dv": VAL,
         "note": "Pesos. Valor tal como fue reportado al SUI (XBRL)."},
        {"key": "CER", "header": "Valor certificado ($)", "kind": "input", "width": 16, "fmt": FMT_MON, "dv": VAL,
         "note": "Pesos. Valor de los estados financieros certificados/dictaminados."},
        {"key": "RAD", "header": "Radicado SUI / soporte", "kind": "input", "width": 16, "dv": ("len", 1, 100),
         "note": "Trazabilidad: radicado SUI o referencia de la certificación."},
        {"key": "VAN", "header": "Valor para análisis ($)", "kind": "calc", "width": 16, "fmt": FMT_MON,
         "f": lambda r, c, i: f'=IF({c["CER"]}{r}<>"",{c["CER"]}{r},IF({c["SUI"]}{r}<>"",{c["SUI"]}{r},""))'},
        {"key": "DIF", "header": "Diferencia (cert. − SUI)", "kind": "calc", "width": 14, "fmt": FMT_MON,
         "f": lambda r, c, i: f'=IF(AND(ISNUMBER({c["SUI"]}{r}),ISNUMBER({c["CER"]}{r})),{c["CER"]}{r}-{c["SUI"]}{r},"")'},
        {"key": "DIP", "header": "Diferencia %", "kind": "calc", "width": 9, "fmt": FMT_PCT,
         "f": lambda r, c, i: f'=IF({c["DIF"]}{r}="","",IF({c["SUI"]}{r}=0,"",{c["DIF"]}{r}/ABS({c["SUI"]}{r})))'},
        {"key": "VIG", "header": "Vigencia", "kind": "calc", "width": 8, "fmt": FMT_YEAR,
         "f": lambda r, c, i: f'=IF({c["P"]}{r}="","",VALUE(LEFT({c["P"]}{r},4)))'},
        {"key": "CLA", "header": "Clase esperada", "kind": "calc", "width": 7,
         "f": lambda r, c, i: f'=IF({c["CON"]}{r}="","",INDEX(P_CONC_CLASE,MATCH({c["CON"]}{r},L_CONCEPTOS,0)))'},
        check_col("C1", "H-M4-01", "SUI ≠ certificado",
                  lambda r, c, i: (f'=IF({c["DIF"]}{r}="","",IF(ABS({c["DIF"]}{r})>P_TOL_SUI*MAX(ABS({c["SUI"]}{r}),1),'
                                   f'"H-M4-01",""))')),
        check_col("C2", "H-M4-02", "Clase ≠ concepto",
                  lambda r, c, i: (f'=IF(OR({c["CLA"]}{r}="",{c["CLA"]}{r}="N/A",{c["COD"]}{r}=""),"",'
                                   f'IF(ISNUMBER(-LEFT({c["COD"]}{r},1)),IF(LEFT({c["COD"]}{r},1)<>{c["CLA"]}{r},"H-M4-02",""),""))')),
        check_col("C3", "H-M4-03", "Incompleto",
                  lambda r, c, i: (f'=IF(COUNTA({c["S"]}{r}:{c["RAD"]}{r})=0,"",IF(OR({c["S"]}{r}="",{c["P"]}{r}="",'
                                   f'{c["EF"]}{r}="",{c["COD"]}{r}="",{c["CON"]}{r}="",AND({c["CON"]}{r}<>"Nota / revelación",'
                                   f'{c["SUI"]}{r}="",{c["CER"]}{r}="")),"H-M4-03",""))')),
        check_col("C8", "H-M4-08", "Sin radicado",
                  lambda r, c, i: f'=IF(COUNTA({c["S"]}{r}:{c["CER"]}{r})=0,"",IF({c["RAD"]}{r}="","H-M4-08",""))'),
    ]
    ch = [("C1", "H-M4-01"), ("C2", "H-M4-02"), ("C3", "H-M4-03"), ("C8", "H-M4-08")]
    cols.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                 "f": lambda r, c, i: sem_formula(r, c, f'COUNTA({c["S"]}{r}:{c["RAD"]}{r})=0', ch)})
    title_block(ctx, ws, "M4 – ESTADOS FINANCIEROS POR TAXONOMÍA (XBRL / SUCG)",
                f"Zona de captura: filas {fr} a {fr + n - 1}. Una fila por cuenta, servicio y periodo (2022–2026 con cortes a "
                "marzo y junio de 2026). A la derecha: agregados por concepto, ecuación contable y separación contable.", 20)
    c = build_table(ctx, ws, hr, fr, n, cols)
    lr = fr + n - 1
    ws.auto_filter.ref = f"A{hr}:{c['SEM']}{lr}"
    for k, code in ch:
        ctx.src[code] = {"sheet": "M4_EEFF", "code": f"${c[k]}${fr}:${c[k]}${lr}",
                         "serv": f"${c['S']}${fr}:${c['S']}${lr}", "vig": f"${c['VIG']}${fr}:${c['VIG']}${lr}"}
    ctx.reg["m4"] = {"c": c, "first": fr, "last": lr}
    rng = lambda k: f"${c[k]}${fr}:${c[k]}${lr}"

    # Resumen
    comb = [(s, p[0]) for s in SERV_EEFF for p in PERIODOS]
    sc = CI(c["SEM"]) + 2
    agg = [k for k in CONCEPTOS if k[3]]
    cols2 = [
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: comb[i][0]},
        {"key": "P", "header": "Periodo", "kind": "label", "width": 10, "v": lambda i: comb[i][1]},
        {"key": "VIG", "header": "Vigencia", "kind": "calc", "width": 8, "fmt": FMT_YEAR,
         "f": lambda r, d, i: f'=VALUE(LEFT({d["P"]}{r},4))'},
        {"key": "REG", "header": "Registros", "kind": "calc", "width": 9, "fmt": "0",
         "f": lambda r, d, i: f'=COUNTIFS({rng("S")},{d["S"]}{r},{rng("P")},{d["P"]}{r})'},
    ]
    for lab, cla, key, _ in agg:
        cols2.append({"key": key, "header": lab + " ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
                      "f": (lambda lab_: lambda r, d, i: (f'=SUMIFS({rng("VAN")},{rng("S")},{d["S"]}{r},{rng("P")},'
                                                           f'{d["P"]}{r},{rng("CON")},"{lab_}")'))(lab)})
    cnt = lambda lab, r, d: f'COUNTIFS({rng("S")},{d["S"]}{r},{rng("P")},{d["P"]}{r},{rng("CON")},"{lab}")'
    cols2 += [
        {"key": "EBITDA", "header": "EBITDA calculado ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: f'={d["ING"]}{r}-{d["COS"]}{r}-{d["GA"]}{r}-{d["GOP"]}{r}'},
        {"key": "UTC", "header": "Resultado calculado ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: (f'={d["ING"]}{r}+{d["OING"]}{r}-{d["COS"]}{r}-{d["GA"]}{r}-{d["GOP"]}{r}-{d["DEP"]}{r}'
                               f'-{d["GFIN"]}{r}-{d["GNO"]}{r}-{d["IMP"]}{r}')},
        {"key": "DIAS", "header": "Días del periodo", "kind": "calc", "width": 8, "fmt": "0",
         "f": lambda r, d, i: f'=INDEX(P_PER_DIAS,MATCH({d["P"]}{r},L_PERIODOS,0))'},
        {"key": "ECU", "header": "Activo − (Pasivo + Patrimonio) ($)", "kind": "calc", "width": 15, "fmt": FMT_MON,
         "f": lambda r, d, i: f'={d["ACT"]}{r}-{d["PAS"]}{r}-{d["PAT"]}{r}'},
        check_col("C4", "H-M4-04", "A ≠ P + Pt",
                  lambda r, d, i: (f'=IF(OR({d["REG"]}{r}=0,AND({d["ACT"]}{r}=0,{d["PAS"]}{r}=0,{d["PAT"]}{r}=0)),"",'
                                   f'IF(ABS({d["ECU"]}{r})>MAX(P_TOL_EC,P_TOL_ARIT*ABS({d["ACT"]}{r})),"H-M4-04",""))')),
        check_col("C6", "H-M4-06", "Resultado ≠ calculado",
                  lambda r, d, i: (f'=IF({cnt(CONC_BY_KEY["RES"], r, d)}=0,"",IF(ABS({d["RES"]}{r}-{d["UTC"]}{r})>'
                                   f'MAX(P_TOL_EC,P_TOL_ARIT*ABS({d["RES"]}{r})),"H-M4-06",""))')),
        check_col("C7", "H-M4-07", "Efectivo BG ≠ EFE",
                  lambda r, d, i: (f'=IF(OR({cnt(CONC_BY_KEY["EFE"], r, d)}=0,{cnt(CONC_BY_KEY["EFEF"], r, d)}=0),"",'
                                   f'IF(ABS({d["EFE"]}{r}-{d["EFEF"]}{r})>P_TOL_EC,"H-M4-07",""))')),
    ]
    nper = len(PERIODOS)

    def sep_f(r, d, i):
        if comb[i][0] != "Consolidado":
            return '=""'
        pi = i - 3 * nper
        rows = [fr + k * nper + pi for k in range(3)]
        sa = "+".join(f'{d["ACT"]}{x}' for x in rows)
        si = "+".join(f'{d["ING"]}{x}' for x in rows)
        return (f'=IF({d["REG"]}{r}=0,"",IF(OR(ABS(({sa})-{d["ACT"]}{r})>MAX(P_TOL_EC,P_TOL_ARIT*ABS({d["ACT"]}{r})),'
                f'ABS(({si})-{d["ING"]}{r})>MAX(P_TOL_EC,P_TOL_ARIT*ABS({d["ING"]}{r}))),"H-M4-05",""))')

    cols2.append(check_col("C5", "H-M4-05", "Σ servicios ≠ consolidado", sep_f))
    ch2 = [("C4", "H-M4-04"), ("C6", "H-M4-06"), ("C7", "H-M4-07"), ("C5", "H-M4-05")]
    cols2.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                  "f": lambda r, d, i: sem_formula(r, d, f'{d["REG"]}{r}=0', ch2)})
    ws.cell(row=4, column=sc, value=("AGREGADOS POR CONCEPTO, ECUACIÓN CONTABLE Y SEPARACIÓN CONTABLE POR SERVICIO "
                                     "(calculado – fuente de M5)")).font = font(12, True, VERDE_INST)
    d = build_table(ctx, ws, hr, fr, len(comb), cols2, start_col=sc)
    l2 = fr + len(comb) - 1
    for k, code in ch2:
        ctx.src[code] = {"sheet": "M4_EEFF", "code": f"${d[k]}${fr}:${d[k]}${l2}",
                         "serv": f"${d['S']}${fr}:${d['S']}${l2}", "vig": f"${d['VIG']}${fr}:${d['VIG']}${l2}"}
    ctx.reg["m4sum"] = {"c": d, "rows": {k: fr + i for i, k in enumerate(comb)}, "first": fr, "last": l2}
    ws.freeze_panes = ws[f"F{fr}"]
    protect(ws, autofilter=True)


# ---------------------------------------------------------------------------
# M5 – INDICADORES
# ---------------------------------------------------------------------------
def build_m5(ctx):
    ws = ctx.wb.create_sheet("M5_INDICADORES")
    ws.sheet_properties.tabColor = VERDE_INST
    sm = ctx.reg["m4sum"]
    d = sm["c"]
    ir, ic = ctx.reg["ind_rows"], ctx.reg["ind_cols"]
    combos = [(s, p[0], ind) for s in SERV_EEFF for p in PERIODOS for ind in INDICADORES]
    hr, fr = 5, 6

    def S(key, i):
        s, p, _ = combos[i]
        return f"M4_EEFF!${d[key]}${sm['rows'][(s, p)]}"

    def num(i):
        k = combos[i][2][0]
        return {
            "LA": S("ACT_C", i), "E": S("PAS", i), "RDP": S("PAS", i), "FC": S("PAS", i),
            "CG": S("ING", i), "ISP": S("ACT", i), "RC": f'{S("CXC", i)}*{S("DIAS", i)}',
            "MB": f'{S("ING", i)}-{S("COS", i)}', "MO": f'{S("ING", i)}-{S("COS", i)}-{S("GA", i)}-{S("GOP", i)}-{S("DEP", i)}',
            "MN": S("UTC", i), "EBITDA": S("EBITDA", i), "ME": S("EBITDA", i)}[k]

    def den(i):
        k = combos[i][2][0]
        return {
            "LA": S("PAS_C", i), "E": S("ACT", i), "RDP": S("PAT", i), "FC": f'{S("EBITDA", i)}*365/{S("DIAS", i)}',
            "CG": f'{S("COS", i)}+{S("GA", i)}+{S("GOP", i)}+{S("DEP", i)}', "ISP": S("PAS", i), "RC": S("ING", i),
            "MB": S("ING", i), "MO": S("ING", i), "MN": f'{S("ING", i)}+{S("OING", i)}', "EBITDA": None,
            "ME": S("ING", i)}[k]

    def par(col, i):
        return f"PARAMETROS!${ic[col]}${ir[combos[i][2][0]]}"

    fmt_res = {"RC": "#,##0.0", "EBITDA": FMT_MON, "E": FMT_PCT, "MB": FMT_PCT, "MO": FMT_PCT, "MN": FMT_PCT,
               "ME": FMT_PCT}
    cols = [
        {"key": "N", "header": "N°", "kind": "num", "width": 5},
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: combos[i][0]},
        {"key": "P", "header": "Periodo", "kind": "label", "width": 10, "v": lambda i: combos[i][1]},
        {"key": "VIG", "header": "Vigencia", "kind": "calc", "width": 8, "fmt": FMT_YEAR,
         "f": lambda r, c, i: f'=VALUE(LEFT({c["P"]}{r},4))'},
        {"key": "COD", "header": "Código", "kind": "label", "width": 8, "v": lambda i: combos[i][2][0]},
        {"key": "IND", "header": "Indicador", "kind": "label", "width": 30, "v": lambda i: combos[i][2][1]},
        {"key": "FOR", "header": "Fórmula", "kind": "label", "width": 44, "v": lambda i: combos[i][2][2]},
        {"key": "NUM", "header": "Numerador", "kind": "calc", "width": 16, "fmt": FMT_MON,
         "f": lambda r, c, i: f"={num(i)}"},
        {"key": "DEN", "header": "Denominador", "kind": "calc", "width": 16, "fmt": FMT_MON,
         "f": lambda r, c, i: (f"={den(i)}" if den(i) else '="N/A"')},
        {"key": "RES", "header": "Resultado", "kind": "calc", "width": 11,
         "f": lambda r, c, i: (f'=IF(OR({S("REG", i)}=0,N({c["DEN"]}{r})=0),"",{c["NUM"]}{r}/{c["DEN"]}{r})' if den(i)
                               else f'=IF({S("REG", i)}=0,"",{c["NUM"]}{r})')},
        {"key": "STD", "header": "Estándar", "kind": "calc", "width": 18,
         "f": lambda r, c, i: f'={par("std", i)}'},
        {"key": "MIN", "header": "Límite inferior", "kind": "calc", "width": 9, "fmt": "0.00",
         "f": lambda r, c, i: (f'=IF(M0_CLASIF_APL="Pequeño",IF({par("minp", i)}="","",{par("minp", i)}),'
                               f'IF({par("ming", i)}="","",{par("ming", i)}))')},
        {"key": "MAX", "header": "Límite superior", "kind": "calc", "width": 9, "fmt": "0.00",
         "f": lambda r, c, i: (f'=IF(M0_CLASIF_APL="Pequeño",IF({par("maxp", i)}="","",{par("maxp", i)}),'
                               f'IF({par("maxg", i)}="","",{par("maxg", i)}))')},
        {"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 13,
         "f": lambda r, c, i: (f'=IF({S("REG", i)}=0,"SIN DATOS",IF({c["RES"]}{r}="","NO CALCULABLE",'
                               f'IF(AND(OR({c["MIN"]}{r}="",{c["RES"]}{r}>={c["MIN"]}{r}),OR({c["MAX"]}{r}="",'
                               f'{c["RES"]}{r}<={c["MAX"]}{r})),"CUMPLE","NO CUMPLE")))')},
        {"key": "INT", "header": "Interpretación", "kind": "calc", "width": 50,
         "f": lambda r, c, i: (f'=IF({c["SEM"]}{r}="CUMPLE",{par("ok", i)},IF({c["SEM"]}{r}="NO CUMPLE",{par("nok", i)},'
                               f'IF({c["SEM"]}{r}="NO CALCULABLE","Denominador igual a cero: no es posible calcular.","")))')},
        {"key": "HAL", "header": "Código de hallazgo", "kind": "check", "width": 10,
         "f": lambda r, c, i: f'=IF({c["SEM"]}{r}="NO CUMPLE","{combos[i][2][10]}","")'},
    ]
    title_block(ctx, ws, "M5 – INDICADORES FINANCIEROS POR SERVICIO (100 % calculado)",
                "Todo se calcula a partir de las cuentas fuente de M4 (agregados por concepto). Estándares en la hoja de "
                "parámetros; la banda de RDP depende de la clasificación aplicada en M0.", len(cols))
    c = build_table(ctx, ws, hr, fr, len(combos), cols)
    lr = fr + len(combos) - 1
    for j in range(len(combos)):
        r = fr + j
        k = combos[j][2][0]
        ws[f"{c['RES']}{r}"].number_format = fmt_res.get(k, "0.00")
        if k == "RC":
            ws[f"{c['NUM']}{r}"].number_format = FMT_MON
    ws.auto_filter.ref = f"A{hr}:{c['HAL']}{lr}"
    for ind in INDICADORES:
        ctx.src[ind[10]] = {"sheet": "M5_INDICADORES", "code": f"${c['HAL']}${fr}:${c['HAL']}${lr}",
                            "serv": f"${c['S']}${fr}:${c['S']}${lr}", "vig": f"${c['VIG']}${fr}:${c['VIG']}${lr}"}
    ws.freeze_panes = ws[f"H{fr}"]
    protect(ws, autofilter=True)


# ---------------------------------------------------------------------------
# M6 – ASEO
# ---------------------------------------------------------------------------
def build_m6(ctx):
    ws = ctx.wb.create_sheet("M6_ASEO")
    ws.sheet_properties.tabColor = VERDE_MED
    hr, fr = 6, 7
    MONP = ("dec", 0, 1e9)
    comp = lambda key, h, note: {"key": key, "header": h, "kind": "input", "width": 11, "fmt": FMT_DEC, "dv": MONP,
                                 "note": note + " Expresado en $/suscriptor-mes. Res. CRA 720/2015 y modificatorias."}
    cols = [
        {"key": "N", "header": "N°", "kind": "num", "width": 5},
        {"key": "S", "header": "Servicio", "kind": "label", "width": 9, "v": lambda i: "Aseo"},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: VIGENCIAS[i], "fmt": FMT_YEAR},
        {"key": "MAR", "header": "Marco tarifario", "kind": "input", "width": 26, "dv": ("list", "L_MARCO_ASEO"),
         "note": "Lista cerrada: Res. CRA 720/2015, 751/2016, 853/2018."},
        comp("CCS", "CCS", "Costo de comercialización por suscriptor."),
        comp("CLUS", "CLUS", "Costo de limpieza urbana por suscriptor."),
        comp("CBLS", "CBLS", "Costo de barrido y limpieza por suscriptor."),
        comp("CFT", "CFT reportado", "Costo fijo total."),
        comp("CRT", "CRT", "Costo de recolección y transporte."),
        comp("CDF", "CDF", "Costo de disposición final."),
        comp("CTL", "CTL", "Costo de tratamiento de lixiviados."),
        comp("CVNA", "CVNA reportado", "Costo variable de residuos no aprovechables."),
        comp("VBA", "VBA", "Valor base de remuneración del aprovechamiento."),
        comp("CVA", "CVA reportado", "Costo variable de residuos aprovechables."),
        comp("TAR", "Tarifa final reportada ($/susc-mes)", "Tarifa adoptada para el suscriptor tipo."),
        {"key": "TOND", "header": "Toneladas dispuestas (año)", "kind": "input", "width": 12, "fmt": FMT_DEC,
         "dv": ("dec", 0, 1e9), "note": "Toneladas/año llevadas a disposición final, ≥ 0."},
        {"key": "TONA", "header": "Toneladas aprovechadas (año)", "kind": "input", "width": 12, "fmt": FMT_DEC,
         "dv": ("dec", 0, 1e9), "note": "Toneladas/año efectivamente aprovechadas, ≥ 0."},
        {"key": "SUS", "header": "Suscriptores (promedio)", "kind": "input", "width": 11, "fmt": FMT_INT,
         "dv": ("whole", 0, 10000000), "note": "Entero ≥ 0."},
        {"key": "FRE", "header": "Frecuencia de recolección (veces/semana)", "kind": "input", "width": 11,
         "fmt": "0.0", "dv": ("dec", 0, 14), "note": "0–14 veces por semana. Decreto 1077/2015."},
        {"key": "KMB", "header": "Km barridos (año)", "kind": "input", "width": 11, "fmt": FMT_DEC,
         "dv": ("dec", 0, 1e9), "note": "Kilómetros de cuneta barridos en el año, ≥ 0."},
        {"key": "ACTO", "header": "Acto administrativo", "kind": "input", "width": 18, "dv": ("len", 3, 120),
         "note": "Acto de adopción tarifaria. Ley 142/1994 art. 87."},
        {"key": "FEC", "header": "Fecha del acto", "kind": "input", "width": 11, "fmt": FMT_DATE,
         "dv": ("date", date(2015, 1, 1), date(2026, 12, 31)), "note": "Fecha dd/mm/aaaa."},
        {"key": "CFTC", "header": "CFT calculado (CCS+CLUS+CBLS)", "kind": "calc", "width": 12, "fmt": FMT_DEC,
         "f": lambda r, c, i: f'=IF(COUNT({c["CCS"]}{r}:{c["CBLS"]}{r})=0,"",N({c["CCS"]}{r})+N({c["CLUS"]}{r})+N({c["CBLS"]}{r}))'},
        {"key": "CVNAC", "header": "CVNA calculado (CRT+CDF+CTL)", "kind": "calc", "width": 12, "fmt": FMT_DEC,
         "f": lambda r, c, i: f'=IF(COUNT({c["CRT"]}{r}:{c["CTL"]}{r})=0,"",N({c["CRT"]}{r})+N({c["CDF"]}{r})+N({c["CTL"]}{r}))'},
        {"key": "TARC", "header": "Tarifa calculada (CFT+CVNA+CVA)", "kind": "calc", "width": 12, "fmt": FMT_DEC,
         "f": lambda r, c, i: (f'=IF(COUNT({c["CFT"]}{r},{c["CVNA"]}{r},{c["CVA"]}{r})=0,"",N({c["CFT"]}{r})+'
                               f'N({c["CVNA"]}{r})+N({c["CVA"]}{r}))')},
        {"key": "TPS", "header": "t / suscriptor-mes", "kind": "calc", "width": 10, "fmt": "0.000",
         "f": lambda r, c, i: f'=IF(N({c["SUS"]}{r})=0,"",N({c["TOND"]}{r})/({c["SUS"]}{r}*12))'},
        {"key": "TXT", "header": "Tarifa por tonelada ($/t)", "kind": "calc", "width": 12, "fmt": FMT_MON,
         "f": lambda r, c, i: f'=IF(OR({c["TAR"]}{r}="",N({c["TOND"]}{r})+N({c["TONA"]}{r})=0),"",{c["TAR"]}{r}*N({c["SUS"]}{r})*12/(N({c["TOND"]}{r})+N({c["TONA"]}{r})))'},
        {"key": "PAP", "header": "% aprovechamiento", "kind": "calc", "width": 9, "fmt": FMT_PCT,
         "f": lambda r, c, i: f'=IF(N({c["TOND"]}{r})+N({c["TONA"]}{r})=0,"",N({c["TONA"]}{r})/(N({c["TOND"]}{r})+N({c["TONA"]}{r})))'},
    ]

    def lim_f(r, c, i):
        conds = []
        for comp_ in M6_LIMITES:
            mn, mx = ctx.reg["m6lim"][comp_]
            v = f'{c[comp_]}{r}'
            conds.append(f'AND({mn}<>"",{v}<>"",N({v})<{mn})')
            conds.append(f'AND({mx}<>"",{v}<>"",N({v})>{mx})')
        return f'=IF(OR({",".join(conds)}),"H-M6-06","")'

    cols += [
        check_col("C1", "H-M6-01", "CFT ≠ Σ",
                  lambda r, c, i: (f'=IF(OR({c["CFT"]}{r}="",{c["CFTC"]}{r}=""),"",IF({rel_diff(c["CFT"] + str(r), c["CFTC"] + str(r))},'
                                   f'"H-M6-01",""))')),
        check_col("C2", "H-M6-02", "CVNA ≠ Σ",
                  lambda r, c, i: (f'=IF(OR({c["CVNA"]}{r}="",{c["CVNAC"]}{r}=""),"",IF({rel_diff(c["CVNA"] + str(r), c["CVNAC"] + str(r))},'
                                   f'"H-M6-02",""))')),
        check_col("C3", "H-M6-03", "Tarifa ≠ Σ",
                  lambda r, c, i: (f'=IF(OR({c["TAR"]}{r}="",{c["TARC"]}{r}=""),"",IF({rel_diff(c["TAR"] + str(r), c["TARC"] + str(r))},'
                                   f'"H-M6-03",""))')),
        check_col("C4", "H-M6-04", "t/susc fuera de rango",
                  lambda r, c, i: (f'=IF({c["TPS"]}{r}="","",IF(OR({c["TPS"]}{r}<P_TON_MIN,{c["TPS"]}{r}>P_TON_MAX),'
                                   f'"H-M6-04",""))')),
        check_col("C5", "H-M6-05", "Frecuencia < mín.",
                  lambda r, c, i: f'=IF({c["FRE"]}{r}="","",IF({c["FRE"]}{r}<P_FREC_MIN,"H-M6-05",""))'),
        check_col("C6", "H-M6-06", "Fuera de límites", lim_f),
        check_col("C7", "H-M6-07", "Sin acto/marco",
                  lambda r, c, i: (f'=IF(COUNT({c["CCS"]}{r}:{c["TAR"]}{r})=0,"",IF(OR({c["ACTO"]}{r}="",{c["FEC"]}{r}="",'
                                   f'{c["MAR"]}{r}=""),"H-M6-07",""))')),
        check_col("C8", "H-M6-08", "Aprovech. vs CVA",
                  lambda r, c, i: (f'=IF(COUNT({c["CVA"]}{r},{c["TONA"]}{r})=0,"",IF(OR(AND(N({c["TONA"]}{r})>0,N({c["CVA"]}{r})=0),'
                                   f'AND(N({c["CVA"]}{r})>0,N({c["TONA"]}{r})=0)),"H-M6-08",""))')),
    ]
    ch = [(f"C{k}", f"H-M6-0{k}") for k in range(1, 9)]
    cols.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                 "f": lambda r, c, i: sem_formula(r, c, f'COUNT({c["CCS"]}{r}:{c["KMB"]}{r})=0', ch)})
    title_block(ctx, ws, "M6 – COMPONENTES DE LA TARIFA DE ASEO (Res. CRA 720/2015 y modificatorias)",
                "Una fila por vigencia (tarifa vigente al cierre para el suscriptor tipo). Componentes en $/suscriptor-mes. "
                "Verificaciones: CFT = CCS + CLUS + CBLS; CVNA = CRT + CDF + CTL; Tarifa = CFT + CVNA + CVA.", len(cols))
    ws["A5"] = "Límites regulatorios por componente: hoja PARAMETROS (oculta), parametrizables por la CGR para cada vigencia."
    ws["A5"].font = font(8, italic=True)
    c = build_table(ctx, ws, hr, fr, len(VIGENCIAS), cols)
    lr = fr + len(VIGENCIAS) - 1
    for k, code in ch:
        ctx.src[code] = {"sheet": "M6_ASEO", "code": f"${c[k]}${fr}:${c[k]}${lr}",
                         "serv": f"${c['S']}${fr}:${c['S']}${lr}", "vig": f"${c['V']}${fr}:${c['V']}${lr}"}
    ctx.reg["m6"] = {"c": c, "rows": {v: fr + i for i, v in enumerate(VIGENCIAS)}, "first": fr, "last": lr}
    ws.freeze_panes = ws[f"D{fr}"]
    protect(ws)


# ---------------------------------------------------------------------------
# M7 – DATOS OPERATIVOS
# ---------------------------------------------------------------------------
def build_m7(ctx):
    ws = ctx.wb.create_sheet("M7_OPERATIVOS")
    ws.sheet_properties.tabColor = VERDE_MED
    comb = [(s, v) for s in SERVICIOS for v in VIGENCIAS]
    hr, fr = 5, 6
    srv = lambda i: comb[i][0]
    only = lambda *ss: (lambda i: srv(i) not in ss)
    cols = [
        {"key": "N", "header": "N°", "kind": "num", "width": 5},
        {"key": "S", "header": "Servicio", "kind": "label", "width": 13, "v": lambda i: comb[i][0]},
        {"key": "V", "header": "Vigencia", "kind": "label", "width": 8, "v": lambda i: comb[i][1], "fmt": FMT_YEAR},
        {"key": "SF", "header": "Suscriptores facturados (promedio)", "kind": "input", "width": 12, "fmt": FMT_INT,
         "dv": ("whole", 0, 10000000), "note": "Entero ≥ 0. Ley 142/1994 art. 14.31."},
        {"key": "SA", "header": "Suscriptores activos", "kind": "input", "width": 12, "fmt": FMT_INT,
         "dv": ("whole", 0, 10000000), "note": "Entero ≥ 0. Debe ser ≤ facturados."},
        {"key": "M3P", "header": "m³ producidos (año)", "kind": "input", "width": 13, "fmt": FMT_INT,
         "dv": ("dec", 0, 1e12), "note": "Volumen producido/suministrado (macromedición), m³/año. Solo acueducto.",
         "na": only("Acueducto")},
        {"key": "M3F", "header": "m³ facturados (año) (alcantarillado: vertidos facturados)", "kind": "input",
         "width": 13, "fmt": FMT_INT, "dv": ("dec", 0, 1e12), "note": "m³/año facturados, ≥ 0.",
         "na": only("Acueducto", "Alcantarillado")},
        {"key": "IPR", "header": "IPUF reportado (m³/susc-mes)", "kind": "input", "width": 10, "fmt": FMT_DEC,
         "dv": ("dec", 0, 1000), "note": "Índice de pérdidas por usuario facturado reportado. Res. CRA 688/2014.",
         "na": only("Acueducto")},
    ]
    for e in range(1, 7):
        cols.append({"key": f"E{e}", "header": f"Consumo prom. estrato {e} (m³/susc-mes)", "kind": "input", "width": 9,
                     "fmt": FMT_DEC, "dv": ("dec", 0, 1000), "note": "m³/suscriptor-mes, ≥ 0.",
                     "na": only("Acueducto", "Alcantarillado")})
    cols += [
        {"key": "CNT", "header": "Continuidad (%)", "kind": "input", "width": 9, "fmt": FMT_PCT, "dv": ("dec", 0, 1),
         "note": "Porcentaje 0–100 % (escriba 98,5%). Res. CRA 688/2014.", "na": only("Acueducto")},
        {"key": "IRCA", "header": "IRCA (%)", "kind": "input", "width": 9, "fmt": FMT_PCT, "dv": ("dec", 0, 1),
         "note": "Índice de riesgo de calidad del agua 0–100 %. Decreto 1575/2007; Res. 2115/2007.",
         "na": only("Acueducto")},
        {"key": "PER", "header": "Pérdidas reportadas – IANC (%)", "kind": "input", "width": 10, "fmt": FMT_PCT,
         "dv": ("dec", 0, 1), "note": "Índice de agua no contabilizada 0–100 %.", "na": only("Acueducto")},
        {"key": "TON", "header": "Toneladas dispuestas (año)", "kind": "input", "width": 12, "fmt": FMT_DEC,
         "dv": ("dec", 0, 1e9), "note": "t/año. Solo aseo.", "na": only("Aseo")},
        {"key": "KM", "header": "Km de red", "kind": "input", "width": 9, "fmt": FMT_DEC, "dv": ("dec", 0, 1e6),
         "note": "Kilómetros de red. Solo acueducto y alcantarillado.", "na": only("Acueducto", "Alcantarillado")},
        {"key": "SOP", "header": "Soporte (radicado SUI)", "kind": "input", "width": 16, "dv": ("len", 1, 100),
         "note": "Trazabilidad: radicado SUI del reporte operativo/comercial."},
        {"key": "IPC", "header": "IPUF calculado (m³/susc-mes)", "kind": "calc", "width": 10, "fmt": FMT_DEC,
         "f": lambda r, c, i: (f'=IF(OR({c["S"]}{r}<>"Acueducto",N({c["SF"]}{r})=0,N({c["M3P"]}{r})=0),"",'
                               f'(N({c["M3P"]}{r})-N({c["M3F"]}{r}))/({c["SF"]}{r}*12))')},
        {"key": "PEC", "header": "Pérdidas calculadas (1 − fact./prod.)", "kind": "calc", "width": 10, "fmt": FMT_PCT,
         "f": lambda r, c, i: f'=IF(OR({c["S"]}{r}<>"Acueducto",N({c["M3P"]}{r})=0),"",1-N({c["M3F"]}{r})/{c["M3P"]}{r})'},
    ]
    acu = lambda c, r: f'{c["S"]}{r}<>"Acueducto"'

    def req_f(r, c, i):
        s = srv(i)
        need = {"Acueducto": ["SF", "SA", "M3P", "M3F", "CNT", "IRCA", "PER"],
                "Alcantarillado": ["SF", "SA", "M3F", "KM"], "Aseo": ["SF", "SA", "TON"]}[s]
        conds = ",".join(f'{c[k]}{r}=""' for k in need)
        return f'=IF(COUNTA({c["SF"]}{r}:{c["SOP"]}{r})-COUNTIF({c["SF"]}{r}:{c["SOP"]}{r},"N/A")=0,"",IF(OR({conds}),"H-M7-07",""))'

    cols += [
        check_col("C1", "H-M7-01", "Fact. > prod.",
                  lambda r, c, i: f'=IF(OR({acu(c, r)},N({c["M3P"]}{r})=0),"",IF(N({c["M3F"]}{r})>{c["M3P"]}{r},"H-M7-01",""))'),
        check_col("C2", "H-M7-02", "Activos > fact.",
                  lambda r, c, i: f'=IF(OR({c["SF"]}{r}="",{c["SA"]}{r}=""),"",IF({c["SA"]}{r}>{c["SF"]}{r},"H-M7-02",""))'),
        check_col("C3", "H-M7-03", "IPUF > estándar",
                  lambda r, c, i: f'=IF({c["IPC"]}{r}="","",IF({c["IPC"]}{r}>P_IPUF_MAX,"H-M7-03",""))'),
        check_col("C4", "H-M7-04", "Pérdidas ≠ calc.",
                  lambda r, c, i: (f'=IF(OR({acu(c, r)},{c["PEC"]}{r}="",{c["PER"]}{r}=""),"",IF(ABS({c["PER"]}{r}-{c["PEC"]}{r})>'
                                   f'P_PERD_DIF,"H-M7-04",""))')),
        check_col("C5", "H-M7-05", "IRCA con riesgo",
                  lambda r, c, i: f'=IF(OR({acu(c, r)},{c["IRCA"]}{r}=""),"",IF({c["IRCA"]}{r}>P_IRCA_MAX,"H-M7-05",""))'),
        check_col("C6", "H-M7-06", "Continuidad baja",
                  lambda r, c, i: f'=IF(OR({acu(c, r)},{c["CNT"]}{r}=""),"",IF({c["CNT"]}{r}<P_CONT_MIN,"H-M7-06",""))'),
        check_col("C7", "H-M7-07", "Incompleto", req_f),
        check_col("C8", "H-M7-08", "IPUF rep. ≠ calc.",
                  lambda r, c, i: (f'=IF(OR({acu(c, r)},{c["IPC"]}{r}="",{c["IPR"]}{r}=""),"",IF({rel_diff(c["IPR"] + str(r), c["IPC"] + str(r), "P_TOL_CRUCE")},'
                                   f'"H-M7-08",""))')),
    ]
    ch = [(f"C{k}", f"H-M7-0{k}") for k in range(1, 9)]
    cols.append({"key": "SEM", "header": "Semáforo", "kind": "sem", "width": 10,
                 "f": lambda r, c, i: sem_formula(
                     r, c, f'COUNTA({c["SF"]}{r}:{c["SOP"]}{r})-COUNTIF({c["SF"]}{r}:{c["SOP"]}{r},"N/A")=0', ch)})
    title_block(ctx, ws, "M7 – DATOS OPERATIVOS",
                "Una fila por servicio y vigencia. Las casillas grises 'N/A' no aplican al servicio y están bloqueadas. "
                "Verificaciones: m³ facturados ≤ producidos; activos ≤ facturados; IPUF ≤ 6; IRCA; continuidad; pérdidas.",
                len(cols))
    c = build_table(ctx, ws, hr, fr, len(comb), cols)
    lr = fr + len(comb) - 1
    for k, code in ch:
        ctx.src[code] = {"sheet": "M7_OPERATIVOS", "code": f"${c[k]}${fr}:${c[k]}${lr}",
                         "serv": f"${c['S']}${fr}:${c['S']}${lr}", "vig": f"${c['V']}${fr}:${c['V']}${lr}"}
    ctx.reg["m7"] = {"c": c, "rows": {k: fr + i for i, k in enumerate(comb)}, "first": fr, "last": lr}
    ws.freeze_panes = ws[f"D{fr}"]
    protect(ws)


# ---------------------------------------------------------------------------
# M8 – RESULTADOS Y HALLAZGOS
# ---------------------------------------------------------------------------
SCOPE = {"M0": ["General"], "M1": SERVICIOS, "M2": SERVICIOS, "M3": SERVICIOS, "M4": SERV_EEFF, "M5": SERV_EEFF,
         "M6": ["Aseo"], "M7": SERVICIOS, "Cruces": SERVICIOS, "Completitud": SERVICIOS}
SCOPE_CODE = {"H-M2-01": SERV_AA, "H-M2-02": SERV_AA, "H-M2-03": SERV_AA, "H-M4-05": ["Consolidado"],
              "H-M7-01": ["Acueducto"], "H-M7-03": ["Acueducto"], "H-M7-04": ["Acueducto"], "H-M7-05": ["Acueducto"],
              "H-M7-06": ["Acueducto"], "H-M7-08": ["Acueducto"], "H-X-04": ["Aseo"], "H-X-05": ["Aseo"]}


def build_m8(ctx):
    wb = ctx.wb
    ws = wb.create_sheet("M8_RESULTADOS")
    ws.sheet_properties.tabColor = VERDE_INST
    title_block(ctx, ws, "M8 – RESULTADOS Y HALLAZGOS (100 % calculado)",
                "Panel de control: conclusión de prevalidez, semáforo por módulo y servicio, hallazgos presentados, "
                "catálogo con ocurrencias por vigencia, completitud y cruces entre módulos.", 16)
    set_widths(ws, {"A": 24, "B": 26, "C": 14, "D": 46, "E": 36, "F": 10, "G": 36, "H": 10, "I": 8, "J": 8, "K": 8,
                    "L": 8, "M": 8, "N": 16, "O": 9, "P": 4})
    m0, m1, m2a, m2c, m3, m4, m4s, m6, m7 = (ctx.reg[k] for k in ("m0", "m1", "m2a", "m2c", "m3", "m4", "m4sum",
                                                                  "m6", "m7"))
    hdr = lambda r, col, text, fill=FILL_HDR: _hdr(ws, r, col, text, fill)

    # ---------- listas de filas ----------
    # Completitud
    comp_rows = []
    for s in SERVICIOS:
        for v in VIGENCIAS:
            comp_rows.append(("M1", s, v, None))
            if s in SERV_AA:
                comp_rows.append(("M2-2A", s, v, None))
            comp_rows.append(("M2-2C", s, v, None))
            comp_rows.append(("M3", s, v, None))
            if s == "Aseo":
                comp_rows.append(("M6", s, v, None))
            comp_rows.append(("M7", s, v, None))
        for p in PERIODOS:
            comp_rows.append(("M4", s, int(p[0][:4]), p[0]))
    # Cruces
    cru_rows = []
    for code in ("H-X-01", "H-X-02", "H-X-03"):
        for s in SERVICIOS:
            for v in VIGENCIAS:
                cru_rows.append((code, s, v))
    for code in ("H-X-04", "H-X-05"):
        for v in VIGENCIAS:
            cru_rows.append((code, "Aseo", v))
    for s in SERVICIOS:
        cru_rows.append(("H-X-06", s, None))
    # Hallazgos (código × servicio)
    hal_rows = []
    for cod in CATALOGO:
        code, mod = cod[0], cod[1]
        for s in SCOPE_CODE.get(code, SCOPE[mod]):
            hal_rows.append((code, mod, s))
    modules = ["M0", "M1", "M2", "M3", "M4", "M5", "M6", "M7", "Cruces", "Completitud"]

    # ---------- posiciones ----------
    r_id = 5
    r_conc = 10
    r_mat = 16
    r_pres_h = r_mat + len(modules) + 4
    r_pres = r_pres_h + 1
    r_hal_h = r_pres + len(hal_rows) + 3
    r_hal = r_hal_h + 1
    r_comp_h = r_hal + len(hal_rows) + 3
    r_comp = r_comp_h + 1
    r_cru_h = r_comp + len(comp_rows) + 3
    r_cru = r_cru_h + 1
    H_last = r_hal + len(hal_rows) - 1
    C_last = r_comp + len(comp_rows) - 1
    X_last = r_cru + len(cru_rows) - 1
    HR = lambda col: f"${col}${r_hal}:${col}${H_last}"
    CR = lambda col: f"${col}${r_comp}:${col}${C_last}"
    XR = lambda col: f"${col}${r_cru}:${col}${X_last}"

    # ---------- A. Identificación ----------
    ws[f"A{r_id - 1}"] = "A. IDENTIFICACIÓN"
    ws[f"A{r_id - 1}"].font = font(12, True, VERDE_INST)
    items = [("NIT", f'=IF(M0_NIT="","(sin diligenciar)",M0_NIT&"-"&{m0["DV"]})'.replace(m0["DV"], "M0_IDENTIFICACION!" + m0["DV"])),
             ("Razón social", '=IF(M0_RAZON="","(sin diligenciar)",M0_RAZON)'),
             ("Fecha de corte", '=IF(M0_FCORTE="","(sin diligenciar)",M0_FCORTE)'),
             ("Clasificación aplicada", "=M0_CLASIF_APL")]
    for i, (lab, f) in enumerate(items):
        r = r_id + i
        ws[f"A{r}"] = lab
        style_label(ws[f"A{r}"])
        ws.merge_cells(f"B{r}:D{r}")
        ws[f"B{r}"] = f
        style_calc(ws[f"B{r}"], FMT_DATE if lab == "Fecha de corte" else None, bold=True)
        for col in "CD":
            ws[f"{col}{r}"].border = BORDER
            ws[f"{col}{r}"].protection = LOCK

    # ---------- B. Conclusión ----------
    ws[f"A{r_conc - 1}"] = "B. CONCLUSIÓN DE PREVALIDEZ"
    ws[f"A{r_conc - 1}"].font = font(12, True, VERDE_INST)
    ws[f"A{r_conc}"] = "Hallazgos severidad Alta"
    ws[f"A{r_conc + 1}"] = "Hallazgos severidad Media"
    ws[f"A{r_conc + 2}"] = "Hallazgos severidad Baja"
    for k, sev in enumerate(["Alta", "Media", "Baja"]):
        r = r_conc + k
        style_label(ws[f"A{r}"])
        ws[f"B{r}"] = f'=SUMIFS({HR("H")},{HR("F")},"{sev}")'
        style_calc(ws[f"B{r}"], "#,##0", bold=True)
    ws.merge_cells(f"D{r_conc}:G{r_conc + 2}")
    cc = ws[f"D{r_conc}"]
    cc.value = (f'=IF(M0_NIT="","SIN INFORMACIÓN – ARCHIVO SIN DILIGENCIAR",IF(B{r_conc}>0,"RECHAZADO",'
                f'IF(B{r_conc + 1}+B{r_conc + 2}>0,"CON OBSERVACIONES","APROBADO")))')
    style_calc(cc, bold=True)
    cc.font = font(20, True)
    cc.alignment = CENTER
    sem_cf(ws, f"D{r_conc}:G{r_conc + 2}")
    ws[f"C{r_conc}"] = "Conclusión →"
    ws[f"C{r_conc}"].font = font(10, True)
    ws[f"A{r_conc + 3}"] = ("Regla: RECHAZADO si existe al menos un hallazgo de severidad Alta; CON OBSERVACIONES si solo "
                            "existen hallazgos Media o Baja; APROBADO si no hay hallazgos. La prevalidez no sustituye el "
                            "análisis de fondo (CP art. 267; Ley 610/2000; Ley 1474/2011).")
    ws[f"A{r_conc + 3}"].font = font(8, italic=True)

    # ---------- C. Semáforo por módulo y servicio ----------
    ws[f"A{r_mat - 1}"] = "C. SEMÁFORO POR MÓDULO Y SERVICIO"
    ws[f"A{r_mat - 1}"].font = font(12, True, VERDE_INST)
    mcols = [("Acueducto", ["Acueducto"]), ("Alcantarillado", ["Alcantarillado"]), ("Aseo", ["Aseo"]),
             ("General / Consolidado", ["General", "Consolidado"])]
    hdr(r_mat, "A", "Módulo")
    hdr(r_mat, "B", "Nombre")
    for j, (lab, _) in enumerate(mcols):
        hdr(r_mat, CL(3 + j), lab)
    hdr(r_mat, "G", "Alta / Media / Baja (total módulo)")
    mod_names = {"M0": "Identificación", "M1": "Presupuesto", "M2": "Tarifas", "M3": "Subsidios y contribuciones",
                 "M4": "Estados financieros", "M5": "Indicadores financieros", "M6": "Tarifa de aseo",
                 "M7": "Datos operativos", "Cruces": "Consistencia entre módulos", "Completitud": "Completitud"}

    def presence(mod, servs):
        s = servs[0]
        if mod == "M0":
            return f'COUNTA({ctx.reg["m0_input_range"]})'
        if mod == "M1":
            return f'COUNTIFS(M1_PRESUPUESTO!${m1["c"]["S"]}${m1["first"]}:${m1["c"]["S"]}${m1["last"]},"{s}",M1_PRESUPUESTO!${m1["c"]["INI"]}${m1["first"]}:${m1["c"]["INI"]}${m1["last"]},"<>")'
        if mod == "M2":
            return f'COUNTIFS(M2_TARIFAS!${m2c["c"]["S"]}${m2c["first"]}:${m2c["c"]["S"]}${m2c["last"]},"{s}",M2_TARIFAS!${m2c["c"]["CFP"]}${m2c["first"]}:${m2c["c"]["CFP"]}${m2c["last"]},"<>")'
        if mod == "M3":
            return f'COUNTIFS(M3_SUBSIDIOS!${m3["c"]["S"]}${m3["first"]}:${m3["c"]["S"]}${m3["last"]},"{s}",M3_SUBSIDIOS!${m3["c"]["SUS"]}${m3["first"]}:${m3["c"]["SUS"]}${m3["last"]},"<>")'
        if mod in ("M4", "M5"):
            s = "Consolidado" if s == "General" else s
            return f'COUNTIF(M4_EEFF!${m4["c"]["S"]}${m4["first"]}:${m4["c"]["S"]}${m4["last"]},"{s}")'
        if mod == "M6":
            return f'COUNT(M6_ASEO!${m6["c"]["CCS"]}${m6["first"]}:${m6["c"]["KMB"]}${m6["last"]})'
        if mod == "M7":
            return f'COUNTIFS(M7_OPERATIVOS!${m7["c"]["S"]}${m7["first"]}:${m7["c"]["S"]}${m7["last"]},"{s}",M7_OPERATIVOS!${m7["c"]["SF"]}${m7["first"]}:${m7["c"]["SF"]}${m7["last"]},"<>")'
        return "1"

    for i, mod in enumerate(modules):
        r = r_mat + 1 + i
        ws[f"A{r}"] = mod
        style_label(ws[f"A{r}"])
        ws[f"B{r}"] = mod_names[mod]
        style_label(ws[f"B{r}"])
        scope = set(SCOPE[mod]) | {s for code, sc in SCOPE_CODE.items() if CAT[code][1] == mod for s in sc}
        for j, (lab, servs) in enumerate(mcols):
            cell = ws[f"{CL(3 + j)}{r}"]
            sv = [s for s in servs if s in scope]
            if not sv:
                cell.value = "N/A"
            else:
                alta = "+".join(f'SUMIFS({HR("H")},{HR("B")},"{mod}",{HR("C")},"{s}",{HR("F")},"Alta")' for s in sv)
                otra = "+".join(f'SUMIFS({HR("H")},{HR("B")},"{mod}",{HR("C")},"{s}",{HR("F")},"<>Alta")' for s in sv)
                cell.value = (f'=IF({presence(mod, sv)}=0,"SIN DATOS",IF({alta}>0,"ROJO",IF({otra}>0,"AMARILLO","VERDE")))')
            style_calc(cell, bold=True)
            cell.alignment = CENTER
        ws[f"G{r}"] = (f'=SUMIFS({HR("H")},{HR("B")},A{r},{HR("F")},"Alta")&" / "&SUMIFS({HR("H")},{HR("B")},A{r},'
                       f'{HR("F")},"Media")&" / "&SUMIFS({HR("H")},{HR("B")},A{r},{HR("F")},"Baja")')
        style_calc(ws[f"G{r}"])
        ws[f"G{r}"].alignment = CENTER
    sem_cf(ws, f"C{r_mat + 1}:F{r_mat + len(modules)}")
    ws[f"A{r_mat + len(modules) + 1}"] = ("SIN DATOS: el módulo no tiene registros para el servicio (ver completitud). "
                                          "N/A: el módulo no aplica al servicio.")
    ws[f"A{r_mat + len(modules) + 1}"].font = font(8, italic=True)

    # ---------- F. Catálogo con ocurrencias (se escribe antes que D para tener referencias) ----------
    ws[f"A{r_hal_h - 1}"] = ("E. TABLA DE HALLAZGOS: CATÁLOGO × SERVICIO CON OCURRENCIAS POR VIGENCIA (calculada)")
    ws[f"A{r_hal_h - 1}"].font = font(12, True, VERDE_INST)
    heads = ["Código", "Módulo", "Servicio", "Descripción", "Norma incumplida", "Severidad", "Acción requerida",
             "Ocurrencias", "2022", "2023", "2024", "2025", "2026", "Vigencias afectadas", "Correlativo"]
    for j, h in enumerate(heads):
        hdr(r_hal_h, CL(1 + j), h)
    for i, (code, mod, s) in enumerate(hal_rows):
        r = r_hal + i
        cat = CAT[code]
        vals = [code, mod, s, cat[3], cat[5], cat[6], cat[7]]
        for j, v in enumerate(vals):
            cc = ws.cell(row=r, column=1 + j, value=v)
            style_label(cc)
            cc.alignment = WRAP
            cc.font = font(8)
        src = ctx.src.get(code)
        if src is None:
            # completitud / cruces: se cuentan en las tablas de M8
            if mod == "Completitud":
                src = {"sheet": None, "code": CR("H"), "serv": CR("B"), "vig": CR("C")}
            else:
                src = {"sheet": None, "code": XR("I"), "serv": XR("C"), "vig": XR("D")}
        if "cell" in src:
            ws[f"H{r}"] = f"={src['cell']}"
            for k in range(5):
                ws[f"{CL(9 + k)}{r}"] = '="—"'
        else:
            pre = f"{src['sheet']}!" if src["sheet"] else ""
            base = f'{pre}{src["code"]},"{code}",{pre}{src["serv"]},"{s}"'
            ws[f"H{r}"] = f"=COUNTIFS({base})"
            for k, v in enumerate(VIGENCIAS):
                ws[f"{CL(9 + k)}{r}"] = f'=COUNTIFS({base},{pre}{src["vig"]},{v})'
        for k in range(6):
            style_calc(ws[f"{CL(8 + k)}{r}"], "0;-0;\"\"")
            ws[f"{CL(8 + k)}{r}"].alignment = CENTER
        ws[f"N{r}"] = ('=IF(H{r}=0,"",IF(I{r}="—","No aplica",TRIM(IF(N(I{r})>0,"2022 ","")&IF(N(J{r})>0,"2023 ","")&'
                       'IF(N(K{r})>0,"2024 ","")&IF(N(L{r})>0,"2025 ","")&IF(N(M{r})>0,"2026",""))))').format(r=r)
        style_calc(ws[f"N{r}"])
        ws[f"O{r}"] = f'=IF(H{r}>0,COUNTIF($H${r_hal}:H{r},">0"),"")'
        style_calc(ws[f"O{r}"], "0")
    ws.conditional_formatting.add(f"A{r_hal}:O{H_last}", FormulaRule(
        formula=[f"$H{r_hal}>0"], fill=PatternFill("solid", fgColor="FCE4D6")))
    ws.conditional_formatting.add(f"F{r_hal}:F{H_last}", CellIsRule(operator="equal", formula=['"Alta"'],
                                  font=Font(name=FN, color="C00000", bold=True)))
    ws.auto_filter.ref = f"A{r_hal_h}:O{H_last}"

    # ---------- D. Hallazgos presentados (lista compacta) ----------
    ws[f"A{r_pres_h - 1}"] = ("D. HALLAZGOS PRESENTADOS (lista compacta generada automáticamente a partir de la tabla E)")
    ws[f"A{r_pres_h - 1}"].font = font(12, True, VERDE_INST)
    pheads = ["N°", "Código", "Módulo", "Descripción", "Norma incumplida", "Severidad", "Acción requerida",
              "Ocurrencias", "Servicio", "", "", "", "", "Vigencias afectadas"]
    for j, h in enumerate(pheads):
        if h:
            hdr(r_pres_h, CL(1 + j), h)
    srcmap = {"B": "A", "C": "B", "D": "D", "E": "E", "F": "F", "G": "G", "H": "H", "I": "C", "N": "N"}
    for i in range(len(hal_rows)):
        r = r_pres + i
        ws[f"A{r}"] = f'=IF({i + 1}>MAX({HR("O")}),"",{i + 1})'
        style_calc(ws[f"A{r}"], "0")
        for dst, srcc in srcmap.items():
            ws[f"{dst}{r}"] = f'=IF($A{r}="","",INDEX({HR(srcc)},MATCH($A{r},{HR("O")},0)))'
            style_calc(ws[f"{dst}{r}"])
            ws[f"{dst}{r}"].alignment = WRAP
            ws[f"{dst}{r}"].font = font(8)
    ws.conditional_formatting.add(f"F{r_pres}:F{r_pres + len(hal_rows) - 1}", CellIsRule(
        operator="equal", formula=['"Alta"'], fill=PatternFill("solid", fgColor="C00000"),
        font=Font(name=FN, color="FFFFFF", bold=True)))
    ws.conditional_formatting.add(f"F{r_pres}:F{r_pres + len(hal_rows) - 1}", CellIsRule(
        operator="equal", formula=['"Media"'], fill=PatternFill("solid", fgColor="FFC000")))
    ws.conditional_formatting.add(f"F{r_pres}:F{r_pres + len(hal_rows) - 1}", CellIsRule(
        operator="equal", formula=['"Baja"'], fill=PatternFill("solid", fgColor="FFF2CC")))

    # ---------- F. Completitud ----------
    ws[f"A{r_comp_h - 1}"] = "F. CONTROL DE COMPLETITUD (servicios prestados × módulo × vigencia/periodo)"
    ws[f"A{r_comp_h - 1}"].font = font(12, True, VERDE_INST)
    for j, h in enumerate(["Módulo", "Servicio", "Vigencia", "Periodo", "Registros", "¿Presta? (M0)", "Estado",
                           "Código"]):
        hdr(r_comp_h, CL(1 + j), h)
    presta = {"Acueducto": "M0_PRESTA_ACU", "Alcantarillado": "M0_PRESTA_ALC", "Aseo": "M0_PRESTA_ASE"}

    def cnt_mod(mod, s, v, p):
        if mod == "M1":
            c_, f_, l_ = m1["c"], m1["first"], m1["last"]
            return (f'COUNTIFS(M1_PRESUPUESTO!${c_["S"]}${f_}:${c_["S"]}${l_},"{s}",M1_PRESUPUESTO!${c_["V"]}${f_}:'
                    f'${c_["V"]}${l_},{v},M1_PRESUPUESTO!${c_["INI"]}${f_}:${c_["INI"]}${l_},"<>")')
        if mod == "M2-2A":
            c_, r_ = m2a["c"], m2a["rows"][(s, v)]
            return f'COUNT(M2_TARIFAS!{c_["CMA"]}{r_}:{c_["CC"]}{r_})'
        if mod == "M2-2C":
            c_, f_, l_ = m2c["c"], m2c["first"], m2c["last"]
            return (f'COUNTIFS(M2_TARIFAS!${c_["S"]}${f_}:${c_["S"]}${l_},"{s}",M2_TARIFAS!${c_["V"]}${f_}:'
                    f'${c_["V"]}${l_},{v},M2_TARIFAS!${c_["CFP"]}${f_}:${c_["CFP"]}${l_},"<>")')
        if mod == "M3":
            c_, f_, l_ = m3["c"], m3["first"], m3["last"]
            return (f'COUNTIFS(M3_SUBSIDIOS!${c_["S"]}${f_}:${c_["S"]}${l_},"{s}",M3_SUBSIDIOS!${c_["V"]}${f_}:'
                    f'${c_["V"]}${l_},{v},M3_SUBSIDIOS!${c_["SUS"]}${f_}:${c_["SUS"]}${l_},"<>")')
        if mod == "M6":
            c_, r_ = m6["c"], m6["rows"][v]
            return f'COUNT(M6_ASEO!{c_["CCS"]}{r_}:{c_["KMB"]}{r_})'
        if mod == "M7":
            c_, r_ = m7["c"], m7["rows"][(s, v)]
            return f'COUNTA(M7_OPERATIVOS!{c_["SF"]}{r_}:{c_["SOP"]}{r_})-COUNTIF(M7_OPERATIVOS!{c_["SF"]}{r_}:{c_["SOP"]}{r_},"N/A")'
        if mod == "M4":
            c_, r_ = m4s["c"], m4s["rows"][(s, p)]
            return f'M4_EEFF!{c_["REG"]}{r_}'

    for i, (mod, s, v, p) in enumerate(comp_rows):
        r = r_comp + i
        for col, val in zip("ABCD", [mod, s, v, p if p else str(v)]):
            ws[f"{col}{r}"] = val
            style_label(ws[f"{col}{r}"], FMT_YEAR if col == "C" else None)
        ws[f"E{r}"] = f"={cnt_mod(mod, s, v, p)}"
        style_calc(ws[f"E{r}"], "0")
        ws[f"F{r}"] = f'=IF({presta[s]}="","(sin definir)",{presta[s]})'
        style_calc(ws[f"F{r}"])
        if p:
            fin = f'INDEX(P_PER_FIN,MATCH(D{r},L_PERIODOS,0))'
            exig = f'OR(M0_FCORTE="",{fin}<=M0_FCORTE)'
            code = "H-C-02" if p in ("2026-MAR", "2026-JUN") else "H-C-01"
        else:
            exig = f'OR(M0_FCORTE="",C{r}<=YEAR(M0_FCORTE))'
            code = "H-C-01"
        ws[f"G{r}"] = f'=IF(F{r}="No","NO APLICA",IF(NOT({exig}),"NO EXIGIBLE",IF(E{r}>0,"OK","FALTA")))'
        style_calc(ws[f"G{r}"], bold=True)
        ws[f"H{r}"] = f'=IF(G{r}="FALTA","{code}","")'
        style_calc(ws[f"H{r}"])
    sem_cf(ws, f"G{r_comp}:G{C_last}")
    chk_cf(ws, f"H{r_comp}:H{C_last}", f"H{r_comp}")

    # ---------- G. Cruces ----------
    ws[f"A{r_cru_h - 1}"] = "G. CRUCES DE CONSISTENCIA ENTRE MÓDULOS (presupuesto vs. subsidios vs. EEFF vs. operativos)"
    ws[f"A{r_cru_h - 1}"].font = font(12, True, VERDE_INST)
    for j, h in enumerate(["Código", "Cruce", "Servicio", "Vigencia", "Valor A", "Valor B", "Diferencia (A − B)",
                           "Estado", "Código hallazgo"]):
        hdr(r_cru_h, CL(1 + j), h)
    m1c, m1f, m1l = m1["c"], m1["first"], m1["last"]
    M1R = lambda k: f'M1_PRESUPUESTO!${m1c[k]}${m1f}:${m1c[k]}${m1l}'
    m3d = ctx.reg["m3sum"]
    m7c = m7["c"]
    labels = {"H-X-01": "A: Σ contribuciones M3 | B: recaudo rubro Contribuciones M1",
              "H-X-02": "A: déficit (subsidios − contribuciones) M3 | B: recaudo rubro Subsidios M1",
              "H-X-03": "A: recaudo ingresos tarifarios M1 | B: ingresos operacionales M4 (DIC)",
              "H-X-04": "A: toneladas dispuestas M7 | B: toneladas dispuestas M6",
              "H-X-05": "A: suscriptores facturados M7 | B: suscriptores M6",
              "H-X-06": "A: suscriptores M0 | B: suscriptores facturados M7 (año de corte)"}
    for i, (code, s, v) in enumerate(cru_rows):
        r = r_cru + i
        ws[f"A{r}"], ws[f"B{r}"], ws[f"C{r}"] = code, labels[code], s
        for col in "ABC":
            style_label(ws[f"{col}{r}"])
        ws[f"B{r}"].font = font(8)
        if v is None:
            ws[f"D{r}"] = '=IF(M0_FCORTE="","",YEAR(M0_FCORTE))'
            style_calc(ws[f"D{r}"], FMT_YEAR)
        else:
            ws[f"D{r}"] = v
            style_label(ws[f"D{r}"], FMT_YEAR)
        rub = lambda rb: f'SUMIFS({M1R("PAG")},{M1R("S")},C{r},{M1R("V")},D{r},{M1R("R")},"{rb}")'
        if code in ("H-X-01", "H-X-02"):
            mr = m3d["rows"][(s, v)]
            dd = m3d["c"]
            if code == "H-X-01":
                A = f'M3_SUBSIDIOS!{dd["CTB"]}{mr}'
                B = rub(R_CONTR)
                est = (f'IF(AND(E{r}=0,F{r}=0),"SIN DATOS",IF(ABS(E{r}-F{r})>P_TOL_CRUCE*MAX(ABS(E{r}),1),"ALERTA","OK"))')
            else:
                A = f'MAX(0,M3_SUBSIDIOS!{dd["SUB"]}{mr}-M3_SUBSIDIOS!{dd["CTB"]}{mr})'
                B = rub(R_SUBS)
                est = f'IF(E{r}=0,"OK",IF(F{r}*(1+P_TOL_CRUCE)<E{r},"ALERTA","OK"))'
        elif code == "H-X-03":
            A = rub(R_TARIF)
            B = f'M4_EEFF!{m4s["c"]["ING"]}{m4s["rows"][(s, f"{v}-DIC")]}'
            est = f'IF(OR(E{r}=0,F{r}=0),"SIN DATOS",IF(ABS(E{r}-F{r})>P_TOL_ING*ABS(F{r}),"ALERTA","OK"))'
        elif code in ("H-X-04", "H-X-05"):
            r7 = m7["rows"][("Aseo", v)]
            r6 = m6["rows"][v]
            if code == "H-X-04":
                A, B = f'N(M7_OPERATIVOS!{m7c["TON"]}{r7})', f'N(M6_ASEO!{m6["c"]["TOND"]}{r6})'
            else:
                A, B = f'N(M7_OPERATIVOS!{m7c["SF"]}{r7})', f'N(M6_ASEO!{m6["c"]["SUS"]}{r6})'
            est = f'IF(OR(E{r}=0,F{r}=0),"SIN DATOS",IF(ABS(E{r}-F{r})>P_TOL_ARIT*MAX(ABS(F{r}),1),"ALERTA","OK"))'
        else:
            A = {"Acueducto": "N(M0_SUSC_ACU)", "Alcantarillado": "N(M0_SUSC_ALC)", "Aseo": "N(M0_SUSC_ASE)"}[s]
            B = (f'IF(D{r}="",0,SUMIFS(M7_OPERATIVOS!${m7c["SF"]}${m7["first"]}:${m7c["SF"]}${m7["last"]},'
                 f'M7_OPERATIVOS!${m7c["S"]}${m7["first"]}:${m7c["S"]}${m7["last"]},C{r},'
                 f'M7_OPERATIVOS!${m7c["V"]}${m7["first"]}:${m7c["V"]}${m7["last"]},D{r}))')
            est = f'IF(OR(E{r}=0,F{r}=0),"SIN DATOS",IF(ABS(E{r}-F{r})>P_TOL_SUSC*ABS(F{r}),"ALERTA","OK"))'
        ws[f"E{r}"] = f"={A}"
        ws[f"F{r}"] = f"={B}"
        ws[f"G{r}"] = f"=E{r}-F{r}"
        ws[f"H{r}"] = f"={est}"
        ws[f"I{r}"] = f'=IF(H{r}="ALERTA","{code}","")'
        for col in "EFG":
            style_calc(ws[f"{col}{r}"], FMT_MON)
        style_calc(ws[f"H{r}"], bold=True)
        style_calc(ws[f"I{r}"])
    sem_cf(ws, f"H{r_cru}:H{X_last}")
    chk_cf(ws, f"I{r_cru}:I{X_last}", f"I{r_cru}")
    ws.freeze_panes = "A5"
    protect(ws, autofilter=True)
    ctx.reg["m8"] = {"conc": f"D{r_conc}", "alta": f"B{r_conc}", "media": f"B{r_conc + 1}", "baja": f"B{r_conc + 2}",
                     "hal": (r_hal, H_last), "pres": r_pres}


def _hdr(ws, r, col, text, fill):
    cc = ws[f"{col}{r}"]
    cc.value = text
    cc.font = font(9, True, "FFFFFF")
    cc.fill = fill
    cc.alignment = CENTER
    cc.border = BORDER
    cc.protection = LOCK


# ---------------------------------------------------------------------------
# CATÁLOGO DE REGLAS (bloqueado)
# ---------------------------------------------------------------------------
def build_catalogo(ctx):
    ws = ctx.wb.create_sheet("CATALOGO_REGLAS")
    ws.sheet_properties.tabColor = VERDE_OSC
    title_block(ctx, ws, "CATÁLOGO DE REGLAS DE PREVALIDACIÓN Y CÓDIGOS DE HALLAZGO",
                "Cada regla es una fórmula nativa ubicada en la columna indicada. Severidad: Alta → ROJO (rechaza); "
                "Media/Baja → AMARILLO (observación).", 9)
    heads = ["Código", "Módulo", "Tipo de regla", "Descripción", "Lógica / fórmula", "Norma asociada", "Severidad",
             "Acción requerida", "Ubicación de la regla"]
    widths = [10, 11, 13, 44, 50, 44, 10, 40, 34]
    for j, (h, w) in enumerate(zip(heads, widths)):
        _hdr(ws, 5, CL(1 + j), h, FILL_HDR)
        ws.column_dimensions[CL(1 + j)].width = w
    for i, cat in enumerate(CATALOGO):
        r = 6 + i
        src = ctx.src.get(cat[0])
        if src is None:
            loc = "M8_RESULTADOS – " + ("tabla F (completitud)" if cat[1] == "Completitud" else "tabla G (cruces)")
        elif "cell" in src:
            loc = src["cell"].replace("$", "")
        else:
            loc = f'{src["sheet"]}!{src["code"].replace("$", "")}'
        for j, v in enumerate(list(cat) + [loc]):
            cc = ws.cell(row=r, column=1 + j, value=v)
            style_label(cc)
            cc.alignment = WRAP
            cc.font = font(8)
    lr = 5 + len(CATALOGO)
    ws.conditional_formatting.add(f"G6:G{lr}", CellIsRule(operator="equal", formula=['"Alta"'],
                                  fill=PatternFill("solid", fgColor="C00000"), font=Font(name=FN, color="FFFFFF", bold=True)))
    ws.conditional_formatting.add(f"G6:G{lr}", CellIsRule(operator="equal", formula=['"Media"'],
                                  fill=PatternFill("solid", fgColor="FFC000")))
    ws.conditional_formatting.add(f"G6:G{lr}", CellIsRule(operator="equal", formula=['"Baja"'],
                                  fill=PatternFill("solid", fgColor="FFF2CC")))
    ws.auto_filter.ref = f"A5:I{lr}"
    r = lr + 2
    ws[f"A{r}"] = "TIPOS DE REGLA"
    ws[f"A{r}"].font = font(12, True, VERDE_INST)
    tipos = [("Aritmética", "Cuadres, sumas e igualdades contables y tarifarias."),
             ("Regulatoria", "Topes de subsidios, factores de contribución, estándares de indicadores y componentes tarifarios."),
             ("Consistencia", "Presupuesto vs. ejecución vs. estados financieros vs. tarifas vs. SUI y datos operativos."),
             ("Completitud", "Campos obligatorios, vigencias faltantes y servicios sin información."),
             ("Trazabilidad", "Asociación de cada dato con su soporte: acto administrativo, certificación o radicado SUI.")]
    for i, (t, dsc) in enumerate(tipos):
        ws[f"A{r + 1 + i}"] = t
        ws[f"B{r + 1 + i}"] = dsc
        ws[f"A{r + 1 + i}"].font = font(9, True)
        ws[f"B{r + 1 + i}"].font = font(9)
    ws.freeze_panes = "B6"
    protect(ws, autofilter=True)


# ---------------------------------------------------------------------------
# INSTRUCTIVO
# ---------------------------------------------------------------------------
def build_instructivo(ctx):
    ws = ctx.wb.create_sheet("0_INSTRUCTIVO", 0)
    ws.sheet_properties.tabColor = VERDE_OSC
    title_block(ctx, ws, "HOJA 0 – INSTRUCTIVO", f"Versión {VERSION}. Archivo cerrado: solo las casillas amarillas son editables.", 4)
    set_widths(ws, {"A": 4, "B": 34, "C": 110, "D": 4})
    secciones = [
        ("1. OBJETO", [
            ("Propósito", "Capturar, validar y prevalidar la información preliminar de las personas prestadoras de los "
                          "servicios públicos domiciliarios de acueducto, alcantarillado y aseo (AAA), antes del análisis de "
                          "fondo de la Contraloría General de la República (CP arts. 267, 365 y 367; Ley 142/1994 art. 50; "
                          "Ley 610/2000; Ley 1474/2011)."),
            ("Alcance", "Vigencias 2022–2026, con cortes intermedios a marzo y junio de 2026 para estados financieros."),
        ]),
        ("2. USO DEL ARCHIVO", [
            ("Paso 1 – M0", "Diligencie la identificación del prestador. El DV se verifica automáticamente con el "
                            "algoritmo módulo 11 de la DIAN; la clasificación CRA se contrasta con los suscriptores."),
            ("Paso 2 – M1", "Registre los montos presupuestales en las filas pre-impresas (servicio × vigencia × rubro)."),
            ("Paso 3 – M2", "Tabla 2A: costos de referencia (CMA, CMO, CMI, CMT) y tarifa adoptada de acueducto y "
                            "alcantarillado. Tabla 2C: tarifas por segmento y factor de subsidio (−) o contribución (+)."),
            ("Paso 4 – M3", "Registre suscriptores, consumo, subsidios y contribuciones por estrato/uso y la fuente del recurso."),
            ("Paso 5 – M4", "Cargue las cuentas de los estados financieros (una fila por cuenta, servicio y periodo), "
                            "homologando cada una a un 'Concepto clave'. Registre costos y gastos en positivo. Los totales "
                            "(activo, pasivo, patrimonio, ingresos, etc.) deben cargarse con su concepto; las cuentas "
                            "auxiliares van como 'Detalle (no agrega)' para no duplicar sumas."),
            ("Paso 6 – M5", "No requiere diligenciamiento: los indicadores se calculan a partir de M4."),
            ("Paso 7 – M6", "Registre los componentes de la tarifa de aseo en $/suscriptor-mes, toneladas y frecuencias."),
            ("Paso 8 – M7", "Registre datos operativos por servicio y vigencia. Las casillas 'N/A' no aplican."),
            ("Paso 9 – M8", "Revise la conclusión de prevalidez, el semáforo, la lista de hallazgos y la completitud. "
                            "Corrija la información y verifique que el resultado se actualice."),
            ("Copiar y pegar", "Use Pegado especial → Valores para no alterar formatos ni validaciones. Si pega datos "
                               "con 'Pegar' normal, Excel puede reemplazar la validación de la celda; la CGR verificará "
                               "los datos contra las listas al recibir el archivo."),
            ("Moneda y unidades", "Pesos colombianos corrientes, sin decimales en valores contables; porcentajes como "
                                  "porcentaje (escriba 15% o 0,15); fechas dd/mm/aaaa."),
        ]),
        ("3. CONVENCIONES DE COLOR", [
            ("Amarillo claro con borde", "Casilla diligenciable (única celda desbloqueada). Al seleccionarla, aparece un "
                                         "mensaje con el tipo de dato, el formato y la norma asociada; el encabezado "
                                         "de la columna tiene una nota con la misma información."),
            ("Verde claro", "Etiqueta pre-impresa bloqueada (servicio, vigencia, rubro, segmento)."),
            ("Gris", "Cálculo automático bloqueado (fórmulas visibles para auditoría)."),
            ("Gris oscuro 'N/A'", "Casilla que no aplica al servicio; bloqueada."),
            ("Columnas H-xx", "Reglas de prevalidación: muestran el código de hallazgo cuando la regla se incumple."),
            ("Semáforo", "ROJO = hallazgo de severidad Alta; AMARILLO = Media o Baja; VERDE = sin hallazgos; "
                         "SIN DATOS = no hay registros."),
        ]),
        ("4. PROTECCIÓN Y CONTRASEÑA", [
            ("Estado del archivo", "Todas las hojas están protegidas y la estructura del libro está bloqueada: no se "
                                   "pueden agregar, eliminar, mover, ocultar/mostrar ni renombrar hojas, ni insertar o "
                                   "eliminar filas o columnas. Se permite ajustar ancho/alto de filas y columnas y usar "
                                   "autofiltros en M4, M5, M8 y el catálogo."),
            ("Contraseña de desprotección", "La contraseña de administración se entrega en el Manual de uso (documento "
                                            "aparte), exclusivamente al administrador funcional de la CGR. No se "
                                            "incluye en este libro."),
            ("Hoja oculta", "PARAMETROS contiene catálogos, topes, estándares y tolerancias. Solo el administrador puede "
                            "mostrarla (Revisar → Proteger libro → contraseña; luego Mostrar hoja)."),
            ("Advertencia técnica", "La protección de Excel impide modificaciones accidentales; no es un mecanismo "
                                    "criptográfico. La integridad del archivo recibido debe verificarse con el hash "
                                    "registrado al momento de la entrega."),
        ]),
        ("5. CATÁLOGO DE HALLAZGOS", [
            ("Ubicación", "Hoja CATALOGO_REGLAS: código, módulo, tipo de regla, descripción, lógica, norma, severidad, "
                          "acción requerida y ubicación exacta de la fórmula."),
            ("Severidad", "Alta: incumplimiento que impide la prevalidez (RECHAZADO). Media: inconsistencia que debe "
                          "subsanarse (CON OBSERVACIONES). Baja: debilidad de trazabilidad o alerta analítica."),
            ("Conclusión", "RECHAZADO si existe al menos un hallazgo Alto; CON OBSERVACIONES si solo hay Medios/Bajos; "
                           "APROBADO si no hay hallazgos."),
        ]),
        ("6. GLOSARIO", [
            ("CMA / CMO / CMI / CMT", "Costo medio de administración, de operación, de inversión y de tasas ambientales "
                                      "(Res. CRA 688/2014)."),
            ("CFT / CCS / CLUS / CBLS", "Costo fijo total; costo de comercialización por suscriptor; costo de limpieza "
                                        "urbana por suscriptor; costo de barrido y limpieza por suscriptor (Res. CRA 720/2015)."),
            ("CVNA / CRT / CDF / CTL", "Costo variable de residuos no aprovechables; recolección y transporte; "
                                       "disposición final; tratamiento de lixiviados."),
            ("CVA / VBA", "Costo variable de residuos aprovechables; valor base de remuneración del aprovechamiento."),
            ("IPUF", "Índice de pérdidas por usuario facturado (m³/suscriptor/mes) = (producido − facturado)/(suscriptores × 12)."),
            ("IANC", "Índice de agua no contabilizada = 1 − facturado/producido."),
            ("IRCA", "Índice de riesgo de la calidad del agua para consumo humano (Res. 2115/2007)."),
            ("FSRI", "Fondo de Solidaridad y Redistribución de Ingresos (Ley 142/1994 art. 89)."),
            ("SUI / XBRL", "Sistema Único de Información de la SSPD; taxonomía XBRL de reporte financiero."),
            ("SUCG", "Sistema Unificado de Costos y Gastos por actividades (Res. SSPD 1416 y 1417 de 1997)."),
            ("EBITDA", "Ingresos operacionales − costo de ventas − gastos de administración − otros gastos operacionales."),
        ]),
        ("7. FUNDAMENTO NORMATIVO", [
            ("Constitución y leyes", "CP arts. 267, 365 y 367; Ley 142/1994 (arts. 18, 50, 53, 87, 89, 90, 99, 136, 146 y 181); "
                                     "Ley 610/2000; Ley 1474/2011; Ley 1755/2015; Ley 1450/2011 art. 125."),
            ("Regulación CRA", "Res. CRA 688/2014, 735/2015, 720/2015, 751/2016, 807/2017, 825/2017, 853/2018, 858/2018, "
                               "888/2019, 906/2019, 943/2021 y 315/2005."),
            ("SSPD", "Res. SSPD 1416 y 1417 de 1997 (SUCG), 25985/2006, 3545/2012 y 20261000382725 de 2026 (XBRL)."),
            ("Decretos", "Decreto 229/2002; Decreto 1077/2015; Decreto 1575/2007 y Res. MinSalud 2115/2007 (calidad del agua)."),
            ("Nota", "Los valores de topes, factores mínimos de contribución y estándares referenciales están en la hoja "
                     "PARAMETROS y deben verificarse contra el acto vigente antes de cada ejercicio."),
        ]),
        ("8. CONFIDENCIALIDAD", [
            ("Advertencia", "La información contenida en este libro es reservada y de uso exclusivo de la Contraloría "
                            "General de la República para el ejercicio de la vigilancia y el control fiscal (CP art. 267; "
                            "Ley 1474/2011). Su divulgación no autorizada puede acarrear responsabilidades disciplinarias, "
                            "fiscales y penales. Los resultados de la prevalidación son preliminares y no constituyen "
                            "hallazgos de auditoría ni pronunciamiento de fondo."),
        ]),
    ]
    r = 5
    for titulo, items in secciones:
        ws.merge_cells(f"B{r}:C{r}")
        ws[f"B{r}"] = titulo
        ws[f"B{r}"].font = font(10, True, "FFFFFF")
        ws[f"B{r}"].fill = FILL_HDR
        r += 1
        for k, v in items:
            ws[f"B{r}"] = k
            ws[f"B{r}"].font = font(9, True)
            ws[f"B{r}"].alignment = WRAP
            ws[f"C{r}"] = v
            ws[f"C{r}"].font = font(9)
            ws[f"C{r}"].alignment = WRAP
            for col in "BC":
                ws[f"{col}{r}"].border = BORDER
            if k.startswith("Amarillo"):
                ws[f"B{r}"].fill = FILL_IN
                ws[f"B{r}"].border = BORDER_IN
            elif k == "Verde claro":
                ws[f"B{r}"].fill = FILL_LBL
            elif k == "Gris":
                ws[f"B{r}"].fill = FILL_CALC
            elif k.startswith("Gris oscuro"):
                ws[f"B{r}"].fill = FILL_NA
            ws.row_dimensions[r].height = max(15, 13 * (len(v) // 120 + 1))
            r += 1
        r += 1
    protect(ws)


# ---------------------------------------------------------------------------
# DATOS DE EJEMPLO (FICTICIOS)
# ---------------------------------------------------------------------------
def dv_nit(nit):
    w = [71, 67, 59, 53, 47, 43, 41, 37, 29, 23, 19, 17, 13, 7, 3]
    s = str(nit).zfill(15)
    t = sum(int(a) * b for a, b in zip(s, w)) % 11
    return 11 - t if t > 1 else t


def fill_example(ctx):
    wb = ctx.wb
    R = round
    # --- M0
    ws = wb["M0_IDENTIFICACION"]
    m0 = ctx.reg["m0"]
    nit = 900000001
    susc26 = {"Acueducto": 12980, "Alcantarillado": 12440, "Aseo": 13520}
    vals = {"NIT": nit, "DV": dv_nit(nit), "RAZON": "EMPRESA FICTICIA DE SERVICIOS PÚBLICOS DE PRUEBA S.A. E.S.P.",
            "SIGLA": "EFSP-PRUEBA", "NAT": "Empresa Industrial y Comercial del Estado (EICE)", "SUI": 99999,
            "RL": "NOMBRE FICTICIO DE PRUEBA", "CCRL": 1000000001, "DEPTO": "Boyacá", "MPIO": "Municipio Ficticio",
            "DANE": 15999, "CLASIF": "Grande", "P_ACU": "Sí", "S_ACU": susc26["Acueducto"], "P_ALC": "Sí",
            "S_ALC": susc26["Alcantarillado"], "P_ASE": "Sí", "S_ASE": susc26["Aseo"], "FCORTE": date(2026, 6, 30),
            "RESP": "RESPONSABLE FICTICIO", "CARGO": "Director financiero (ficticio)", "MAIL": "reporte@example.com",
            "TEL": 6010000000, "RAD": "SUI-FICTICIO-2026-0001", "FDIL": date(2026, 7, 15)}
    for k, v in vals.items():
        ws[m0[k]] = v

    # --- Suscriptores por vigencia (M7 base)
    susc = {s: {v: R(susc26[s] / (1.02 ** (2026 - v))) for v in VIGENCIAS} for s in SERVICIOS}

    # --- M2 2A costos de referencia
    ws2 = wb["M2_TARIFAS"]
    m2a = ctx.reg["m2a"]
    base_aa = {"Acueducto": (9500, 1200, 900, 30), "Alcantarillado": (4000, 700, 650, 120)}
    tar = {}
    for s in SERV_AA:
        for v in VIGENCIAS:
            g = 1.05 ** (v - 2022)
            cma, cmo, cmi, cmt = [R(x * g, 2) for x in base_aa[s]]
            cf, cc = cma, R(cmo + cmi + cmt, 2)
            tar[(s, v)] = (cf, cc)
            r = m2a["rows"][(s, v)]
            c = m2a["c"]
            row = {"MAR": MARCO_AA[0], "CMA": cma, "CMO": cmo, "CMI": cmi, "CMT": cmt, "CF": cf,
                   "CC": cc * (1.03 if (s, v) == ("Acueducto", 2025) else 1),   # error inyectado H-M2-02
                   "ACTO": f"Res. ficticia {10 + v - 2022}/{v} Junta Directiva", "FEC": date(v, 1, 15)}
            for k, val in row.items():
                ws2[f"{c[k]}{r}"] = val

    # --- M6 aseo
    ws6 = wb["M6_ASEO"]
    m6 = ctx.reg["m6"]
    aseo = {}
    for v in VIGENCIAS:
        g = 1.05 ** (v - 2022)
        ccs, clus, cbls = R(1800 * g, 2), R(1200 * g, 2), R(2500 * g, 2)
        crt, cdf, ctl = R(7000 * g, 2), R(4500 * g, 2), R(800 * g, 2)
        vba = R(1500 * g, 2)
        cft = R(ccs + clus + cbls, 2)
        cvna = R(crt + cdf + ctl, 2)
        cva = vba
        cft_rep = cft + (500 if v == 2025 else 0)  # error inyectado H-M6-01
        tarifa = R(cft_rep + cvna + cva, 2)
        s_ = susc["Aseo"][v]
        tond = R(s_ * 0.1 * 12, 1)
        aseo[v] = {"CFT": cft_rep, "VAR": R(cvna + cva, 2), "TON": tond, "SUS": s_}
        row = {"MAR": MARCO_ASEO[0], "CCS": ccs, "CLUS": clus, "CBLS": cbls, "CFT": cft_rep, "CRT": crt, "CDF": cdf,
               "CTL": ctl, "CVNA": cvna, "VBA": vba, "CVA": cva, "TAR": tarifa, "TOND": tond, "TONA": R(tond * 0.04, 1),
               "SUS": s_, "FRE": 3, "KMB": 9000 + 100 * (v - 2022), "ACTO": f"Res. ficticia aseo {v}",
               "FEC": date(v, 1, 20)}
        for k, val in row.items():
            ws6[f"{m6['c'][k]}{m6['rows'][v]}"] = val

    # --- M2 2C tarifas por segmento
    m2c = ctx.reg["m2c"]
    fac = {"Estrato 1": -0.50, "Estrato 2": -0.35, "Estrato 3": -0.12, "Estrato 4": 0, "Estrato 5": 0.50,
           "Estrato 6": 0.60, "Comercial": 0.50, "Industrial": 0.30, "Oficial": 0, "Especial": 0}
    for (s, v, g), r in m2c["rows"].items():
        if g == "Aforado":
            continue
        f = fac[g]
        if (s, v, g) == ("Acueducto", 2023, "Estrato 1"):
            f = -0.75  # error inyectado H-M2-05
        if (s, v, g) == ("Aseo", 2024, "Estrato 5"):
            f = -0.10  # error inyectado H-M2-06
        if s == "Aseo":
            cfp, ccp, con = aseo[v]["CFT"], aseo[v]["VAR"], 1
        else:
            cfp, ccp = tar[(s, v)]
            con = 13
        cfa, cca = R(cfp * (1 + f), 2), R(ccp * (1 + f), 2)
        row = {"CFP": cfp, "CCP": ccp, "FAC": f, "CFA": cfa, "CCA": cca, "CON": con, "TF": R(cfa + cca * con, 2),
               "ACTO": f"Acuerdo ficticio FSRI {v}"}
        for k, val in row.items():
            ws2[f"{m2c['c'][k]}{r}"] = val

    # --- M3 subsidios y contribuciones
    ws3 = wb["M3_SUBSIDIOS"]
    m3 = ctx.reg["m3"]
    dist = {"Estrato 1": 0.15, "Estrato 2": 0.30, "Estrato 3": 0.25, "Estrato 4": 0.12, "Estrato 5": 0.05,
            "Estrato 6": 0.03, "Comercial": 0.07, "Industrial": 0.015, "Oficial": 0.01, "Especial": 0.005}
    tot = {}
    for (s, v, g), r in m3["rows"].items():
        if g == "Aforado":
            continue
        n = R(susc[s][v] * dist[g])
        meses = 6 if v == 2026 else 12  # 2026: acumulado a la fecha de corte (30/06/2026)
        if s == "Aseo":
            bill, cons = aseo[v]["CFT"] + aseo[v]["VAR"], None
        else:
            cf, cc = tar[(s, v)]
            bill, cons = cf + cc * 13, n * 13 * meses
        f = fac[g]
        sub = R(n * meses * bill * -f) if f < 0 else 0
        ctb = R(n * meses * bill * f) if f > 0 else 0
        t = tot.setdefault((s, v), [0, 0])
        t[0] += sub
        t[1] += ctb
        row = {"SUS": n, "CON": cons, "SUB": sub or None, "CTB": ctb or None,
               "FUE": FUENTES[0] if sub else None, "SOP": f"Acuerdo ficticio FSRI {v}"}
        if (s, v, g) == ("Alcantarillado", 2022, "Estrato 2"):
            row["FUE"] = None  # error inyectado H-M3-04
        for k, val in row.items():
            if val is not None:
                ws3[f"{m3['c'][k]}{r}"] = val

    # --- M1 presupuesto
    ws1 = wb["M1_PRESUPUESTO"]
    m1 = ctx.reg["m1"]
    base_ing = {"Acueducto": 8.0e9, "Alcantarillado": 4.5e9, "Aseo": 5.0e9}
    gas_w = {"GAS - Gastos de personal": 0.25, "GAS - Gastos de operación": 0.15, "GAS - Mantenimiento": 0.10,
             "GAS - Energía": 0.08, "GAS - Insumos químicos": 0.05, "GAS - Comercialización": 0.07,
             "GAS - Inversión": 0.20, "GAS - Servicio de la deuda": 0.06, "GAS - Transferencias": 0.02,
             "GAS - Gastos generales": 0.02}
    ing_tar = {}
    for s in SERVICIOS:
        for v in VIGENCIAS:
            sub, ctb = tot[(s, v)]
            if v == 2026:  # M3 2026 es semestral; el presupuesto es anual
                sub, ctb = sub * 2, ctb * 2
            deficit = max(0, sub - ctb)
            tarif = R(base_ing[s] * 1.08 ** (v - 2022))
            ing_tar[(s, v)] = tarif
            contr_def = R(ctb / 0.93) if (s, v) != ("Aseo", 2022) else R(ctb * 1.25 / 0.93)  # error H-X-01
            ing = {R_TARIF: tarif, R_SUBS: R(deficit * 1.02 / 0.93), R_CONTR: contr_def,
                   "ING - Otros ingresos": R(tarif * 0.03), "ING - Recursos de capital": R(tarif * 0.05)}
            total = sum(ing.values())
            parcial = v == 2026
            for rb, tipo in RUBROS:
                r = m1["rows"][(s, v, rb)]
                c = m1["c"]
                dfn = ing[rb] if tipo == "Ingreso" else R(total * gas_w[rb])
                ini, adi, red = R(dfn * 0.95), R(dfn * 0.08), None
                red = ini + adi - dfn
                row = {"COD": f"{'1' if tipo == 'Ingreso' else '2'}.{RUBROS.index((rb, tipo)) + 1:02d}", "INI": ini,
                       "ADI": adi, "RED": red, "ACTO": f"Acuerdo ficticio de presupuesto N.° {v - 2000:02d}/{v - 1}"}
                if tipo == "Ingreso":
                    row["COM"] = R(dfn * (0.50 if parcial else 0.97))
                    row["PAG"] = R(dfn * (0.47 if parcial else 0.93))
                else:
                    k = 0.40 if (s, v, rb) == ("Alcantarillado", 2023, "GAS - Inversión") else 0.92  # error H-M1-05
                    if parcial:
                        k = 0.55
                    row["COM"] = R(dfn * k)
                    row["OBL"] = R(dfn * k * 0.96)
                    row["PAG"] = R(dfn * k * 0.93)
                    if (s, v, rb) == ("Acueducto", 2024, "GAS - Energía"):
                        row["PAG"] = R(row["OBL"] * 1.05)  # error inyectado H-M1-03
                for kk, val in row.items():
                    ws1[f"{c[kk]}{r}"] = val

    # --- M7 operativos
    ws7 = wb["M7_OPERATIVOS"]
    m7 = ctx.reg["m7"]
    for (s, v), r in m7["rows"].items():
        n = susc[s][v]
        c = m7["c"]
        row = {"SF": n, "SA": R(n * 0.98), "SOP": f"SUI-FICTICIO-OPE-{v}"}
        if s == "Acueducto":
            perd = 0.36 if v == 2022 else 0.28  # 2022: IPUF > 6 (H-M7-03)
            fact = n * 13 * 12
            prod = R(fact / (1 - perd))
            ipuf = R((prod - fact) / (n * 12), 2)
            row.update({"M3P": prod, "M3F": fact, "IPR": ipuf, "CNT": 0.99, "IRCA": 0.012, "PER": perd, "KM": 150})
        elif s == "Alcantarillado":
            row.update({"M3F": R(n * 13 * 12 * 0.95), "KM": 120})
        else:
            row.update({"TON": aseo[v]["TON"]})
        if s in SERV_AA:
            for e, val in zip(range(1, 7), [11, 12, 13, 14, 16, 18]):
                row[f"E{e}"] = val
        for kk, val in row.items():
            ws7[f"{c[kk]}{r}"] = val

    # --- M4 estados financieros
    ws4 = wb["M4_EEFF"]
    m4 = ctx.reg["m4"]
    c = m4["c"]
    codes = {"EFE": "11", "CXC": "1318", "INV": "15", "ACT_C": "ifrs-full:CurrentAssets", "ACT": "ifrs-full:Assets",
             "PAS_C": "ifrs-full:CurrentLiabilities", "OBF": "2313", "PAS": "ifrs-full:Liabilities",
             "PAT": "ifrs-full:Equity", "RES": "3230", "ING": "4321", "OING": "48", "COS": "6305", "GA": "51",
             "GOP": "5120", "DEP": "53", "GFIN": "5804", "GNO": "5890", "IMP": "ifrs-full:IncomeTaxExpenseContinuingOperations",
             "FOP": "ifrs-full:CashFlowsFromUsedInOperatingActivities", "FINV": "ifrs-full:CashFlowsFromUsedInInvestingActivities",
             "FFIN": "ifrs-full:CashFlowsFromUsedInFinancingActivities", "EFEF": "ifrs-full:CashAndCashEquivalents"}
    ef_of = {k: ESTADOS_FIN[0] for k in ("EFE", "CXC", "INV", "ACT_C", "ACT", "PAS_C", "OBF", "PAS", "PAT", "RES")}
    ef_of.update({k: ESTADOS_FIN[1] for k in ("ING", "OING", "COS", "GA", "GOP", "DEP", "GFIN", "GNO", "IMP")})
    ef_of.update({k: ESTADOS_FIN[2] for k in ("FOP", "FINV", "FFIN", "EFEF")})
    act_base = {"Acueducto": 16e9, "Alcantarillado": 9e9, "Aseo": 10e9}
    r = m4["first"]
    for p, _, _ in PERIODOS:
        if p == "2026-DIC":
            continue
        v = int(p[:4])
        frac = {"MAR": 0.25, "JUN": 0.5}.get(p[5:], 1.0)
        cons = {}
        for s in SERVICIOS:
            A = R(act_base[s] * 1.04 ** (v - 2022) * (1.01 if frac < 1 else 1))
            ing = R(ing_tar[(s, v)] * frac)
            vals = {"EFE": R(A * 0.08), "CXC": R(A * 0.02), "INV": R(A * 0.02), "ACT_C": R(A * 0.25), "ACT": A,
                    "PAS_C": R(A * 0.18), "OBF": R(A * 0.20), "PAS": R(A * 0.45), "ING": ing, "OING": R(ing * 0.03),
                    "COS": R(ing * 0.45), "GA": R(ing * 0.15), "GOP": R(ing * 0.05), "DEP": R(ing * 0.08),
                    "GFIN": R(ing * 0.03), "GNO": R(ing * 0.01), "IMP": R(ing * 0.03)}
            vals["PAT"] = A - vals["PAS"]
            vals["RES"] = (vals["ING"] + vals["OING"] - vals["COS"] - vals["GA"] - vals["GOP"] - vals["DEP"]
                           - vals["GFIN"] - vals["GNO"] - vals["IMP"])
            vals["FOP"] = vals["RES"] + vals["DEP"]
            vals["FINV"] = -R(vals["FOP"] * 0.6)
            vals["FFIN"] = -R(vals["FOP"] * 0.2)
            vals["EFEF"] = vals["EFE"]
            for k, x in vals.items():
                cons[k] = cons.get(k, 0) + x
            for k, x in vals.items():
                sui = x
                if (s, p, k) == ("Acueducto", "2024-DIC", "ACT"):
                    sui = R(x * 0.98)  # error inyectado H-M4-01
                row = {"S": s, "P": p, "EF": ef_of[k], "COD": codes[k], "DES": CONC_BY_KEY[k] + " (ficticio)",
                       "CON": CONC_BY_KEY[k], "SUI": sui, "CER": x, "RAD": f"SUI-FICTICIO-XBRL-{p}"}
                for kk, val in row.items():
                    ws4[f"{c[kk]}{r}"] = val
                r += 1
        for k, x in cons.items():
            row = {"S": "Consolidado", "P": p, "EF": ef_of[k], "COD": codes[k], "DES": CONC_BY_KEY[k] + " (ficticio)",
                   "CON": CONC_BY_KEY[k], "SUI": x, "CER": x, "RAD": f"SUI-FICTICIO-XBRL-{p}"}
            for kk, val in row.items():
                ws4[f"{c[kk]}{r}"] = val
            r += 1
        # una nota y un detalle por periodo
        for row in ({"S": "Consolidado", "P": p, "EF": ESTADOS_FIN[3], "COD": "Nota-01", "DES": "Políticas contables (ficticio)",
                     "CON": "Nota / revelación", "RAD": f"SUI-FICTICIO-XBRL-{p}"},
                    {"S": "Acueducto", "P": p, "EF": ESTADOS_FIN[0], "COD": "131801", "DES": "Cartera estrato 1 (ficticio)",
                     "CON": "Detalle (no agrega)", "SUI": 1000000, "CER": 1000000, "RAD": f"SUI-FICTICIO-XBRL-{p}"}):
            for kk, val in row.items():
                ws4[f"{c[kk]}{r}"] = val
            r += 1


# ---------------------------------------------------------------------------
# ENSAMBLE
# ---------------------------------------------------------------------------
def build(example=False):
    wb = Workbook()
    wb.remove(wb.active)
    ctx = Ctx(wb, example)
    build_parametros(ctx)
    build_m0(ctx)
    build_m1(ctx)
    build_m6(ctx)      # M6 antes que M2 (M2 lo referencia); el orden de pestañas se corrige al final
    build_m2(ctx)
    build_m3(ctx)
    build_m4(ctx)
    build_m5(ctx)
    build_m7(ctx)
    build_m8(ctx)
    build_catalogo(ctx)
    build_instructivo(ctx)
    order = ["0_INSTRUCTIVO", "M0_IDENTIFICACION", "M1_PRESUPUESTO", "M2_TARIFAS", "M3_SUBSIDIOS", "M4_EEFF",
             "M5_INDICADORES", "M6_ASEO", "M7_OPERATIVOS", "M8_RESULTADOS", "CATALOGO_REGLAS", "PARAMETROS"]
    wb._sheets = [wb[n] for n in order]
    if example:
        fill_example(ctx)
    try:
        wb._named_styles["Normal"].font = Font(name=FN, size=10)
    except Exception:
        pass
    for ws in wb.worksheets:
        ws.sheet_view.zoomScale = 90
        ws.sheet_view.showGridLines = False
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = 0
    wb.security = WorkbookProtection(lockStructure=True, lockWindows=False)
    wb.security.set_workbook_password(PASSWORD)
    wb.properties.title = "Prevalidador AAA – Contraloría General de la República"
    wb.properties.creator = "CGR – Prevalidador AAA"
    wb.properties.subject = "Prevalidación de información de prestadores de acueducto, alcantarillado y aseo"
    return wb, ctx


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    wb, _ = build(False)
    wb.save(os.path.join(out, "Prevalidador_AAA_CGR_MAESTRO.xlsx"))
    wb, _ = build(True)
    wb.save(os.path.join(out, "Prevalidador_AAA_CGR_EJEMPLO_FICTICIO.xlsx"))
    print("OK")
