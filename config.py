from __future__ import annotations

import os
from pathlib import Path


WORKSPACE = Path(os.getenv("CTMIA_WORKSPACE", "/home/ubuntu/.openclaw/workspace")).resolve()


SERVER_CHECKS = [
    {
        "id": "server",
        "name": "Servidor VPS",
        "description": "Infraestructura base de CTMIA/OpenClaw: gateway, APIs locales y servicios de soporte.",
        "topic": "proy-openclaw-ctmia",
        "paths": ["."],
        "ports": [
            {"name": "OpenClaw Gateway", "host": "127.0.0.1", "port": 18789},
            {"name": "SuiteData API", "host": "127.0.0.1", "port": 8090},
            {"name": "Partes trabajo", "host": "127.0.0.1", "port": 8095},
            {"name": "QR Libre", "host": "127.0.0.1", "port": 8097},
            {"name": "CTMIA Auth", "host": "127.0.0.1", "port": 8098},
        ],
        "urls": [
            {"name": "OpenClaw Gateway", "url": "http://127.0.0.1:18789/"},
            {"name": "Partes trabajo", "url": "http://127.0.0.1:8095/"},
            {"name": "SuiteData API", "url": "http://127.0.0.1:8090/api/health"},
            {"name": "QR Libre", "url": "http://127.0.0.1:8097/"},
            {"name": "CTMIA Auth", "url": "http://127.0.0.1:8098/"},
        ],
        "services": ["openclaw-gateway"],
    }
]


