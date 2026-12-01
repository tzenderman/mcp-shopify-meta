"""Guardrail: production must install exactly what uv.lock pins.

`pip install -e .` resolves fresh from the pyproject ranges at every build, so
the dependency set that was audited (uv.lock) is not what runs. The build must
install from the lock, fail if the lock is stale, and the server must run from
that environment.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RENDER_YAML = (ROOT / "render.yaml").read_text()
INSTALL_SCRIPT = (ROOT / "scripts" / "install_deps.sh").read_text()
BOOTSTRAP = (ROOT / "scripts" / "bootstrap-requirements.txt").read_text()


def _command(key: str) -> str:
    for line in RENDER_YAML.splitlines():
        if line.strip().startswith(f"{key}:"):
            return line.split(":", 1)[1].strip()
    raise AssertionError(f"{key} not found in render.yaml")


def test_build_runs_the_install_script():
    assert _command("buildCommand") == "./scripts/install_deps.sh"


def test_build_installs_from_lockfile_and_fails_if_stale():
    assert "uv sync --locked" in INSTALL_SCRIPT
    assert "--no-dev" in INSTALL_SCRIPT


def test_build_never_resolves_from_pyproject_ranges():
    assert "pip install -e" not in INSTALL_SCRIPT


def test_installers_are_hash_checked_before_use():
    assert "--require-hashes" in INSTALL_SCRIPT
    assert "-r scripts/bootstrap-requirements.txt" in INSTALL_SCRIPT
    # Render's image ships its own uv; only the hash-checked one may run.
    assert "python -m uv sync" in INSTALL_SCRIPT


def test_bootstrap_pins_pip_and_uv_exactly_with_hashes():
    for name in ("pip", "uv"):
        block = BOOTSTRAP.split(f"\n{name}==", 1)[1].split("\n", 1)
        assert block[0].rstrip(" \\")[0].isdigit(), block[0]
        assert "--hash=sha256:" in block[1].split("==", 1)[0]


def test_start_runs_from_the_locked_environment():
    assert _command("startCommand").startswith(".venv/bin/python -m shopify_meta.server_http")
