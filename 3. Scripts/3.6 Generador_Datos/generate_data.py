"""
================================================================================
PROYECTO: FACTURAFÁCIL - SaaS e-Invoicing & Accounting Multi-tenant
ARCHIVO: generate_data.py (Generador Oficial de Ingesta Masiva +60% -> 800 Tuplas)
CURSO: Base de Datos II (Sexto Ciclo - UTP)
PROPÓSITO: Generar 800 comprobantes electrónicos y registros coherentes para
           las 56 entidades distribuidas entre PostgreSQL 16, Oracle 23c,
           MongoDB 7.0 y Apache Cassandra 4.1 + respaldos verificables.
================================================================================
"""

from __future__ import annotations

import argparse
import base64
import csv
import gzip
import hashlib
import json
import os
import random
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Tuple


def calcular_digito_ruc(raiz10: str) -> str:
    """Calcula el dígito verificador SUNAT (Módulo 11) para una raíz de 10 dígitos."""
    factores = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
    suma = sum(int(raiz10[i]) * factores[i] for i in range(10))
    residuo = suma % 11
    digito = 11 - residuo
    if digito == 10:
        return "0"
    if digito == 11:
        return "1"
    return str(digito)


def generar_ruc_valido(rng: random.Random, prefijo: str = "20") -> str:
    """Genera un RUC peruano de 11 dígitos válido matemáticamente bajo Módulo 11."""
    raiz = prefijo + "".join(str(rng.randint(0, 9)) for _ in range(8))
    return raiz + calcular_digito_ruc(raiz)


EMPRESAS_EMISORAS: List[Dict[str, Any]] = [
    {
        "id_tenant": 1,
        "ruc": "20601234565",
        "razon_social": "FACTURAFACIL PERU S.A.C.",
        "nombre_comercial": "FacturaFácil Cloud",
        "direccion": "AV. JAVIER PRADO ESTE 4200, SANTIAGO DE SURCO, LIMA",
        "ubigeo": "150140",
        "usuario_sol": "MODDATOS",
        "clave_sol": "moddatos2026",
    },
    {
        "id_tenant": 2,
        "ruc": "20554433228",
        "razon_social": "DISTRIBUIDORA COMERCIAL S.A.C.",
        "nombre_comercial": "DisComer Lima",
        "direccion": "CALLE LOS PINOS 124, MIRAFLORES, LIMA",
        "ubigeo": "150122",
        "usuario_sol": "DISCOMER",
        "clave_sol": "clave2026",
    },
    {
        "id_tenant": 3,
        "ruc": "10721940522",
        "razon_social": "CAPCHA HUAMAN DIOGO SAID",
        "nombre_comercial": "Consultoría TI Capcha",
        "direccion": "JR. HUANCAVELICA 320, HUANCAYO, JUNIN",
        "ubigeo": "120101",
        "usuario_sol": "DCAPCHA1",
        "clave_sol": "solpass26",
    },
]

# Clientes 1..10 coinciden exactamente con el seed histórico (RUCs válidos Módulo 11 SUNAT)
CLIENTES_BASE: List[Dict[str, Any]] = [
    {"id_cliente": 1, "id_tenant": 1, "tipo_doc": "6", "num_doc": "20554433228", "razon_social": "INVERSIONES SANTA ROSA S.A.C.", "direccion": "AV. ARGENTINA 1420, CALLAO", "email": "facturacion@santarosa.pe"},
    {"id_cliente": 2, "id_tenant": 1, "tipo_doc": "6", "num_doc": "20608899112", "razon_social": "CONSTRUCTORA DEL PACIFICO S.A.", "direccion": "AV. LARCO 850, MIRAFLORES", "email": "cuentas@pacificoconstruc.pe"},
    {"id_cliente": 3, "id_tenant": 1, "tipo_doc": "6", "num_doc": "20498765433", "razon_social": "LOGISTICA INTEGRAL LIMA S.R.L.", "direccion": "AV. FAUSETT 210, CALLAO", "email": "operaciones@logisticaintegral.pe"},
    {"id_cliente": 4, "id_tenant": 1, "tipo_doc": "1", "num_doc": "43819274", "razon_social": "GARCIA MENDOZA CARLOS ALBERTO", "direccion": "JR. LAS FLORES 234, LINCE", "email": "carlos.garcia@gmail.com"},
    {"id_cliente": 5, "id_tenant": 1, "tipo_doc": "1", "num_doc": "72194052", "razon_social": "CAPCHA HUAMAN DIOGO SAID", "direccion": "JR. HUANCAVELICA 320, HUANCAYO", "email": "diogo.capcha@gmail.com"},
    {"id_cliente": 6, "id_tenant": 2, "tipo_doc": "6", "num_doc": "20100070970", "razon_social": "SUPERMERCADOS PERUANOS S.A.", "direccion": "CALLE MORELLI 181, SAN BORJA", "email": "facturacion@spsa.pe"},
    {"id_cliente": 7, "id_tenant": 2, "tipo_doc": "1", "num_doc": "44332211", "razon_social": "VILA HUARCO JEREMI DARIO", "direccion": "AV. AREQUIPA 1200, LIMA", "email": "jeremi.vila@gmail.com"},
    {"id_cliente": 8, "id_tenant": 3, "tipo_doc": "1", "num_doc": "46556677", "razon_social": "QUISPE RODRIGUEZ JEAN PIERRE", "direccion": "AV. LA MARINA 1500, SAN MIGUEL", "email": "jean.quispe@gmail.com"},
    {"id_cliente": 9, "id_tenant": 3, "tipo_doc": "1", "num_doc": "48998877", "razon_social": "CONDORI PONCE VICTOR RAUL", "direccion": "JR. LIMA 300, HUANCAYO", "email": "victor.condori@gmail.com"},
    {"id_cliente": 10, "id_tenant": 1, "tipo_doc": "1", "num_doc": "47112233", "razon_social": "LAVADO MISARI ANDRIV ENRIQUE", "direccion": "AV. COLONIAL 800, LIMA", "email": "andriv.lavado@gmail.com"},
]

CLIENTES_CORPORATIVOS_EXTRA: List[Tuple[int, str, str, str]] = [
    (1, "TEXTILES ANDINOS DEL PERU S.A.C.", "AV. NICOLAS AYLLON 2450, ATE", "finanzas@textilesandinos.pe"),
    (1, "ALIMENTOS PROCESADOS DEL CENTRO S.A.", "CARRETERA CENTRAL KM 8.5, LIMA", "facturas@alimentoscentro.pe"),
    (1, "AGROEXPORTADORA VALLE VERDE S.A.C.", "AV. PANAMERICANA SUR 312, ICA", "contabilidad@valleverde.pe"),
    (1, "IMPORTADORA TECNOLOGICA LIMA S.R.L.", "AV. GARCILASO 1348, LIMA", "pagos@imptecnolima.pe"),
    (1, "FERRETERIA INDUSTRIAL SAN MARTIN E.I.R.L.", "JR. UCAYALI 450, HUANCAYO", "compras@ferresanmartin.pe"),
    (2, "SOLUCIONES METALMECANICAS DEL SUR S.A.C.", "PARQUE INDUSTRIAL PARCELA 14, V.E.S.", "cobranzas@metalsur.pe"),
    (2, "FARMACEUTICA REGIONAL PACIFICO S.A.", "AV. BRASIL 2210, JESUS MARIA", "cuentas@farmapacifico.pe"),
    (2, "EDITORIAL UNIVERSITARIA DEL PERU S.A.C.", "AV. PETIT THOUARS 1890, LINCE", "admin@editorialperu.pe"),
    (2, "TRANSPORTE Y CARGA INTERPROVINCIAL S.R.L.", "AV. MEXICO 980, LA VICTORIA", "facturacion@cargainter.pe"),
    (2, "CLINICA MEDICA SAN GABRIEL S.A.", "AV. SAN BORJA SUR 410, SAN BORJA", "tesoreria@sangabriel.pe"),
    (3, "SERVICIOS INFORMATICOS MANTARO E.I.R.L.", "CALLE REAL 720, HUANCAYO", "soporte@mantaroti.pe"),
    (3, "ESTUDIO CONTABLE TRIBUTARIO JUNIN S.C.R.L.", "JR. ANCASH 310, HUANCAYO", "estudio@contablejunin.pe"),
    (3, "CAFE ORGANICO CHANCHAMAYO COOP.", "JR. JUNIN 195, LA MERCED", "ventas@cafechachamayo.pe"),
    (3, "MINERIA Y CONSTRUCCION ALTIPLANO S.A.C.", "AV. EJERCITO 640, AREQUIPA", "logistica@altiplano.pe"),
    (3, "DESARROLLO CLOUD PERU S.A.C.", "CALLE BEGONIAS 475, SAN ISIDRO", "billing@cloudperu.pe"),
]

