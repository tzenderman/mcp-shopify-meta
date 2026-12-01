#!/usr/bin/env bash
# Render's build command: installs exactly what uv.lock pins (uv checks every package's hash), with
# pip and uv themselves hash-checked from scripts/bootstrap-requirements.txt. --locked fails the build
# if uv.lock is stale against pyproject.toml. The project itself isn't installed (Render runs it as
# `python -m` from the checkout), so no build backend is fetched unchecked. Python comes from
# .python-version; uv never downloads its own.
set -euo pipefail

cd "$(dirname "$0")/.."
python -m pip install --quiet --require-hashes --only-binary :all: -r scripts/bootstrap-requirements.txt
# In the build log: which Python, pip and uv this build actually used.
python --version && python -m pip --version && python -m uv --version
UV_PYTHON_DOWNLOADS=never python -m uv sync --locked --no-dev --no-install-project --python "$(command -v python)"
