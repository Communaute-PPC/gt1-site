"""Lanceur du repère de solidité des fournisseurs PPC depuis le dossier du kit.

    python fournisseurs.py fournisseurs.csv -o repere        lit le BODACC et le répertoire des entreprises
    python fournisseurs.py --suggerer "Nom de la société"    propose des SIREN
    python fournisseurs.py --exemple -o exemple_fournisseurs  exemple fictif, sans réseau
    python fournisseurs.py --help                            toutes les options

Premier niveau de vigilance, pas une analyse financière. Méthode pour aller plus loin :
https://gt1.perennite-programmee-circulaire.org/economie/repere-fournisseurs/
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "outil"))

from radar_obsolescence.fournisseurs import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
