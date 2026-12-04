"""Préparer la nomenclature commune PPC à partir des fichiers existants.

    python -m radar_obsolescence.preparation kicad.csv solidworks.xlsx sbom.cdx.json -o Nomenclature_preparee.xlsx
    python -m radar_obsolescence.preparation M=pieces.csv E=composants.csv --produit produit.json --en-ligne

Préfixe facultatif M=, E= ou L= pour imposer le domaine d'un tableau dont le format n'est pas reconnu.
Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import argparse
import sys

from . import ecrire, preparer


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="radar_obsolescence.preparation",
                                 description="Prépare la nomenclature commune PPC à partir d'exports de CAO "
                                             "électronique (KiCad, Altium), de CAO mécanique (SolidWorks, Onshape), "
                                             "de SBOM (CycloneDX, SPDX) ou de tableaux CSV et Excel.")
    ap.add_argument("fichiers", nargs="+", help="Fichiers à lire ; préfixe M=, E= ou L= pour imposer le domaine")
    ap.add_argument("-o", "--sortie", default="Nomenclature_preparee.xlsx", help="Classeur produit (défaut : Nomenclature_preparee.xlsx)")
    ap.add_argument("-p", "--produit", help="Fiche produit JSON (nom, date_mise_marche, duree_vie_cible_ans...)")
    ap.add_argument("--nom", help="Nom du produit (si pas de fiche produit)")
    ap.add_argument("--en-ligne", action="store_true",
                    help="Interroger les distributeurs configurés (Mouser, DigiKey, Farnell, Nexar) : fabricant, statut")
    ap.add_argument("--cache", default=".cache_radar", help="Dossier du cache (défaut : .cache_radar)")
    args = ap.parse_args(argv)
    cache = None
    if args.en_ligne:
        from ..sources import Cache
        cache = Cache(args.cache)
    produit = args.produit
    if args.nom:
        produit = {"nom": args.nom} if not produit else produit
    prep = preparer(args.fichiers, produit, en_ligne=args.en_ligne, cache=cache)
    if args.nom and isinstance(prep.produit, dict):
        prep.produit.setdefault("nom", args.nom)
    for imp in prep.imports:
        print(f"{imp.fichier} : {imp.format}, {len(imp.lignes)} ligne(s)" + (f" ({' ; '.join(imp.notes)})" if imp.notes else ""))
    for j in prep.journal:
        print(j)
    chemin = ecrire(prep, args.sortie)
    p1 = sum(q["priorite"] == 1 for q in prep.questions)
    print(f"Classeur préparé : {chemin} ({len(prep.lignes)} lignes, {len(prep.questions)} questions dont {p1} prioritaires).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