PROJECTS = [
    {
        "id": "ctm-erp",
        "name": "CTM ERP",
        "description": "ERP principal CTM en Progress/OpenEdge; proyecto externo monitorizado por carpeta y Git.",
        "topic": "proy-ctm-erp",
        "paths": ["CTM-ERP"],
    },
    {
        "id": "ctm-angular",
        "name": "CTM Angular",
        "description": "Frontend Angular del entorno CTM; proyecto externo monitorizado por carpeta y Git.",
        "topic": "proy-ctm-angular",
        "paths": ["CTM-ANGULAR"],
    },
    {
        "id": "partes-trabajo",
        "name": "Partes de trabajo",
        "description": "Aplicacion web para gestion de partes de trabajo.",
        "topic": "proy-partes-trabajo",
        "paths": ["partes-trabajo-web"],
        "environments": [
            {"name": "Local", "url": "http://127.0.0.1:8095/", "version": "monitorizada por puerto 8095"},
        ],
        "urls": [{"name": "Local", "url": "http://127.0.0.1:8095/"}],
        "ports": [{"name": "App local", "host": "127.0.0.1", "port": 8095}],
    },
    {
        "id": "suitedata",
        "name": "SuiteData IA",
        "description": "API IA de SuiteData para endpoints de integracion con CTM ERP.",
        "topic": "SuiteData IA",
        "paths": ["suitedata-api"],
        "environments": [
            {"name": "PROD", "url": "https://suitedata.apponline.es/", "version": "produccion"},
            {"name": "DEV", "url": "https://suitedata.apponline.es/dev", "version": "desarrollo"},
        ],
        "urls": [{"name": "API health", "url": "http://127.0.0.1:8090/api/health"}],
        "ports": [{"name": "API local", "host": "127.0.0.1", "port": 8090}],
    },
    {
        "id": "bi-importaciones",
        "name": "BI importaciones",
        "description": "Proyecto historico de importaciones BI; oculto por defecto al estar deprecado.",
        "topic": "proy-bi-importaciones",
        "deprecated": True,
        "paths": ["bi_cliente_import_ai", "CTM-BI-20260628", "bi_latest_zip_extract"],
    },
    {
        "id": "prestashop-erp",
        "name": "PrestaShop ERP",
        "description": "Integracion PrestaShop con ERP CTM; monitorizacion de carpeta/repositorio.",
        "topic": "proy-prestashop-erp",
        "paths": ["prestashop-ctmsoftware-erp"],
    },
    {
        "id": "albaran-ocr",
        "name": "OCR albaranes",
        "description": "Herramientas OCR para lectura y procesado de albaranes.",
        "topic": "proy-albaran-ocr",
        "paths": ["albaran-ocr"],
    },
    {
        "id": "midni-qr",
        "name": "miDNI / QR",
        "description": "Familia de validadores miDNI, PWA y utilidades QR.",
        "topic": "proy-midni-qr",
        "paths": [
            "midni-qr-validator",
            "midni-web-pwa",
            "ctmia-midni-v2",
            "ovh-ctmia-QR",
            "qr-libre",
            "qr-apk",
            "qr-hybrid-apk",
            "ctmia-decoder",
        ],
        "urls": [
            {"name": "miDNI PWA local", "url": "http://127.0.0.1:8092/"},
            {"name": "QR Libre local", "url": "http://127.0.0.1:8097/"},
        ],
        "environments": [
            {"name": "miDNI local", "url": "http://127.0.0.1:8092/", "version": "monitorizada por puerto 8092"},
            {"name": "QR Libre local", "url": "http://127.0.0.1:8097/", "version": "monitorizada por puerto 8097"},
        ],
        "ports": [
            {"name": "miDNI PWA", "host": "127.0.0.1", "port": 8092},
            {"name": "QR Libre", "host": "127.0.0.1", "port": 8097},
        ],
    },
    {
        "id": "pdf-utilities",
        "name": "Utilidades PDF",
        "description": "Nuevo gestor de endpoints PDF: vectorizacion, extraccion y utilidades de contenido.",
        "topic": "proy-pdf-vectorizer",
        "paths": ["pdf-content-toolkit"],
        "aliases": ["pdf-vectorizer", "PDF Content Toolkit"],
        "environments": [
            {"name": "PROD", "url": "https://135.125.196.124.sslip.io/pdf-vectorizer/", "version": "puerto 8091"},
            {"name": "DEV", "url": "https://135.125.196.124.sslip.io/pdf-vectorizer/dev/", "version": "puerto 18091"},
        ],
        "urls": [
            {"name": "PROD", "url": "https://135.125.196.124.sslip.io/pdf-vectorizer/"},
            {"name": "DEV", "url": "https://135.125.196.124.sslip.io/pdf-vectorizer/dev/"},
        ],
        "ports": [
            {"name": "PROD", "host": "127.0.0.1", "port": 8091},
            {"name": "DEV", "host": "127.0.0.1", "port": 18091},
        ],
    },
    {
        "id": "dashboard-hotel",
        "name": "Dashboard hotel",
        "description": "Dashboard operativo hotelero.",
        "topic": "proy-dashboard-hotel",
        "paths": ["hotel-ctm-dashboard"],
    },
    {
        "id": "ctmia-auth",
        "name": "CTMIA Auth",
        "description": "Servicio central de autenticacion de usuarios y autorizacion por proyecto.",
        "topic": "proy-openclaw-ctmia",
        "paths": ["ctmia-auth"],
        "environments": [
            {"name": "Local", "url": "http://127.0.0.1:8098/", "version": "monitorizada por puerto 8098"},
        ],
        "urls": [{"name": "CTMIA Auth", "url": "http://127.0.0.1:8098/"}],
        "ports": [{"name": "CTMIA Auth", "host": "127.0.0.1", "port": 8098}],
    },
    {
        "id": "openclaw-ctmia",
        "name": "OpenClaw / CTMIA",
        "description": "Herramientas internas OpenClaw, gateway y scripts de administracion CTMIA.",
        "topic": "proy-openclaw-ctmia",
        "paths": ["ctmia-workspace-tools", "ctmia-openclaw-gateway", "scripts"],
        "urls": [
            {"name": "OpenClaw Gateway", "url": "http://127.0.0.1:18789/"},
        ],
        "ports": [
            {"name": "OpenClaw Gateway", "host": "127.0.0.1", "port": 18789},
        ],
    },
    {
        "id": "test-center",
        "name": "CTMIA Test Center",
        "description": "Panel de checks, versionado y detalle de disco del workspace CTMIA.",
        "topic": "proy-test-center",
        "paths": ["test"],
        "environments": [
            {"name": "PROD", "url": "https://ctmia.apponline.es/test-center/", "version": "puerto 8100"},
            {"name": "DEV", "url": "https://ctmia.apponline.es/test-center/dev/", "version": "puerto 18100"},
        ],
        "urls": [{"name": "DEV health", "url": "http://127.0.0.1:18100/api/health"}],
        "ports": [{"name": "DEV", "host": "127.0.0.1", "port": 18100}],
    },
]
