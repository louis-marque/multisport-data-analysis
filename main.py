"""Point d'entree principal de l'application."""

from __future__ import annotations

import sys
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def main() -> None:
    """Lance l'interface graphique Tkinter."""
    from interface.data_browser import main as tkinter_main

    tkinter_main()


if __name__ == "__main__":
    main()
