"""Lanceur de la préparation de nomenclature PPC depuis le dossier du kit.

    python preparer.py kicad.csv solidworks.xlsx sbom.cdx.json -o Nomenclature_preparee.xlsx
    python preparer.py M=pieces.csv E=composants.csv --produit produit.json
    python preparer.py --help                            toutes les options
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "outil"))

from radar_obsolescence.preparation.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
