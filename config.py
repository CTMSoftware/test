from __future__ import annotations

from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[1]


SERVER_CHECKS = [
    {
        "id": "server",
        "name": "Servidor VPS",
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
        "topic": "proy-ctm-erp",
        "paths": ["CTM-ERP"],
    },
    {
        "id": "ctm-angular",
        "name": "CTM Angular",
        "topic": "proy-ctm-angular",
        "paths": ["CTM-ANGULAR"],
    },
    {
        "id": "partes-trabajo",
        "name": "Partes de trabajo",
        "topic": "proy-partes-trabajo",
        "paths": ["partes-trabajo-web"],
        "urls": [{"name": "Web local", "url": "http://127.0.0.1:8095/"}],
        "ports": [{"name": "App local", "host": "127.0.0.1", "port": 8095}],
    },
    {
        "id": "suitedata",
        "name": "SuiteData IA",
        "topic": "SuiteData IA",
        "paths": ["suitedata-api"],
        "urls": [{"name": "API health", "url": "http://127.0.0.1:8090/api/health"}],
        "ports": [{"name": "API local", "host": "127.0.0.1", "port": 8090}],
    },
    {
        "id": "bi-importaciones",
        "name": "BI importaciones",
        "topic": "proy-bi-importaciones",
        "deprecated": True,
        "paths": ["bi_cliente_import_ai", "CTM-BI-20260628", "bi_latest_zip_extract"],
    },
    {
        "id": "prestashop-erp",
        "name": "PrestaShop ERP",
        "topic": "proy-prestashop-erp",
        "paths": ["prestashop-ctmsoftware-erp"],
    },
    {
        "id": "albaran-ocr",
        "name": "OCR albaranes",
        "topic": "proy-albaran-ocr",
        "paths": ["albaran-ocr"],
    },
    {
        "id": "midni-qr",
        "name": "miDNI / QR",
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
        "ports": [
            {"name": "miDNI PWA", "host": "127.0.0.1", "port": 8092},
            {"name": "QR Libre", "host": "127.0.0.1", "port": 8097},
        ],
    },
    {
        "id": "pdf-vectorizer",
        "name": "PDF Content Toolkit",
        "topic": "proy-pdf-vectorizer",
        "paths": ["pdf-content-toolkit"],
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
        "topic": "proy-dashboard-hotel",
        "paths": ["hotel-ctm-dashboard"],
    },
    {
        "id": "openclaw-ctmia",
        "name": "OpenClaw / CTMIA",
        "topic": "proy-openclaw-ctmia",
        "paths": ["ctmia-workspace-tools", "ctmia-auth", "scripts"],
        "urls": [
            {"name": "OpenClaw Gateway", "url": "http://127.0.0.1:18789/"},
            {"name": "CTMIA Auth", "url": "http://127.0.0.1:8098/"},
        ],
        "ports": [
            {"name": "OpenClaw Gateway", "host": "127.0.0.1", "port": 18789},
            {"name": "CTMIA Auth", "host": "127.0.0.1", "port": 8098},
        ],
    },
    {
        "id": "test-center",
        "name": "CTMIA Test Center",
        "topic": "proy-test-center",
        "paths": ["test"],
        "urls": [{"name": "Panel local", "url": "http://127.0.0.1:8100/"}],
        "ports": [{"name": "Panel local", "host": "127.0.0.1", "port": 8100}],
    },
]