PRODUCTOS_CATALOGO: List[Tuple[str, str, str, float]] = [
    ("SERV-CLOUD-01", "Suscripción Mensual SaaS FacturaFácil Pro", "ZZ", 180.00),
    ("SERV-API-02", "Paquete Emisión 10,000 CPE API SUNAT", "ZZ", 420.00),
    ("HW-POS-03", "Terminal POS Térmico Bluetooth 80mm", "NIU", 650.00),
    ("HW-LECT-04", "Lector Código Barras 2D Omnidireccional", "NIU", 240.00),
    ("SUP-ROL-05", "Caja 50 Rollos Papel Térmico 80x80mm", "BX", 195.00),
    ("CERT-DIG-06", "Certificado Digital Tributario X.509 Anual", "ZZ", 350.00),
    ("CONS-SIRE-07", "Módulo Integración Contable PLE y SIRE", "ZZ", 890.00),
    ("LIC-ERP-08", "Licencia Multiempresa Sucursal Adicional", "ZZ", 520.00),
]

SEED_PG_INVOICES: List[Tuple[int, int, str, str, int, str, float, float, float, str]] = [
    (1, 1, "01", "F001", 1, "2026-01-15", 1800.00, 324.00, 2124.00, "ACEPTADO"),
    (1, 2, "01", "F001", 2, "2026-01-28", 3500.00, 630.00, 4130.00, "ACEPTADO"),
    (1, 3, "01", "F001", 3, "2026-02-10", 2900.00, 522.00, 3422.00, "ACEPTADO"),
    (1, 4, "03", "B001", 1, "2026-02-18", 420.00, 75.60, 495.60, "ACEPTADO"),
    (1, 5, "03", "B001", 2, "2026-02-25", 680.00, 122.40, 802.40, "ACEPTADO"),
    (1, 1, "01", "F001", 4, "2026-03-01", 2500.00, 450.00, 2950.00, "ACEPTADO"),
    (1, 2, "01", "F001", 5, "2026-03-02", 4800.00, 864.00, 5664.00, "ACEPTADO"),
    (1, 3, "01", "F001", 6, "2026-03-03", 1200.00, 216.00, 1416.00, "ACEPTADO"),
    (1, 4, "03", "B001", 3, "2026-03-04", 350.00, 63.00, 413.00, "ACEPTADO"),
    (1, 5, "03", "B001", 4, "2026-03-04", 850.00, 153.00, 1003.00, "ACEPTADO"),
    (2, 6, "01", "F001", 1, "2026-03-05", 9200.00, 1656.00, 10856.00, "ACEPTADO"),
    (2, 7, "03", "B001", 1, "2026-03-06", 150.00, 27.00, 177.00, "ACEPTADO"),
    (3, 8, "03", "B001", 1, "2026-03-07", 520.00, 93.60, 613.60, "ACEPTADO"),
    (3, 9, "03", "B001", 2, "2026-11-15", 740.00, 133.20, 873.20, "ACEPTADO"),
    (1, 10, "01", "F001", 7, "2026-11-15", 6100.00, 1098.00, 7198.00, "ACEPTADO"),
    (1, 1, "01", "F001", 8, "2026-12-01", 1500.00, 270.00, 1770.00, "ACEPTADO"),
    (2, 6, "01", "F001", 2, "2026-12-03", 1000.00, 180.00, 1180.00, "ACEPTADO"),
]

MONTH_DATES = [
    ("2026-01", 1, 28),
    ("2026-02", 1, 28),
    ("2026-03", 1, 31),
    ("2026-11", 1, 30),
    ("2026-12", 1, 20),
]

ORACLE_DATES = [
    ("2026-01", 1, 28),
    ("2026-02", 1, 28),
    ("2026-03", 1, 31),
    ("2026-04", 1, 30),
    ("2026-05", 1, 30),
    ("2026-07", 1, 30),
    ("2026-10", 1, 30),
    ("2026-11", 1, 30),
    ("2026-12", 1, 20),
]


def sql_escape(text: str) -> str:
    return text.replace("'", "''")


def build_dataset(total_rows: int = 800, seed: int = 2026) -> Dict[str, Any]:
    """Construye el dataset maestro determinístico de 800 comprobantes para los 4 motores."""
    rng = random.Random(seed)

    clientes = list(CLIENTES_BASE)
    for idx, (tid, raz, dir_f, email) in enumerate(CLIENTES_CORPORATIVOS_EXTRA, start=11):
        clientes.append(
            {
                "id_cliente": idx,
                "id_tenant": tid,
                "tipo_doc": "6",
                "num_doc": generar_ruc_valido(rng, "20"),
                "razon_social": raz,
                "direccion": dir_f,
                "email": email,
            }
        )

    clientes_by_tenant: Dict[int, List[Dict[str, Any]]] = {1: [], 2: [], 3: []}
    for c in clientes:
        clientes_by_tenant[c["id_tenant"]].append(c)

    correlativos: Dict[Tuple[int, str, str], int] = {
        (1, "01", "F001"): 8,
        (1, "03", "B001"): 4,
        (2, "01", "F001"): 2,
        (2, "03", "B001"): 1,
        (3, "01", "F001"): 0,
        (3, "03", "B001"): 2,
    }

    invoices: List[Dict[str, Any]] = []
    for idx, row in enumerate(SEED_PG_INVOICES, start=1):
        tid, cid, tipo, serie, corr, fecha, grav, igv, tot, est = row
        h = hashlib.sha256(f"{tid}-{serie}-{corr}-{fecha}-{tot}".encode()).hexdigest()
        invoices.append(
            {
                "id_comprobante": idx,
                "id_tenant": tid,
                "id_cliente": cid,
                "tipo_comprobante": tipo,
                "serie": serie,
                "correlativo": corr,
                "fecha_emision": fecha,
                "hora_emision": f"{rng.randint(8, 20):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}",
                "total_gravado": grav,
                "total_igv": igv,
                "total_venta": tot,
                "estado_sunat": est,
                "hash_cpe": h,
                "prod_idx": (idx - 1) % len(PRODUCTOS_CATALOGO),
                "ora_fecha": ORACLE_DATES[(idx - 1) % len(ORACLE_DATES)][0] + f"-{rng.randint(1, 20):02d}",
            }
        )

    for idx in range(len(SEED_PG_INVOICES) + 1, total_rows + 1):
        tid = rng.choices([1, 2, 3], weights=[0.55, 0.27, 0.18])[0]
        cliente = rng.choice(clientes_by_tenant[tid])
        tipo = "01" if cliente["tipo_doc"] == "6" else "03"
        serie = "F001" if tipo == "01" else "B001"
        correlativos[(tid, tipo, serie)] += 1
        corr = correlativos[(tid, tipo, serie)]

        ym, dmin, dmax = rng.choice(MONTH_DATES)
        fecha = f"{ym}-{rng.randint(dmin, dmax):02d}"
        prod_idx = rng.randrange(len(PRODUCTOS_CATALOGO))
        cant = rng.randint(1, 8)
        grav = round(PRODUCTOS_CATALOGO[prod_idx][3] * cant + rng.uniform(5.0, 95.0), 2)
        igv = round(grav * 0.18, 2)
        tot = round(grav + igv, 2)
        estado = rng.choices(["ACEPTADO", "RECHAZADO", "PENDIENTE"], weights=[0.91, 0.06, 0.03])[0]
        h = hashlib.sha256(f"{tid}-{serie}-{corr}-{fecha}-{tot}".encode()).hexdigest()

        ora_ym, odmin, odmax = rng.choice(ORACLE_DATES)
        ora_fecha = f"{ora_ym}-{rng.randint(odmin, odmax):02d}"

        invoices.append(
            {
                "id_comprobante": idx,
                "id_tenant": tid,
                "id_cliente": cliente["id_cliente"],
                "tipo_comprobante": tipo,
                "serie": serie,
                "correlativo": corr,
                "fecha_emision": fecha,
                "hora_emision": f"{rng.randint(8, 21):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}",
                "total_gravado": grav,
                "total_igv": igv,
                "total_venta": tot,
                "estado_sunat": estado,
                "hash_cpe": h,
                "prod_idx": prod_idx,
                "ora_fecha": ora_fecha,
            }
        )

    return {
        "empresas": EMPRESAS_EMISORAS,
        "clientes": clientes,
        "invoices": invoices,
        "correlativos": correlativos,
        "productos": PRODUCTOS_CATALOGO,
        "rng": rng,
    }


