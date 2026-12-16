"""Préparation de la nomenclature commune PPC à partir des fichiers que l'on a déjà.

On dépose un ou plusieurs exports (CAO électronique, CAO mécanique, SBOM logicielle, tableau quelconque) ;
l'outil reconnaît le format, fusionne, enrichit chaque ligne avec la trace de la source et de la confiance,
et liste les seules questions qui changent le résultat. La nomenclature commune complète devient un
résultat, plus un formulaire à remplir.

    python -m radar_obsolescence.preparation kicad.csv solidworks.xlsx sbom.cdx.json -o Nomenclature_preparee.xlsx

Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .enrichir import enrichir_en_ligne, enrichir_ligne
from .formats import Import, lire
from .questions import questions as lister_questions

CHAMPS_PRODUIT = ("nom", "date_mise_marche", "duree_vie_cible_ans", "duree_support_annoncee_ans", "categorie_ords",
                  "temperature_ambiante_max_c", "temperature_ambiante_moyenne_c", "echauffement_interne_c",
                  "heures_fonctionnement_an", "duree_coupure_cible_h", "exposition_climat_usage")


@dataclass
class Preparation:
    imports: list[Import]
    lignes: list[dict]
    produit: dict
    questions: list[dict] = field(default_factory=list)
    journal: list[str] = field(default_factory=list)


def _identifiants_uniques(lignes: list[dict]):
    vus = {}
    for l in lignes:
        ident = str(l.get("id", "")).strip()
        if not ident:
            dom = str(l.get("domaine", "X")).upper()[:1] or "X"
            n = sum(1 for x in lignes if str(x.get("domaine", "")).upper()[:1] == dom and x.get("id"))
            ident = f"{dom}{n + 1:02d}"
            l["id"] = ident
            l.setdefault("_trace", {})["id"] = ("numérotation automatique", "A")
        if ident in vus:
            vus[ident] += 1
            l["id"] = f"{ident}-{vus[ident]}"
        else:
            vus[ident] = 1


def preparer(fichiers: list[str], produit: dict | str | None = None, en_ligne: bool = False,
             cache=None) -> Preparation:
    imports = [lire(f) for f in fichiers]
    lignes = [l for imp in imports for l in imp.lignes]
    if isinstance(produit, (str, Path)):
        produit = json.loads(Path(produit).read_text(encoding="utf-8"))
    produit = {k: v for k, v in (produit or {}).items() if k in CHAMPS_PRODUIT and v not in (None, "")}
    journal: list[str] = []
    for l in lignes:
        enrichir_ligne(l)
    _identifiants_uniques(lignes)
    if en_ligne:
        if cache is None:
            from ..sources import Cache
            cache = Cache(".cache_radar")
        enrichir_en_ligne(lignes, cache, journal)
    return Preparation(imports, lignes, produit, lister_questions(lignes, produit), journal)


def ecrire(prep: Preparation, chemin: str | Path, tableau_de_bord: bool = True) -> Path:
    """Écrit le classeur préparé, son résumé JSON et, à côté, le tableau de bord HTML (même nom)."""
    from .classeur_sortie import ecrire_classeur
    from .tableau_de_bord import ecrire_tableau_de_bord
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    chemin = ecrire_classeur(prep, Path(chemin))
    if tableau_de_bord:
        ecrire_tableau_de_bord(prep, chemin.with_suffix(".html"), liens={"Classeur préparé (Excel)": chemin.name})
    return chemin
