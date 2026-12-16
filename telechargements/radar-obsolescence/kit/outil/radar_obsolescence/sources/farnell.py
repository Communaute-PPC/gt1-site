"""Farnell (element14) Product Search API (optionnel, clé gratuite) : statut catalogue et alternatives.

Clé : compte sur https://partner.element14.com, puis « Register » pour obtenir une clé
de 24 caractères. Variables : FARNELL_API_KEY, et FARNELL_STORE pour le site interrogé
(défaut fr.farnell.com).

Conditions d'utilisation de l'API (« Terms of Use for API ») : pas de base de données
constituée à partir des réponses, pas de copie en cache plus de 48 heures. Les réponses
sont donc gardées dans un sous-dossier du cache, purgé à chaque exécution de tout fichier
de plus de 47 heures.

Farnell donne un statut de catalogue (« STOCKED », « NO_LONGER_MANUFACTURED »,
« NO_LONGER_STOCKED »...) et indique si des alternatives existent sur la fiche produit ;
ce n'est pas un statut de cycle de vie du fabricant au sens strict.
"""

from __future__ import annotations

import json
import os
import time
import urllib.parse

from . import Cache, ErreurSource, get_json
from .composants import normaliser_mpn

URL_API = "https://api.element14.com/catalog/products"
DUREE_MAX = 47 * 3600  # marge sous les 48 heures autorisées
_dernier_appel = 0.0
_purge_faite = False

# statut catalogue Farnell -> référentiel du radar. Seuls les statuts d'arrêt sont concluants :
# « STOCKED » dit que Farnell a du stock, pas que le fabricant produit encore (essai du 13/11 :
# une embase en fin de vie et une pile obsolète chez Mouser et DigiKey étaient « STOCKED »).
# Un statut non concluant laisse la main à la source suivante.
STATUTS = {
    "NO_LONGER_MANUFACTURED": "OBSOLETE",
    "NO_LONGER_STOCKED": "ARRET_DISTRIBUTEUR",
    "NO_LONGER_AVAILABLE": "ARRET_DISTRIBUTEUR",
}


def disponible() -> bool:
    return bool(os.environ.get("FARNELL_API_KEY"))


def _dossier(cache: Cache):
    d = getattr(cache, "dossier", None)
    if d is None:
        return None
    d = d / "farnell"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _purger(dossier) -> None:
    global _purge_faite
    if _purge_faite or dossier is None:
        return
    maintenant = time.time()
    for f in dossier.glob("*.json"):
        if maintenant - f.stat().st_mtime > DUREE_MAX:
            f.unlink(missing_ok=True)
    _purge_faite = True


def normaliser_statut_farnell(brut: str | None) -> str:
    if not brut:
        return "INCONNU"
    return STATUTS.get(str(brut).strip().upper(), "INCONNU")


def interpreter(rep: dict, mpn: str) -> dict:
    """Extrait le résultat utile d'une réponse JSON de recherche par référence fabricant."""
    bloc = rep.get("manufacturerPartNumberSearchReturn") or next(
        (v for k, v in rep.items() if k.endswith("Return") and isinstance(v, dict)), {})
    produits = bloc.get("products") or []
    cible = normaliser_mpn(mpn)
    exacts = [p for p in produits if normaliser_mpn(p.get("translatedManufacturerPartNumber")) == cible]
    if not exacts:
        return {"trouve": False,
                "proches": [p.get("translatedManufacturerPartNumber") for p in produits[:3]
                            if p.get("translatedManufacturerPartNumber")]}
    # une même référence peut exister en plusieurs conditionnements : on garde le plus favorable (en vente)
    ordre = ["INCONNU", "ARRET_DISTRIBUTEUR", "OBSOLETE"]
    exacts.sort(key=lambda p: ordre.index(normaliser_statut_farnell(p.get("productStatus"))))
    p = exacts[0]
    related = p.get("related") or {}
    alternatives = bool(related.get("containAlternatives"))
    return {
        "trouve": True,
        "mpn": p.get("translatedManufacturerPartNumber"),
        "fabricant": p.get("brandName") or p.get("vendorName"),
        "statut": normaliser_statut_farnell(p.get("productStatus")),
        "statut_brut": p.get("productStatus"),
        "remplacement": ("alternatives proposées sur la fiche Farnell " + (p.get("sku") or "")).strip()
        if alternatives else None,
        "alternatives": alternatives,
        "sku": p.get("sku"),
    }


def analyser(mpn: str, cache: Cache) -> dict:
    global _dernier_appel
    dossier = _dossier(cache)
    _purger(dossier)
    fichier = None
    if dossier is not None:
        fichier = dossier / (normaliser_mpn(mpn) + ".json")
        if fichier.exists() and (getattr(cache, "hors_ligne", False) or time.time() - fichier.stat().st_mtime < DUREE_MAX):
            return json.loads(fichier.read_text(encoding="utf-8"))
    if getattr(cache, "hors_ligne", False) or not disponible():
        return {"trouve": False, "erreur": "Farnell non configuré"}
    cle_api = os.environ["FARNELL_API_KEY"].strip()
    parametres = {
        "term": f"manuPartNum:{mpn}",
        "storeInfo.id": os.environ.get("FARNELL_STORE", "fr.farnell.com"),
        "resultsSettings.offset": 0,
        "resultsSettings.numberOfResults": 5,
        "resultsSettings.responseGroup": "large",
        "callInfo.omitXmlSchema": "false",
        "callInfo.responseDataFormat": "json",
        "callInfo.apiKey": cle_api,
    }
    attente = 0.6 - (time.time() - _dernier_appel)  # limite prudente de deux appels par seconde
    if attente > 0:
        time.sleep(attente)
    _dernier_appel = time.time()
    try:
        rep = get_json(URL_API + "?" + urllib.parse.urlencode(parametres), None)
    except ErreurSource as e:
        raise ErreurSource(str(e).replace(cle_api, "***")) from None
    if rep is None:
        resultat = {"trouve": False}
    else:
        if "Fault" in rep or "fault" in rep:
            raise ErreurSource("Farnell : " + str(rep.get("Fault") or rep.get("fault"))[:200].replace(cle_api, "***"))
        resultat = interpreter(rep, mpn)
    if fichier is not None:
        fichier.write_text(json.dumps(resultat), encoding="utf-8")
    return resultat