def render_postgresql_data(data: Dict[str, Any], include_db_switch: bool) -> str:
    """Genera el script SQL de ingesta masiva para las 16 entidades de PostgreSQL 16."""
    rng: random.Random = data["rng"]
    empresas = data["empresas"]
    clientes = data["clientes"]
    invoices = data["invoices"]
    correlativos = data["correlativos"]

    cli_map = {c["id_cliente"]: c for c in clientes}
    lines: List[str] = [
        "-- ============================================================================",
        "-- PROYECTO FACTURAFÁCIL - INGESTA MASIVA POSTGRESQL 16 (800+ TUPLAS / 16 TABLAS)",
        "-- Generado automáticamente por generate_data.py",
        "-- ============================================================================",
        "",
    ]
    if include_db_switch:
        lines.append("\\c facturafacil_postgres;")
        lines.append("")

    # 1. empresa_emisora
    lines.append("INSERT INTO empresa_emisora (id_tenant, ruc, razon_social, nombre_comercial, direccion_fiscal, ubigeo, usuario_sol, clave_sol) VALUES")
    lines.append(",\n".join(
        f"({e['id_tenant']}, '{e['ruc']}', '{sql_escape(e['razon_social'])}', '{sql_escape(e['nombre_comercial'])}', '{sql_escape(e['direccion'])}', '{e['ubigeo']}', '{e['usuario_sol']}', '{e['clave_sol']}')"
        for e in empresas
    ) + "\nON CONFLICT (id_tenant) DO NOTHING;\n")

    # 2. cliente_receptor
    lines.append("INSERT INTO cliente_receptor (id_cliente, id_tenant, tipo_documento, numero_documento, razon_social_nombres, direccion, email_notificacion) VALUES")
    lines.append(",\n".join(
        f"({c['id_cliente']}, {c['id_tenant']}, '{c['tipo_doc']}', '{c['num_doc']}', '{sql_escape(c['razon_social'])}', '{sql_escape(c['direccion'])}', '{c['email']}')"
        for c in clientes
    ) + "\nON CONFLICT DO NOTHING;\n")

    # 3-6. Catálogos y sucursales
    lines.append("""INSERT INTO sucursal_fiscal (id_sucursal, id_tenant, codigo_establecimiento, nombre_sucursal, direccion, ubigeo) VALUES
(1, 1, '0000', 'Sede Central Surco', 'AV. JAVIER PRADO ESTE 4200, SURCO', '150140'),
(2, 1, '0001', 'Sucursal Lima Centro', 'JR. CARABAYA 715, CERCADO DE LIMA', '150101'),
(3, 2, '0000', 'Principal Miraflores', 'CALLE LOS PINOS 124, MIRAFLORES', '150122'),
(4, 2, '0001', 'Almacén Callao', 'AV. ARGENTINA 2300, CALLAO', '070101'),
(5, 3, '0000', 'Oficina Huancayo', 'JR. HUANCAVELICA 320, HUANCAYO', '120101'),
(6, 3, '0001', 'Anexo El Tambo', 'AV. FERROCARRIL 1450, EL TAMBO', '120114')
ON CONFLICT DO NOTHING;

INSERT INTO catalogo_tributos_sunat (codigo_tributo, nombre_tributo, codigo_internacional, porcentaje, afectacion_igv_default) VALUES
('1000', 'IGV Impuesto General a las Ventas', 'VAT', 18.00, '10'),
('1016', 'IVAP Impuesto Venta Arroz Pilado', 'VAT', 4.00, '17'),
('2000', 'ISC Impuesto Selectivo al Consumo', 'EXC', 10.00, '10'),
('9995', 'Exportación de Bienes y Servicios', 'FRE', 0.00, '40'),
('9998', 'Operaciones Inafectas SUNAT', 'FRE', 0.00, '30')
ON CONFLICT (codigo_tributo) DO NOTHING;

INSERT INTO unidad_medida_sunat (codigo_um, descripcion, equivalente_unece) VALUES
('NIU', 'Unidad (Bienes)', 'NIU'),
('ZZ', 'Servicio', 'ZZ'),
('BX', 'Caja / Empaque', 'BX'),
('KGM', 'Kilogramo Neto', 'KGM'),
('LTR', 'Litro', 'LTR'),
('PK', 'Paquete Comercial', 'PK')
ON CONFLICT (codigo_um) DO NOTHING;
""")

    # 7. serie_correlativo & caja_pos_terminal & usuario_sistema_tenant
    series_rows = [
        f"(1, 1, '01', 'F001', {correlativos[(1, '01', 'F001')]}, TRUE)",
        f"(1, 1, '03', 'B001', {correlativos[(1, '03', 'B001')]}, TRUE)",
        "(1, 2, '07', 'FC01', 25, TRUE)",
        "(1, 2, '09', 'T001', 25, TRUE)",
        f"(2, 3, '01', 'F001', {correlativos[(2, '01', 'F001')]}, TRUE)",
        f"(2, 3, '03', 'B001', {correlativos[(2, '03', 'B001')]}, TRUE)",
        "(2, 4, '07', 'FC01', 10, TRUE)",
        f"(3, 5, '01', 'F001', {correlativos[(3, '01', 'F001')]}, TRUE)",
        f"(3, 5, '03', 'B001', {correlativos[(3, '03', 'B001')]}, TRUE)",
        "(3, 6, '09', 'T001', 15, TRUE)",
    ]
    lines.append("INSERT INTO serie_correlativo (id_tenant, id_sucursal, tipo_comprobante, serie, ultimo_correlativo, activo) VALUES\n" + ",\n".join(series_rows) + "\nON CONFLICT DO NOTHING;\n")

    lines.append("""INSERT INTO caja_pos_terminal (id_tenant, id_sucursal, codigo_terminal, ip_local, version_agente) VALUES
(1, 1, 'POS-SURCO-01', '10.20.1.11', 'v2.4.1'),
(1, 2, 'POS-CENTRO-02', '10.20.1.12', 'v2.4.1'),
(2, 3, 'POS-MIRA-01', '10.20.2.11', 'v2.4.1'),
(2, 4, 'POS-CALLAO-02', '10.20.2.12', 'v2.4.0'),
(3, 5, 'POS-HYO-01', '10.20.3.11', 'v2.4.1'),
(3, 6, 'POS-TAMBO-02', '10.20.3.12', 'v2.4.1')
ON CONFLICT DO NOTHING;

INSERT INTO usuario_sistema_tenant (id_tenant, username, nombre_completo, rol_aplicacion, email) VALUES
(1, 'alavado.admin', 'Lavado Misari Andriv Enrique', 'ADMIN_TENANT', 'alavado@facturafacil.pe'),
(1, 'dcapcha.arq', 'Capcha Huaman Diogo Said', 'CONTADOR', 'dcapcha@facturafacil.pe'),
(2, 'jvila.pos', 'Vila Huarco Jeremi Dario', 'CAJERO_POS', 'jvila@discomer.pe'),
(2, 'jquispe.aud', 'Quispe Rodriguez Jean Pierre', 'AUDITOR', 'jquispe@discomer.pe'),
(3, 'vcondori.sec', 'Condori Ponce Victor Raul', 'AUDITOR', 'vcondori@capchati.pe'),
(1, 'cgarcia.caja', 'Garcia Mendoza Carlos Alberto', 'CAJERO_POS', 'cgarcia@facturafacil.pe')
ON CONFLICT DO NOTHING;
""")

    # 8. 800 comprobante_pago en bloques de 100
    for start in range(0, len(invoices), 100):
        chunk = invoices[start : start + 100]
        lines.append("INSERT INTO comprobante_pago (id_comprobante, id_tenant, id_cliente, tipo_comprobante, serie, correlativo, fecha_emision, total_gravado, total_igv, total_venta, estado_sunat, hash_cpe) VALUES")
        lines.append(",\n".join(
            f"({inv['id_comprobante']}, {inv['id_tenant']}, {inv['id_cliente']}, '{inv['tipo_comprobante']}', '{inv['serie']}', {inv['correlativo']}, '{inv['fecha_emision']}', {inv['total_gravado']:.2f}, {inv['total_igv']:.2f}, {inv['total_venta']:.2f}, '{inv['estado_sunat']}', '{inv['hash_cpe']}')"
            for inv in chunk
        ) + "\nON CONFLICT DO NOTHING;\n")

    # 9. 800 detalle_comprobante
    for start in range(0, len(invoices), 100):
        chunk = invoices[start : start + 100]
        lines.append("INSERT INTO detalle_comprobante (id_comprobante, fecha_emision, numero_orden, codigo_sku, descripcion_producto, unidad_medida, cantidad, valor_unitario, precio_unitario, subtotal_gravado, igv_item, total_item) VALUES")
        lines.append(",\n".join(
            f"({inv['id_comprobante']}, '{inv['fecha_emision']}', 1, '{PRODUCTOS_CATALOGO[inv['prod_idx']][0]}', '{sql_escape(PRODUCTOS_CATALOGO[inv['prod_idx']][1])}', '{PRODUCTOS_CATALOGO[inv['prod_idx']][2]}', 1.000, {inv['total_gravado']:.4f}, {inv['total_venta']:.4f}, {inv['total_gravado']:.2f}, {inv['total_igv']:.2f}, {inv['total_venta']:.2f})"
            for inv in chunk
        ) + ";\n")

    # 10. 800 medio_pago_transaccion
    metodos = ["TRANSFERENCIA", "YAPE", "PLIN", "TARJETA", "EFECTIVO"]
    for start in range(0, len(invoices), 100):
        chunk = invoices[start : start + 100]
        lines.append("INSERT INTO medio_pago_transaccion (id_comprobante, fecha_emision, metodo_pago, referencia_operacion, monto_pagado) VALUES")
        lines.append(",\n".join(
            f"({inv['id_comprobante']}, '{inv['fecha_emision']}', '{metodos[inv['id_comprobante'] % len(metodos)]}', 'OP-{inv['id_comprobante']:06d}', {inv['total_venta']:.2f})"
            for inv in chunk
        ) + ";\n")

    # 11. 800 envio_ose_cola
    for start in range(0, len(invoices), 100):
        chunk = invoices[start : start + 100]
        lines.append("INSERT INTO envio_ose_cola (id_comprobante, fecha_emision, endpoint_ose, intentos, codigo_http, estado_cola) VALUES")
        lines.append(",\n".join(
            f"({inv['id_comprobante']}, '{inv['fecha_emision']}', 'https://e-factura.sunat.gob.pe/ol-ti-itcpfconsvalidcpe/billService', {1 if inv['estado_sunat'] == 'ACEPTADO' else 3}, {200 if inv['estado_sunat'] == 'ACEPTADO' else 400}, '{'ENVIADO' if inv['estado_sunat'] == 'ACEPTADO' else 'REINTENTO'}')"
            for inv in chunk
        ) + ";\n")

    # 12. 40 nota_credito_debito + 40 guia_remision + 40 detalle_guia + 100 auditoria_eventos_pg
    nota_rows = []
    for k in range(1, 41):
        inv = invoices[k * 5]
        nota_rows.append(f"({inv['id_tenant']}, '07', 'FC01', {k}, {inv['id_comprobante']}, '{inv['fecha_emision']}', '01', 'Anulación parcial o corrección de glosa fiscal', {round(inv['total_venta'] * 0.25, 2):.2f}, '{inv['fecha_emision']}')")
    lines.append("INSERT INTO nota_credito_debito (id_tenant, tipo_nota, serie, correlativo, id_cpe_referencia, fecha_cpe_referencia, codigo_motivo, sustento, total_nota, fecha_emision) VALUES\n" + ",\n".join(nota_rows) + ";\n")

    guia_rows = []
    det_guia_rows = []
    for g in range(1, 41):
        inv = invoices[g * 4]
        cli = cli_map[inv["id_cliente"]]
        guia_rows.append(f"({inv['id_tenant']}, {cli['id_cliente']}, 'T001', {g}, '{inv['fecha_emision']}', '{inv['fecha_emision']}', '01', 'F7K-{300 + g}', 'Q{40120000 + g}', '150140', '150122', {round(rng.uniform(12.5, 420.0), 2):.2f})")
        det_guia_rows.append(f"({g}, '{PRODUCTOS_CATALOGO[inv['prod_idx']][0]}', '{sql_escape(PRODUCTOS_CATALOGO[inv['prod_idx']][1])}', '{PRODUCTOS_CATALOGO[inv['prod_idx']][2]}', {rng.randint(1, 10):.3f})")
    lines.append("INSERT INTO guia_remision_remitente (id_tenant, id_cliente, serie_guia, correlativo_guia, fecha_emision, fecha_inicio_traslado, modalidad_transporte, placa_vehiculo, licencia_conductor, ubigeo_partida, ubigeo_llegada, peso_bruto_kg) VALUES\n" + ",\n".join(guia_rows) + ";\n")
    lines.append("INSERT INTO detalle_guia_remision (id_guia, codigo_sku, descripcion_bien, unidad_medida, cantidad) VALUES\n" + ",\n".join(det_guia_rows) + ";\n")

    aud_rows = [
        f"('comprobante_pago', 'INSERT', {inv['id_comprobante']}, 'postgres', '{{\"serie\":\"{inv['serie']}\",\"total\":{inv['total_venta']:.2f}}}')"
        for inv in invoices[:100]
    ]
    lines.append("INSERT INTO auditoria_eventos_pg (tabla_afectada, operacion, id_registro, usuario_bd, detalle) VALUES\n" + ",\n".join(aud_rows) + ";\n")

    # Sincronización completa de secuencias
    lines.append("""SELECT setval(pg_get_serial_sequence('empresa_emisora', 'id_tenant'), COALESCE((SELECT MAX(id_tenant) FROM empresa_emisora), 1));
SELECT setval(pg_get_serial_sequence('cliente_receptor', 'id_cliente'), COALESCE((SELECT MAX(id_cliente) FROM cliente_receptor), 1));
SELECT setval(pg_get_serial_sequence('comprobante_pago', 'id_comprobante'), COALESCE((SELECT MAX(id_comprobante) FROM comprobante_pago), 1));
SELECT setval(pg_get_serial_sequence('detalle_comprobante', 'id_detalle'), COALESCE((SELECT MAX(id_detalle) FROM detalle_comprobante), 1));
SELECT setval(pg_get_serial_sequence('sucursal_fiscal', 'id_sucursal'), COALESCE((SELECT MAX(id_sucursal) FROM sucursal_fiscal), 1));
SELECT setval(pg_get_serial_sequence('serie_correlativo', 'id_serie'), COALESCE((SELECT MAX(id_serie) FROM serie_correlativo), 1));
SELECT setval(pg_get_serial_sequence('nota_credito_debito', 'id_nota'), COALESCE((SELECT MAX(id_nota) FROM nota_credito_debito), 1));
SELECT setval(pg_get_serial_sequence('guia_remision_remitente', 'id_guia'), COALESCE((SELECT MAX(id_guia) FROM guia_remision_remitente), 1));
SELECT setval(pg_get_serial_sequence('caja_pos_terminal', 'id_caja'), COALESCE((SELECT MAX(id_caja) FROM caja_pos_terminal), 1));
SELECT setval(pg_get_serial_sequence('usuario_sistema_tenant', 'id_usuario'), COALESCE((SELECT MAX(id_usuario) FROM usuario_sistema_tenant), 1));
""")
    return "\n".join(lines)


