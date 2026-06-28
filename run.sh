#!/usr/bin/env python3
"""Script de inicialização — baixa dados, treina modelo e sobe o servidor."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
VENV = BACKEND / ".venv"


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print(f"\n>>> {' '.join(cmd)}")
    subprocess.check_call(cmd, cwd=cwd or ROOT)


def main() -> int:
    if not VENV.exists():
        run([sys.executable, "-m", "venv", str(VENV)])
    pip = VENV / "bin" / "pip"
    python = VENV / "bin" / "python"
    run([str(pip), "install", "-r", "requirements.txt"], cwd=BACKEND)

    print("\n=== Cronos pronto. Iniciando servidor em http://127.0.0.1:8000 ===\n")
    run([str(VENV / "bin" / "uvicorn"), "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"], cwd=BACKEND)
    return 0


if __name__ == "__main__":
    sys.exit(main())
