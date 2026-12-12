"""Enrichissement de la nomenclature préparée : chaque valeur ajoutée porte sa source et sa confiance.

Confiance : « fichier » (repris du fichier déposé), A (source sûre : format, CAO, distributeur),
B (déduction fiable : matière, nom reconnu), C (estimation par défaut, à vérifier).
Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import re
from datetime import date

from ..nomenclature import oui
from . import referentiels as R
from .formats import poser


def enrichir_ligne(l: dict):
    dom = str(l.get("domaine", "")).upper()[:1]
    des = str(l.get("designation", ""))
    if dom == "E":
        p = l.get("_profil") or R.profil(str(l.get("id", "")), des)
        l["_profil"] = p
        if p in R.PROFILS:
            nom, cat, compo, catinv = R.PROFILS[p]
            source = f"profil « {nom.lower()} » (repère ou désignation)"
            poser(l, "categorie_acv", cat, source, "B")
            poser(l, "composition", compo, source, "C")
            poser(l, "categorie_inventaire", catinv, source, "B")
            poser(l, "unite_flux", "kg", source, "B")
        b = l.get("_boitier") or R.boitier(des)
        m = R.masse_boitier(b)
        if m is not None and l.get("masse_unitaire_g") in (None, ""):
            poser(l, "masse_unitaire_g", m, f"table PPC des masses par boîtier ({b})", "C")
            poser(l, "confiance_masse", "C", "estimation", "C")
            poser(l, "source_masse", f"Estimation par boîtier {b} (table PPC, indicative)", "estimation", "C")
        if l.get("masse_unitaire_g") in (None, ""):
            m, quoi = R.masse_usuelle(p, des, l.get("_valeur", ""), l.get("_empreinte", ""))
            if m is not None:
                poser(l, "masse_unitaire_g", m, f"table PPC, {quoi}", "C")
                poser(l, "confiance_masse", "C", "estimation", "C")
                poser(l, "source_masse", f"Estimation : {quoi} (table PPC, indicative)", "estimation", "C")
        if l.get("_origine"):
            poser(l, "zone_provenance", _zone(l["_origine"]), "pays d'origine du fichier", "A")
            poser(l, "statut_provenance", "Confirmé", "pays d'origine du fichier", "A")
    elif dom == "M":
        poser(l, "categorie_acv", "Étiquetage" if re.search(r"étiquette|label", des, re.I) else "Mécanique et boîtier",
              "domaine mécanique", "B")
        cat = R.categorie_matiere(l.get("composition", ""))
        if cat:
            poser(l, "categorie_inventaire", cat, "matière indiquée", "B")
        else:
            cat = R.categorie_matiere(des)
            poser(l, "categorie_inventaire", cat, "matière lue dans la désignation", "C")
            if cat and not l.get("composition"):
                poser(l, "composition", cat.split(",")[0].replace(" injecté", "").replace(" usiné", ""),
                      "matière lue dans la désignation", "C")
        poser(l, "unite_flux", "kg", "domaine mécanique", "B")
        if R.RE_SPECIFIQUE.search(des):
            poser(l, "piece_specifique", "oui", "désignation (moule, outillage, pièce dédiée)", "B")
        elif R.RE_NORMALISEE.search(des) or R.RE_NORMALISEE.search(str(l.get("reference_fabricant", ""))):
            poser(l, "piece_specifique", "non", "pièce normalisée reconnue à la désignation", "B")
            poser(l, "interface_standard", "oui", "pièce normalisée reconnue à la désignation", "C")
        if l.get("_origine"):
            poser(l, "zone_provenance", _zone(l["_origine"]), "pays d'origine du fichier", "A")
    elif dom == "L":
        nom = str(l.get("paquet", "")).strip().lower()
        nom_court = re.sub(r"[\d.]+$", "", nom.split("/")[-1].split(":")[-1])
        produit = R.PRODUITS_EOL.get(nom) or R.PRODUITS_EOL.get(nom_court)
        type_l = l.get("_type_logiciel", "")
        if produit and not l.get("logiciel_produit"):
            poser(l, "logiciel_produit", produit, "nom reconnu sur endoflife.date", "B")
            version = str(l.get("paquet_version", ""))
            poser(l, "logiciel_version", _version_courte(version, produit), "version de la SBOM", "B")
        if l.get("paquet") and not l.get("ecosysteme") and not l.get("logiciel_produit") and not l.get("depot"):
            l["_non_suivi"] = True
        if type_l in ("operating-system", "firmware") or l.get("logiciel_produit"):
            l["_socle"] = True
    usure = R.usure_probable(des)
    if usure and l.get("piece_usure") in (None, ""):
        l["_usure_probable"] = usure


def _version_courte(version: str, produit: str) -> str:
    """endoflife.date suit des cycles : 3.11.4 -> 3.11 pour Python, 12.5 -> 12 pour Debian."""
    m = re.search(r"(\d+)(?:\.(\d+))?", version or "")
    if not m:
        return version
    if produit in ("debian", "nodejs", "android", "electron", "angular", "postgresql") or not m.group(2):
        return m.group(1)
    return f"{m.group(1)}.{m.group(2)}"


ZONES = {"europe": ["fr", "france", "de", "germany", "allemagne", "it", "italy", "italie", "es", "spain", "espagne",
                    "nl", "pl", "cz", "pt", "be", "at", "se", "fi", "dk", "ie", "hu", "ro", "uk", "gb", "ch"],
         "asie": ["cn", "china", "chine", "tw", "taiwan", "jp", "japan", "japon", "kr", "korea", "corée", "my",
                  "malaysia", "malaisie", "th", "thailand", "ph", "philippines", "vn", "vietnam", "in", "india",
                  "inde", "sg", "singapore", "id", "indonesia"],
         "amérique du nord": ["us", "usa", "united states", "états-unis", "ca", "canada", "mx", "mexico", "mexique"]}


def _zone(origine: str) -> str:
    o = str(origine).strip().lower()
    for zone, codes in ZONES.items():
        if o in codes or any(o.startswith(c + " ") for c in codes if len(c) > 2):
            return {"europe": "Europe", "asie": "Asie", "amérique du nord": "Amérique du Nord"}[zone]
    return "Autre"


def enrichir_en_ligne(lignes: list[dict], cache, journal: list[str]):
    """Interroge les distributeurs configurés (Mouser, DigiKey, Farnell, Nexar) pour les composants
    électroniques : fabricant et statut de cycle de vie, avec la source et la date."""
    from ..analyse import _ordre_sources
    from ..sources import ErreurSource
    actives = [(n, s) for n, s in _ordre_sources() if s.disponible()]
    if not actives:
        journal.append("Aucune source de composants configurée : enrichissement en ligne non fait "
                       "(voir configurer_cles_windows.bat).")
        return
    jour = date.today().isoformat()
    n_ok, n_statut = 0, 0
    for l in lignes:
        if str(l.get("domaine", "")).upper()[:1] != "E" or not l.get("reference_fabricant"):
            continue
        trouve = False
        # on passe à la source suivante tant qu'aucune ne donne de statut : un composant présent
        # chez un distributeur sans statut (fréquent pour les passifs chez Mouser) peut en avoir un ailleurs
        for nom, source in actives:
            try:
                r = source.analyser(str(l["reference_fabricant"]).strip(), cache)
            except ErreurSource as e:
                journal.append(f"{l.get('id')} : {nom} indisponible ({e})")
                continue
            if not r.get("trouve"):
                continue
            trouve = True
            poser(l, "fabricant", r.get("fabricant"), f"{nom}, {jour}", "A")
            if r.get("remplacement"):
                poser(l, "alternative_reference", r["remplacement"], f"{nom} (remplacement suggéré)", "B")
                poser(l, "alternative_statut", "Suggérée", f"{nom}", "B")
                poser(l, "alternative_source", f"Distributeur {nom}", f"{nom}", "B")
            if r.get("statut") not in (None, "", "INCONNU"):
                poser(l, "statut_cycle_vie", r["statut"], f"{nom}, {jour}", "A")
                n_statut += 1
                break
        n_ok += trouve
    journal.append(f"Enrichissement en ligne : {n_ok} composant(s) trouvé(s) chez un distributeur, "
                   f"dont {n_statut} avec un statut de cycle de vie.")