def render_oracle_data(data: Dict[str, Any], header_mode: str = "repo") -> str:
    """Genera DML válido para Oracle 23c (800 documentos_tributarios + 14 tablas)."""
    rng: random.Random = data["rng"]
    empresas = data["empresas"]
    clientes = data["clientes"]
    invoices = data["invoices"]

    lines: List[str] = []
    if header_mode == "repo":
        lines.extend([
            "-- ============================================================================",
            "-- PROYECTO: FACTURAFÁCIL - INGESTA MASIVA EN ORACLE DATABASE 23c (800 TUPLAS)",
            "-- ARCHIVO: 6. Data.sql",
            "-- ============================================================================",
            "",
            "ALTER SESSION SET CURRENT_SCHEMA = facturafacil_owner;",
            "",
        ])

    for e in empresas:
        lines.append(
            f"INSERT INTO empresa_emisora (ruc, razon_social, nombre_comercial, direccion_fiscal, ubigeo, usuario_sol, clave_sol) "
            f"VALUES ('{e['ruc']}', '{sql_escape(e['razon_social'])}', '{sql_escape(e['nombre_comercial'])}', '{sql_escape(e['direccion'])}', '{e['ubigeo']}', '{e['usuario_sol']}', '{e['clave_sol']}');"
        )
    lines.append("")

    for c in clientes:
        lines.append(
            f"INSERT INTO cliente_receptor (id_tenant, tipo_documento, numero_documento, razon_social, direccion) "
            f"VALUES ({c['id_tenant']}, '{c['tipo_doc']}', '{c['num_doc']}', '{sql_escape(c['razon_social'])}', '{sql_escape(c['direccion'])}');"
        )
    lines.append("")

    lines.append("""-- Catálogo PCGE SUNAT y Tipo de Cambio Diario
INSERT INTO plan_contable_pcge VALUES ('12121', 'Emitidas en cartera - Facturas por cobrar', 'ACTIVO', 5, 'ACTIVO');
INSERT INTO plan_contable_pcge VALUES ('40111', 'IGV - Cuenta propia por pagar', 'PASIVO', 5, 'ACTIVO');
INSERT INTO plan_contable_pcge VALUES ('70111', 'Mercaderías manufacturadas - Ventas locales', 'INGRESO', 5, 'ACTIVO');
INSERT INTO plan_contable_pcge VALUES ('70411', 'Prestación de servicios locales SaaS', 'INGRESO', 5, 'ACTIVO');
INSERT INTO plan_contable_pcge VALUES ('10411', 'Cuentas corrientes operativas BCP/BBVA', 'ACTIVO', 5, 'ACTIVO');
""")

    for d_idx in range(1, 31):
        tc_c = round(3.71 + rng.uniform(0.0, 0.06), 4)
        tc_v = round(tc_c + 0.012, 4)
        lines.append(
            f"INSERT INTO tipo_cambio_sunat (fecha_tc, tc_compra, tc_venta) VALUES (TO_DATE('2026-03-{d_idx:02d}', 'YYYY-MM-DD'), {tc_c:.4f}, {tc_v:.4f});"
        )
    lines.append("")

    # 800 documentos_tributarios agrupados en bloques PL/SQL de 100
    for start in range(0, len(invoices), 100):
        chunk = invoices[start : start + 100]
        lines.append("BEGIN")
        for inv in chunk:
            lines.append(
                f"    INSERT INTO documentos_tributarios (id_tenant, id_cliente, tipo_cpe, serie, correlativo, fecha_emision, hora_emision, monto_gravado, monto_igv, total_venta, estado_sunat) "
                f"VALUES ({inv['id_tenant']}, {inv['id_cliente']}, '{inv['tipo_comprobante']}', '{inv['serie']}', {inv['correlativo']}, TO_DATE('{inv['ora_fecha']}', 'YYYY-MM-DD'), '{inv['hora_emision']}', {inv['total_gravado']:.2f}, {inv['total_igv']:.2f}, {inv['total_venta']:.2f}, '{'ACEPTADO' if inv['estado_sunat'] == 'ACEPTADO' else 'EMITIDO'}');"
            )
        lines.append("END;")
        lines.append("/")
        lines.append("")

    # Tablas corporativas complementarias Oracle
    lines.append("BEGIN")
    for p_idx, ym in enumerate(["202601", "202602", "202603", "202604", "202605", "202606", "202607", "202608", "202609", "202610", "202611", "202612"], start=1):
        tid = ((p_idx - 1) % 3) + 1
        base = round(rng.uniform(12000, 48000), 2)
        igv = round(base * 0.18, 2)
        lines.append(
            f"    INSERT INTO libro_registro_ventas (id_tenant, periodo_tributario, cantidad_cpes, base_imponible, total_igv, importe_total) "
            f"VALUES ({tid}, '{ym}', {rng.randint(25, 95)}, {base:.2f}, {igv:.2f}, {round(base + igv, 2):.2f});"
        )
    for k in range(1, 61):
        inv = invoices[k]
        lines.append(
            f"    INSERT INTO asiento_contable (id_tenant, id_comprobante, fecha_contable, glosa, total_debe, total_haber) "
            f"VALUES ({inv['id_tenant']}, {inv['id_comprobante']}, TO_DATE('{inv['ora_fecha']}', 'YYYY-MM-DD'), 'Provisión Venta CPE {inv['serie']}-{inv['correlativo']:08d}', {inv['total_venta']:.2f}, {inv['total_venta']:.2f});"
        )
        lines.append(
            f"    INSERT INTO detalle_asiento_contable (id_asiento, cuenta_pcge, debe, haber) VALUES ({k}, '12121', {inv['total_venta']:.2f}, 0.00);"
        )
        lines.append(
            f"    INSERT INTO detalle_asiento_contable (id_asiento, cuenta_pcge, debe, haber) VALUES ({k}, '70411', 0.00, {inv['total_gravado']:.2f});"
        )
        lines.append(
            f"    INSERT INTO detalle_asiento_contable (id_asiento, cuenta_pcge, debe, haber) VALUES ({k}, '40111', 0.00, {inv['total_igv']:.2f});"
        )
    for r in range(1, 21):
        lines.append(f"    INSERT INTO comprobante_retencion (id_tenant, serie_ret, correlativo_ret, ruc_agente_retenedor, monto_retenido, fecha_emision) VALUES (1, 'R001', {r}, '20100070970', {round(rng.uniform(45, 320), 2):.2f}, TO_DATE('2026-03-{(r%28)+1:02d}', 'YYYY-MM-DD'));")
        lines.append(f"    INSERT INTO comprobante_percepcion (id_tenant, serie_per, correlativo_per, ruc_cliente, monto_percibido, fecha_emision) VALUES (2, 'P001', {r}, '20554433228', {round(rng.uniform(30, 210), 2):.2f}, TO_DATE('2026-03-{(r%28)+1:02d}', 'YYYY-MM-DD'));")
        lines.append(f"    INSERT INTO detraccion_spot_bn (id_tenant, codigo_bien_servicio, cuenta_bn, numero_constancia, porcentaje, monto_detraccion, fecha_deposito) VALUES (1, '022', '00-068-392014', 'SPOT-{20260000+r}', 12.00, {round(rng.uniform(120, 840), 2):.2f}, TO_DATE('2026-03-{(r%28)+1:02d}', 'YYYY-MM-DD'));")
        lines.append(f"    INSERT INTO conciliacion_bancaria (id_tenant, banco, numero_cuenta, numero_operacion, monto_abonado, fecha_movimiento) VALUES ({(r%3)+1}, 'BCP', '193-2481920-0-45', 'BCP-{900100+r}', {round(rng.uniform(450, 4800), 2):.2f}, TO_DATE('2026-03-{(r%28)+1:02d}', 'YYYY-MM-DD'));")
    for m_idx in range(1, 7):
        lines.append(f"    INSERT INTO periodo_contable_cierre (id_tenant, periodo_fiscal, usuario_cierre) VALUES (1, '2026{m_idx:02d}', 'usr_contador_corp');")
    for b_idx in range(1, 21):
        lines.append(f"    INSERT INTO bitacora_auditoria_oracle (modulo, accion, detalle) VALUES ('CONTABILIDAD_PCGE', 'ASIENTO_AUTO', 'Asiento contable sincronizado lote #{b_idx}');")
    lines.append("END;")
    lines.append("/")
    lines.append("COMMIT;")
    return "\n".join(lines)


