#!/usr/bin/env bash
set -euo pipefail

python3 -m py_compile app.py checks.py config.py
grep -q "/api/version" app.py
grep -q "/api/health" app.py
grep -q "envVersion" static/index.html
grep -q "DEV ver." static/app.js
test -s VERSION
