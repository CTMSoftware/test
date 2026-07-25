from __future__ import annotations

import os
from pathlib import Path


WORKSPACE = Path(os.getenv("CTMIA_WORKSPACE", "/home/ubuntu/.openclaw/workspace")).resolve()


SERVER_CHECKS = [
    {
        "id": "server",
        "name": "Servidor VPS",
        "description": "Infraestructura base de CTMIA/OpenClaw: gateway, APIs locales y servicios de soporte.",
        "version": "runtime",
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
        "repository": "https://github.com/CTMSoftware/CTM-ERP",
        "external_link_only": True,
    },
    {
        "id": "ctm-angular",
        "name": "CTM Angular",
        "description": "Frontend Angular del entorno CTM; proyecto externo monitorizado por carpeta y Git.",
        "topic": "proy-ctm-angular",
        "paths": ["CTM-ANGULAR"],
        "repository": "https://github.com/CTMSoftware/CTM-ANGULAR",
        "external_link_only": True,
    },
    {
        "id": "partes-trabajo",
        "name": "Partes de trabajo",
        "description": "Aplicacion web para gestion de partes de trabajo.",
        "topic": "proy-partes-trabajo",
        "paths": ["partes-trabajo-web"],
        "repository": "https://github.com/CTMSoftware/partes-trabajo-web",
        "environments": [
            {"name": "PROD", "url": "https://partes.apponline.es/", "version": "puerto 8095"},
            {"name": "DEV", "url": "https://partes.apponline.es/dev/", "version": "puerto 18095"},
        ],
        "urls": [{"name": "PROD local", "url": "http://127.0.0.1:8095/"}],
        "ports": [
            {"name": "PROD", "host": "127.0.0.1", "port": 8095},
            {"name": "DEV", "host": "127.0.0.1", "port": 18095},
        ],
    },
    {
        "id": "suitedata",
        "name": "SuiteData IA",
        "description": "API IA de SuiteData para endpoints de integracion con CTM ERP.",
        "topic": "SuiteData IA",
        "paths": ["suitedata-api"],
        "repository": "https://github.com/CTMSoftware/suitedata-api",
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
        "description": "Importadores y utilidades historicas de ficheros BI.",
        "topic": "proy-bi-importaciones",
        "paths": ["bi_cliente_import_ai", "CTM-BI-20260628", "bi_latest_zip_extract"],
        "repository": "https://github.com/CTMSoftware/bi_cliente_import_ai",
    },
    {
        "id": "prestashop-erp",
        "name": "PrestaShop ERP",
        "description": "Integracion PrestaShop con ERP CTM; monitorizacion de carpeta/repositorio.",
        "topic": "proy-prestashop-erp",
        "paths": ["prestashop-ctmsoftware-erp"],
        "repository": "https://github.com/CTMSoftware/prestashop-ctmsoftware-erp",
        "external_link_only": True,
    },
    {
        "id": "albaran-ocr",
        "name": "OCR albaranes",
        "description": "Herramientas OCR para lectura y procesado de albaranes.",
        "topic": "proy-albaran-ocr",
        "paths": ["albaran-ocr"],
        "repository": "https://github.com/CTMSoftware/albaran-ocr",
        "environments": [
            {"name": "PROD", "url": "https://135.125.196.124.sslip.io/albaran-ocr/", "version": "puerto 8102"},
            {"name": "DEV", "url": "https://135.125.196.124.sslip.io/albaran-ocr/dev/", "version": "puerto 18102"},
        ],
        "ports": [
            {"name": "PROD", "host": "127.0.0.1", "port": 8102},
            {"name": "DEV", "host": "127.0.0.1", "port": 18102},
        ],
    },
    {
        "id": "midni-qr",
        "name": "miDNI / QR",
        "description": "Familia de validadores miDNI, PWA y utilidades QR.",
        "topic": "proy-midni-qr",
        "repository": "https://github.com/CTMSoftware/midni-web-pwa",
        "paths": [
            "midni-qr-validator",
            "midni-web-pwa",
            "ctmia-midni-v2",
            "ovh-ctmia-QR",
            "qr-apk",
            "qr-hybrid-apk",
            "ctmia-decoder",
        ],
        "urls": [
            {"name": "miDNI PWA local", "url": "http://127.0.0.1:8092/"},
        ],
        "environments": [
            {"name": "miDNI PROD", "url": "https://midni.ctmsoftware.ovh/", "version": "puerto 8092"},
            {"name": "miDNI DEV", "url": "https://135.125.196.124.sslip.io/midni/dev/", "version": "puerto 18092"},
        ],
        "ports": [
            {"name": "miDNI PWA", "host": "127.0.0.1", "port": 8092},
            {"name": "miDNI PWA DEV", "host": "127.0.0.1", "port": 18092},
        ],
    },
    {
        "id": "qr-libre",
        "name": "QR Libre",
        "description": "Aplicacion web/APK para lectura, creacion, historico y manual de QR.",
        "topic": "proy-qr-libre",
        "paths": ["qr-libre", "qr-apk", "qr-hybrid-apk"],
        "repository": "https://github.com/CTMSoftware/qr-libre",
        "urls": [
            {"name": "QR Libre local", "url": "http://127.0.0.1:8097/"},
        ],
        "environments": [
            {"name": "PROD", "url": "https://ctmia.apponline.es/qr-libre/", "version": "puerto 8097"},
            {"name": "DEV", "url": "https://ctmia.apponline.es/qr-libre/dev/", "version": "puerto 18097"},
        ],
        "ports": [
            {"name": "QR Libre", "host": "127.0.0.1", "port": 8097},
            {"name": "QR Libre DEV", "host": "127.0.0.1", "port": 18097},
        ],
    },
    {
        "id": "pdf-utilities",
        "name": "Utilidades PDF",
        "description": "Nuevo gestor de endpoints PDF: vectorizacion, extraccion y utilidades de contenido.",
        "topic": "proy-pdf-vectorizer",
        "paths": ["pdf-content-toolkit"],
        "repository": "https://github.com/CTMSoftware/pdf-vectorizer-app",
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
        "repository": "https://github.com/CTMSoftware/hotel-ctm-dashboard",
        "environments": [
            {"name": "PROD", "url": "https://135.125.196.124.sslip.io/dashboard-hotel/", "version": "release estatica"},
            {"name": "DEV", "url": "https://135.125.196.124.sslip.io/dashboard-hotel/dev/", "version": "release estatica"},
        ],
    },
    {
        "id": "mnto-hotel",
        "name": "Mantenimiento hotel",
        "description": "Aplicacion de mantenimiento hotelero con partes, trabajos y catalogo interno.",
        "topic": "proy-mnto-hotel",
        "paths": ["mnto-hotel-web"],
        "repository": "https://github.com/CTMSoftware/mnto-hotel-web",
        "environments": [
            {"name": "PROD", "url": "https://suitedata.ctmsoftware.es/mnto-hotel/", "version": "puerto 8099"},
            {"name": "DEV", "url": "https://suitedata.ctmsoftware.es/mnto-hotel/dev/", "version": "puerto 18099"},
        ],
        "urls": [{"name": "PROD version", "url": "http://127.0.0.1:8099/api/version"}],
        "ports": [
            {"name": "PROD", "host": "127.0.0.1", "port": 8099},
            {"name": "DEV", "host": "127.0.0.1", "port": 18099},
        ],
    },
    {
        "id": "gobernanta-hotel",
        "name": "Hoteles gobernanta",
        "description": "Aplicacion web para operativa de gobernanta hotelera.",
        "topic": "proy-hoteles-gobernanta",
        "paths": ["gobernanta-hotel-web"],
        "repository": "https://github.com/CTMSoftware/gobernanta-hotel-web",
        "environments": [
            {"name": "PROD", "url": "https://suitedata.ctmsoftware.es/gobernanta/", "version": "puerto 8118"},
            {"name": "DEV", "url": "https://suitedata.ctmsoftware.es/gobernanta/dev/", "version": "puerto 18118"},
        ],
        "urls": [
            {"name": "PROD version", "url": "http://127.0.0.1:8118/api/version"},
            {"name": "DEV version", "url": "http://127.0.0.1:18118/api/version"},
        ],
        "ports": [
            {"name": "PROD", "host": "127.0.0.1", "port": 8118},
            {"name": "DEV", "host": "127.0.0.1", "port": 18118},
        ],
        "services": ["gobernanta-hotel", "gobernanta-hotel-dev"],
    },
    {
        "id": "openedge-gateway",
        "name": "OpenEdge Gateway",
        "description": "Gateway web/documentacion para endpoints OpenEdge publicados en CTMIA.",
        "topic": "proy-openedge-gateway",
        "paths": ["ctmia-openclaw-gateway"],
        "environments": [
            {"name": "PROD", "url": "https://ctmia.apponline.es/openedge-gateway/", "version": "release estatica"},
            {"name": "DEV", "url": "https://ctmia.apponline.es/openedge-gateway/dev/", "version": "release estatica"},
        ],
    },
    {
        "id": "ctmia-auth",
        "name": "CTMIA Auth",
        "description": "Servicio central de autenticacion de usuarios y autorizacion por proyecto.",
        "topic": "proy-openclaw-ctmia",
        "depends_on": [{"id": "server", "name": "Servidor VPS"}],
        "paths": ["ctmia-auth"],
        "repository": "https://github.com/CTMSoftware/ctmia-auth",
        "environments": [
            {"name": "PROD", "url": "https://suitedata.ctmsoftware.es/ctmia-auth/", "version": "puerto 8098"},
            {"name": "DEV", "url": "https://suitedata.ctmsoftware.es/ctmia-auth/dev/", "version": "desarrollo"},
            {"name": "Local", "url": "http://127.0.0.1:8098/", "version": "puerto 8098"},
        ],
        "urls": [{"name": "CTMIA Auth", "url": "http://127.0.0.1:8098/"}],
        "ports": [{"name": "CTMIA Auth", "host": "127.0.0.1", "port": 8098}],
    },
    {
        "id": "openclaw-ctmia",
        "name": "OpenClaw / CTMIA",
        "description": "Herramientas internas OpenClaw, gateway y scripts de administracion CTMIA.",
        "topic": "proy-openclaw-ctmia",
        "depends_on": [{"id": "server", "name": "Servidor VPS"}],
        "paths": ["ctmia-workspace-tools", "ctmia-openclaw-gateway", "scripts"],
        "repository": "https://github.com/CTMSoftware/ctmia-workspace-tools",
        "urls": [
            {"name": "OpenClaw Gateway", "url": "http://127.0.0.1:18789/"},
        ],
        "ports": [
            {"name": "OpenClaw Gateway", "host": "127.0.0.1", "port": 18789},
        ],
    },
    {
        "id": "ctmia-infra",
        "name": "CTMIA Infra",
        "description": "Repositorio de infraestructura, despliegues, Caddy, servicios y estandar DEV/PROD.",
        "topic": "proy-openclaw-ctmia",
        "depends_on": [{"id": "server", "name": "Servidor VPS"}],
        "paths": ["ctmia-infra"],
        "repository": "https://github.com/CTMSoftware/ctmia-infra",
    },
    {
        "id": "python-tools",
        "name": "Herramientas Python",
        "description": "Repositorio auxiliar Python para utilidades CTM/OpenEdge.",
        "topic": "proy-openclaw-ctmia",
        "paths": ["PYTHON"],
        "repository": "https://github.com/CTMSoftware/PYTHON",
    },
    {
        "id": "happy-tech-log",
        "name": "Happy Tech Log",
        "description": "Aplicacion/log tecnico auxiliar del workspace CTMIA.",
        "topic": "proy-openclaw-ctmia",
        "paths": ["happy-tech-log"],
        "repository": "https://github.com/CTMSoftware/happy-tech-log",
    },
    {
        "id": "skill-panel",
        "name": "Skill Panel",
        "description": "Panel local de consulta de skills OpenClaw.",
        "topic": "proy-openclaw-ctmia",
        "paths": ["skill-panel"],
        "environments": [
            {"name": "PROD", "url": "https://skillpanel.135.125.196.124.sslip.io/", "version": "puerto 8791"},
        ],
        "ports": [{"name": "PROD", "host": "127.0.0.1", "port": 8791}],
    },
    {
        "id": "test-center",
        "name": "Panel de control central",
        "description": "Panel central de proyectos CTMIA: accesos DEV/PROD, checks, versionado y detalle de disco.",
        "topic": "proy-test-center",
        "depends_on": [{"id": "ctmia-auth", "name": "CTMIA Auth"}],
        "paths": ["test"],
        "repository": "https://github.com/CTMSoftware/test",
        "environments": [
            {"name": "PROD", "url": "https://ctmia.apponline.es/test-center/", "version": "puerto 8100"},
            {"name": "DEV", "url": "https://ctmia.apponline.es/test-center/dev/", "version": "puerto 18100"},
        ],
        "urls": [{"name": "DEV health", "url": "http://127.0.0.1:18100/api/health"}],
        "ports": [{"name": "DEV", "host": "127.0.0.1", "port": 18100}],
    },
]