def _resolve_project_roots() -> Tuple[Path, Path]:
    """Localiza dinámicamente repo_root y docker_root desde cualquier ruta del proyecto."""
    here = Path(__file__).resolve()
    for base in [here.parent, *here.parents]:
        repo_cand = base / "ENTREGA_FINAL_LISTA" / "Repositorio_GitHub_Descomprimido"
        docker_cand = base / "FACTURAFACIL_DOCKER_SUITE"
        if repo_cand.is_dir() and docker_cand.is_dir():
            return repo_cand, docker_cand
    return here.parents[2], here.parents[4] / "FACTURAFACIL_DOCKER_SUITE"


def render_mongo_data(data: Dict[str, Any], include_collections: bool = False, repo_root: Path | None = None) -> Tuple[str, List[Dict[str, Any]]]:
    """Genera script mongosh con 800 comprobantes_xml_cdr, 800 logs y 13 colecciones."""
    empresas = {e["id_tenant"]: e for e in data["empresas"]}
    clientes = {c["id_cliente"]: c for c in data["clientes"]}
    invoices = data["invoices"]
    productos = data["productos"]

    if repo_root is None:
        repo_root, _ = _resolve_project_roots()

    lines: List[str] = []
    if include_collections:
        lines.append("// ============================================================================")
        lines.append("// PROYECTO: FACTURAFÁCIL - DOCKER INIT MONGODB 7.0 (13 COLECCIONES / 800+ DOCS)")
        lines.append("// ============================================================================")
        lines.append("db = db.getSiblingDB('facturafacil_db');")
        mongo_dir = repo_root / "3. Scripts" / "3.3 MongoDB" / "Replicacion"
        for fname in ("2. Colecciones.js", "3. Indices.js", "5. Usuario.js"):
            fpath = mongo_dir / fname
            if fpath.is_file():
                raw_js = fpath.read_text(encoding="utf-8").replace("use facturafacil_db;", "")
                lines.append(raw_js)
    else:
        lines.extend([
            "// ============================================================================",
            "// 6. DATOS SEMILLA DOCUMENTALES MASIVOS MONGODB 7.0 (800 CPEs + 13 COLECCIONES)",
            "// ============================================================================",
            "use facturafacil_db;",
            "",
        ])

    docs_export: List[Dict[str, Any]] = []
    batch_size = 100
    for start in range(0, len(invoices), batch_size):
        chunk = invoices[start : start + batch_size]
        lines.append("db.comprobantes_xml_cdr.insertMany([")
        obj_strs: List[str] = []
        for inv in chunk:
            emp = empresas[inv["id_tenant"]]
            cli = clientes[inv["id_cliente"]]
            id_cpe = f"{inv['serie']}-{inv['correlativo']:08d}"
            xml_b64 = base64.b64encode(
                f"<Invoice><ID>{id_cpe}</ID><RUC>{emp['ruc']}</RUC><PayableAmount>{inv['total_venta']:.2f}</PayableAmount></Invoice>".encode()
            ).decode()
            est = inv["estado_sunat"] if inv["estado_sunat"] in ("ACEPTADO", "RECHAZADO") else "PENDIENTE_ENVIO"
            cdr_code = "0" if est == "ACEPTADO" else ("2324" if est == "RECHAZADO" else "98")
            cdr_desc = f"El comprobante numero {id_cpe} fue procesado ({est})"
            obj_strs.append(
                "  {\n"
                f"    id_comprobante: \"{id_cpe}\",\n"
                f"    id_tenant: NumberInt({inv['id_tenant']}),\n"
                f"    tipo_comprobante: \"{inv['tipo_comprobante']}\",\n"
                f"    serie: \"{inv['serie']}\",\n"
                f"    correlativo: NumberInt({inv['correlativo']}),\n"
                f"    fecha_emision: new Date(\"{inv['fecha_emision']}T{inv['hora_emision']}Z\"),\n"
                f"    emisor: {{ ruc: \"{emp['ruc']}\", razon_social: \"{emp['razon_social']}\" }},\n"
                f"    receptor: {{ tipo_doc: \"{cli['tipo_doc']}\", num_doc: \"{cli['num_doc']}\", razon_social: \"{cli['razon_social']}\" }},\n"
                f"    totales: {{ total_gravado: {inv['total_gravado']:.2f}, total_igv: {inv['total_igv']:.2f}, total_venta: {inv['total_venta']:.2f} }},\n"
                f"    xml_ubl_base64: \"{xml_b64}\",\n"
                f"    hash_cpe_sha256: \"{inv['hash_cpe']}\",\n"
                f"    estado_sunat: \"{est}\",\n"
                f"    cdr: {{ codigo_respuesta: \"{cdr_code}\", descripcion_sunat: \"{cdr_desc}\", fecha_respuesta: new Date(\"{inv['fecha_emision']}T{inv['hora_emision']}Z\") }}\n"
                "  }"
            )
            docs_export.append({
                "id_comprobante": id_cpe,
                "id_tenant": inv["id_tenant"],
                "tipo_comprobante": inv["tipo_comprobante"],
                "serie": inv["serie"],
                "correlativo": inv["correlativo"],
                "fecha_emision": f"{inv['fecha_emision']}T{inv['hora_emision']}Z",
                "emisor_ruc": emp["ruc"],
                "receptor_doc": cli["num_doc"],
                "total_venta": inv["total_venta"],
                "estado_sunat": est,
                "cdr_codigo": cdr_code,
            })
        lines.append(",\n".join(obj_strs) + "\n]);\n")

    # Logs auditoria (800 entradas) + colecciones complementarias
    for start in range(0, len(invoices), 200):
        chunk = invoices[start : start + 200]
        lines.append("db.logs_auditoria_sunat.insertMany([")
        lines.append(",\n".join(
            f"  {{ id_comprobante: \"{inv['serie']}-{inv['correlativo']:08d}\", emisor_ruc: \"{empresas[inv['id_tenant']]['ruc']}\", endpoint_invocado: \"https://e-factura.sunat.gob.pe/ol-ti-itcpfconsvalidcpe/billService\", http_status: NumberInt({200 if inv['estado_sunat']=='ACEPTADO' else 400}), tiempo_respuesta_ms: NumberInt({120 + (inv['id_comprobante'] % 250)}), respuesta_soap: \"{'STATUS_OK' if inv['estado_sunat']=='ACEPTADO' else 'ERR_CDR'}\", timestamp: new Date(\"{inv['fecha_emision']}T{inv['hora_emision']}Z\") }}"
            for inv in chunk
        ) + "\n]);\n")

    lines.append("db.catalogo_productos.insertMany([")
    lines.append(",\n".join(
        f"  {{ id_tenant: NumberInt({(i % 3) + 1}), codigo_sku: \"{p[0]}\", descripcion: \"{p[1]}\", unidad_medida: \"{p[2]}\", precio_base: {p[3]:.2f}, afecto_igv: true }}"
        for i, p in enumerate(productos)
    ) + "\n]);\n")

    lines.append("db.notas_electronicas_xml.insertMany([")
    lines.append(",\n".join(
        f"  {{ id_nota: \"FC01-{k:08d}\", id_tenant: NumberInt({(k%3)+1}), tipo_nota: \"07\", serie: \"FC01\", correlativo: NumberInt({k}), cpe_referencia: \"F001-{k:08d}\", codigo_motivo: \"01\", estado_sunat: \"ACEPTADO\" }}"
        for k in range(1, 21)
    ) + "\n]);\n")

    lines.append("""db.resumenes_diarios_boletas.insertMany([
  { id_tenant: NumberInt(1), ticket_sunat: "2026030199100", fecha_resumen: new Date("2026-03-01T23:55:00Z"), cantidad_boletas: NumberInt(48), estado_sunat: "ACEPTADO" },
  { id_tenant: NumberInt(2), ticket_sunat: "2026030299101", fecha_resumen: new Date("2026-03-02T23:55:00Z"), cantidad_boletas: NumberInt(32), estado_sunat: "ACEPTADO" }
]);
db.comunicaciones_baja.insertMany([
  { id_tenant: NumberInt(1), identificador_ra: "RA-20260301-1", motivo_baja: "Error en RUC del receptor", ticket_sunat: "202603018812", estado_sunat: "ACEPTADO" }
]);
db.guias_remision_xml.insertMany([
  { id_tenant: NumberInt(1), id_guia: "T001-0000001", placa: "F7K-301", ubigeo_partida: "150140", ubigeo_llegada: "150122", estado_sunat: "ACEPTADO" }
]);
db.webhooks_notificacion.insertMany([
  { id_tenant: NumberInt(1), evento: "cpe.aceptado", endpoint: "https://erp.santarosa.pe/webhooks/sunat", estado_entrega: "ENTREGADO", fecha_evento: new Date("2026-12-01T12:00:00Z") }
]);
db.plantillas_pdf_tenant.insertMany([
  { id_tenant: NumberInt(1), color_primario: "#0F294A", incluir_qr_sunat: true, pie_pagina: "Representación Impresa del CPE - FacturaFácil Cloud" }
]);
db.certificados_digitales_meta.insertMany([
  { id_tenant: NumberInt(1), ruc_emisor: "20601234565", huella_sha256: "9F86D081884C7D659A2FEAA0C55AD015", vence_el: new Date("2027-11-15T23:59:59Z") }
]);
db.notificaciones_email_cdr.insertMany([
  { id_tenant: NumberInt(1), id_comprobante: "F001-00000001", destinatario: "facturacion@santarosa.pe", adjuntos: ["XML", "PDF", "CDR"], estado: "ENVIADO" }
]);
db.reportes_sire_sunat.insertMany([
  { id_tenant: NumberInt(1), periodo: "202611", modulo: "RVIE", ticket_descarga: "SIRE-202611-001", registros: NumberInt(250), estado: "CONCILIADO" }
]);
db.configuracion_tenant_saas.insertMany([
  { id_tenant: NumberInt(1), plan: "ENTERPRISE", limite_cpe_mes: NumberInt(50000), proveedor_ose: "NUBEFACT_SUNAT", contingencia_auto: true }
]);
""")
    return "\n".join(lines), docs_export


def render_cassandra_data(data: Dict[str, Any]) -> Tuple[str, List[List[Any]]]:
    """Genera CQL válido para Apache Cassandra 4.1 (800 eventos + 13 tablas) y filas CSV."""
    empresas = {e["id_tenant"]: e for e in data["empresas"]}
    invoices = data["invoices"]
    rng: random.Random = data["rng"]

    lines: List[str] = [
        "-- ============================================================================",
        "-- 6. DATOS SEMILLA ANALÍTICOS MASIVOS EN APACHE CASSANDRA 4.1 (800+ TUPLAS)",
        "-- ============================================================================",
        "USE facturafacil_ks;",
        "",
    ]

    csv_rows: List[List[Any]] = []
    # 800 métricas diarias únicas sin colisión PK (267 días x 3 empresas) para Cassandra y metricas_backup.csv
    start_date = datetime(2026, 1, 1)
    for d in range(800):
        day_offset = d // 3
        dt = start_date + timedelta(days=day_offset)
        ruc = empresas[(d % 3) + 1]["ruc"]
        ym = dt.strftime("%Y-%m")
        fstr = dt.strftime("%Y-%m-%d")
        cpes = rng.randint(35, 130)
        monto = round(cpes * rng.uniform(320.0, 560.0), 2)
        igv = round(monto * 0.18, 2)
        prom = round(monto / cpes, 2)
        pico = rng.randint(10, 48)
        csv_rows.append([ruc, ym, fstr, cpes, monto, igv, prom, pico])
        lines.append(
            f"INSERT INTO metricas_emision_diaria (ruc_emisor, periodo_mes, fecha_emision, total_comprobantes, total_monto_pen, total_igv_pen, promedio_ticket, pico_concurrencia_min) "
            f"VALUES ('{ruc}', '{ym}', '{fstr}', {cpes}, {monto:.2f}, {igv:.2f}, {prom:.2f}, {pico});"
        )
    lines.append("")

    # 800 registros en historial_cdr_status
    for inv in invoices:
        emp = empresas[inv["id_tenant"]]
        id_cpe = f"{inv['serie']}-{inv['correlativo']:08d}"
        err_code = 0 if inv["estado_sunat"] == "ACEPTADO" else 2324
        resp_ms = 140 + (inv["id_comprobante"] % 380)
        lines.append(
            f"INSERT INTO historial_cdr_status (ruc_emisor, tipo_comprobante, timestamp_evento, id_comprobante, estado_cdr, codigo_error_sunat, tiempo_respuesta_ms) "
            f"VALUES ('{emp['ruc']}', '{inv['tipo_comprobante']}', '{inv['fecha_emision']} {inv['hora_emision']}+0000', '{id_cpe}', '{inv['estado_sunat']}', {err_code}, {resp_ms});"
        )
    lines.append("")

    # Registros representativos en las 11 tablas restantes de telemetría/observabilidad
    for t in range(1, 31):
        day = ((t - 1) // 3) + 1
        lines.append(f"INSERT INTO telemetria_pos_movil (id_dispositivo_pos, fecha_operacion, timestamp_ping, id_cajero, ruc_emisor, nivel_bateria, tipo_conexion, latencia_ping_ms, version_app_movil) VALUES ('POS-SURCO-0{(t%3)+1}', '2026-03-{day:02d}', '2026-03-{day:02d} 09:{t%60:02d}:00+0000', {100+t}, '20601234565', {65 + (t%35)}, '4G_LTE', {round(rng.uniform(22.0, 68.0), 1)}, 'v2.4.1');")
        lines.append(f"INSERT INTO latencia_ose_por_hora (endpoint_ose, fecha, hora_utc, p50_ms, p95_ms, p99_ms, total_requests) VALUES ('https://e-factura.sunat.gob.pe/billService', '2026-03-{day:02d}', {t%24}, {110.5+t}, {225.0+t}, {410.0+t}, {1200 + t*15});")
        lines.append(f"INSERT INTO errores_sunat_agregados (codigo_error, periodo_mes, timestamp_evento, ruc_emisor, id_comprobante, mensaje_detalle) VALUES (2324, '2026-03', '2026-03-{day:02d} 14:{t%60:02d}:00+0000', '20601234565', 'F001-{t:08d}', 'Validación automática de padrón RUC');")
        lines.append(f"INSERT INTO kpi_ventas_tiempo_real (ruc_emisor, id_sucursal, fecha, ventana_5min, monto_pen, cantidad_cpe) VALUES ('20601234565', 1, '2026-03-{day:02d}', '10:{(t*5)%60:02d}', {round(rng.uniform(850, 5200), 2):.2f}, {rng.randint(3, 18)});")

    lines.append("""INSERT INTO sesiones_pos_activas (id_tenant, id_dispositivo_pos, usuario_cajero, ip_origen, ultimo_heartbeat) VALUES (1, 'POS-SURCO-01', 'alavado.admin', '10.20.1.11', '2026-12-01 12:00:00+0000');
INSERT INTO cola_reintentos_envio (estado_cola, bucket_hora, id_comprobante, ruc_emisor, intentos, ultimo_error, proximo_reintento) VALUES ('PENDIENTE', '2026-12-01T12', 'F001-00000003', '20601234565', 1, 'HTTP 503 SUNAT timeout', '2026-12-01 12:05:00+0000');
INSERT INTO consumo_api_por_tenant (id_tenant, periodo_mes, minuto_ventana, requests_totales, requests_2xx, requests_4xx_5xx) VALUES (1, '2026-12', '2026-12-01 12:00:00+0000', 480, 476, 4);
INSERT INTO eventos_sincronizacion_cdc (motor_origen, fecha, id_evento, tabla_origen, motor_destino, estado_sync, latencia_ms) VALUES ('PostgreSQL 16', '2026-12-01', now(), 'comprobante_pago', 'MongoDB 7.0', 'SINCRONIZADO', 38);
INSERT INTO alertas_certificado_vencimiento (estado_alerta, fecha_evaluacion, ruc_emisor, dias_restantes, huella_sha256) VALUES ('VIGENTE', '2026-12-01', '20601234565', 349, '9F86D081884C7D659A2FEAA0C55AD015');
INSERT INTO metricas_uso_almacenamiento (id_tenant, anio, mes, xml_mb, cdr_mb, pdf_mb, total_archivos) VALUES (1, 2026, 12, 145.4, 82.1, 312.8, 2400);
INSERT INTO auditoria_accesos_usuarios (username, fecha, timestamp_acceso, rol_aplicado, accion, ip_cliente, resultado) VALUES ('alavado.admin', '2026-12-01', '2026-12-01 09:00:00+0000', 'ADMIN_TENANT', 'LOGIN_DASHBOARD', '192.168.1.50', 'OK');
""")
    return "\n".join(lines), csv_rows


def sync_project(repo_root: Path, docker_root: Path, total_rows: int = 800) -> None:
    """Genera y sincroniza los scripts de datos y respaldos en Repo y Docker."""
    data = build_dataset(total_rows=total_rows, seed=2026)

    # 1. PostgreSQL
    pg_repo_sql = render_postgresql_data(data, include_db_switch=True)
    pg_docker_sql = render_postgresql_data(data, include_db_switch=False)
    (repo_root / "3. Scripts" / "3.1 Postgresql" / "Fragmentacion" / "6. Data.sql").write_text(pg_repo_sql, encoding="utf-8")
    (docker_root / "init-scripts" / "postgres" / "03_data.sql").write_text(pg_docker_sql, encoding="utf-8")

    # Backup SQL completo PG (DDL + Data 800 tuplas)
    pg_ddl = (docker_root / "init-scripts" / "postgres" / "01_schema_y_particiones.sql").read_text(encoding="utf-8")
    pg_sp = (docker_root / "init-scripts" / "postgres" / "02_funciones_y_sp.sql").read_text(encoding="utf-8")
    pg_full_bak = f"-- PostgreSQL 16 Full Logical Backup (16 Tablas + {total_rows} Comprobantes)\n\n{pg_ddl}\n\n{pg_sp}\n\n{pg_docker_sql}\n"
    for bdir in (repo_root / "4. Backups", docker_root / "backend" / "backups"):
        (bdir / "facturafacil_pg_20260304.sql").write_text(pg_full_bak, encoding="utf-8")

    # 2. Oracle 23c
    ora_repo_sql = render_oracle_data(data, header_mode="repo")
    (repo_root / "3. Scripts" / "3.2 Oracle" / "6. Data.sql").write_text(ora_repo_sql, encoding="utf-8")

    ora_docker_path = docker_root / "init-scripts" / "oracle" / "02_plsql_y_data.sql"
    existing_plsql = ora_docker_path.read_text(encoding="utf-8").split("-- Inserción de Datos Semilla")[0].rstrip()
    ora_docker_data = render_oracle_data(data, header_mode="docker")
    ora_docker_path.write_text(f"{existing_plsql}\n\n{ora_docker_data}\n", encoding="utf-8")

    # Oracle Full Logical Backup SQL + expdp PARFILE (elimina el .dmp de cabecera ASCII simulada)
    ora_ddl = (repo_root / "3. Scripts" / "3.2 Oracle" / "2. Tablas.sql").read_text(encoding="utf-8")
    ora_full_sql = f"-- Oracle Database 23c Full Logical Backup (14 Tablas + {total_rows} Documentos)\n\n{ora_ddl}\n\n{ora_repo_sql}\n"
    expdp_par = (
        "USERID=facturafacil_owner/facturafacil2026@FREEPDB1\n"
        "SCHEMAS=facturafacil_owner\n"
        "DIRECTORY=DATA_PUMP_DIR\n"
        "DUMPFILE=facturafacil_oracle_live_%U.dmp\n"
        "LOGFILE=facturafacil_oracle_expdp.log\n"
        "COMPRESSION=ALL\n"
        "PARALLEL=2\n"
    )
    for bdir in (repo_root / "4. Backups", docker_root / "backend" / "backups"):
        (bdir / "facturafacil_oracle_20260304.sql").write_text(ora_full_sql, encoding="utf-8")
        (bdir / "facturafacil_oracle_expdp.par").write_text(expdp_par, encoding="utf-8")
        old_fake_dmp = bdir / "facturafacil_oracle_20260304.dmp"
        if old_fake_dmp.is_file():
            old_fake_dmp.unlink()

    # 3. MongoDB 7.0
    mongo_repo_js, docs_export = render_mongo_data(data, include_collections=False, repo_root=repo_root)
    mongo_docker_js, _ = render_mongo_data(data, include_collections=True, repo_root=repo_root)
    (repo_root / "3. Scripts" / "3.3 MongoDB" / "Replicacion" / "6. Data.js").write_text(mongo_repo_js, encoding="utf-8")
    (docker_root / "init-scripts" / "mongo" / "01_init_facturafacil.js").write_text(mongo_docker_js, encoding="utf-8")

    mongo_archive_payload = "\n".join(json.dumps(doc, ensure_ascii=False) for doc in docs_export).encode("utf-8")
    mongo_gz_bytes = gzip.compress(mongo_archive_payload, compresslevel=6)
    for bdir in (repo_root / "4. Backups", docker_root / "backend" / "backups"):
        (bdir / "facturafacil_mongo_20260304.archive.gz").write_bytes(mongo_gz_bytes)

    # 4. Apache Cassandra 4.1
    cas_cql, csv_rows = render_cassandra_data(data)
    (repo_root / "3. Scripts" / "3.4 Cassandra" / "6. Data.cql").write_text(cas_cql, encoding="utf-8")

    cas_dir = repo_root / "3. Scripts" / "3.4 Cassandra"
    cas_schema = (cas_dir / "2. Tablas.cql").read_text(encoding="utf-8").replace("USE facturafacil_ks;", "")
    cas_idx = (cas_dir / "3. Indices.cql").read_text(encoding="utf-8").replace("USE facturafacil_ks;", "")
    cas_udfs_raw = (cas_dir / "4. Procedure_Functions.cql").read_text(encoding="utf-8")
    cas_udfs = cas_udfs_raw.split("-- 5 CONSULTAS ANALÍTICAS CQL")[0].replace("USE facturafacil_ks;", "").rstrip()
    cas_keyspace = "CREATE KEYSPACE IF NOT EXISTS facturafacil_ks WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};\nUSE facturafacil_ks;\n"
    (docker_root / "init-scripts" / "cassandra" / "01_init_ks_tablas_udf_data.cql").write_text(
        f"{cas_keyspace}\n{cas_schema}\n{cas_idx}\n{cas_udfs}\n{cas_cql}\n",
        encoding="utf-8",
    )

    for bdir in (repo_root / "4. Backups", docker_root / "backend" / "backups"):
        with open(bdir / "metricas_backup.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["ruc_emisor", "periodo_mes", "fecha_emision", "total_comprobantes", "total_monto_pen", "total_igv_pen", "promedio_ticket", "pico_concurrencia_min"])
            w.writerows(csv_rows)

    print(f"[OK] Ingesta masiva sincronizada: {total_rows} tuplas principales x 4 motores | 56 entidades.")


def main() -> None:
    default_repo, default_docker = _resolve_project_roots()
    parser = argparse.ArgumentParser(description="Generador masivo de datos FacturaFácil (56 entidades / 800+ tuplas)")
    parser.add_argument("--rows", type=int, default=800, help="Cantidad de registros principales por motor (default: 800)")
    parser.add_argument("--repo-root", type=str, default=str(default_repo))
    parser.add_argument("--docker-root", type=str, default=str(default_docker))
    args = parser.parse_args()
    sync_project(Path(args.repo_root), Path(args.docker_root), total_rows=args.rows)


if __name__ == "__main__":
    main()
