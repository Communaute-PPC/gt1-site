"""Questions à poser à l'utilisateur, classées par impact : on ne demande que ce qui change le résultat.

Priorité 1 : sans réponse, un risque important peut passer inaperçu (ou toutes les échéances sont fausses).
Priorité 2 : la réponse affine nettement le radar ou l'inventaire du cycle de vie.
Priorité 3 : complément utile, une valeur par défaut est déjà en place.
Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import re

from ..nomenclature import oui

PROFILS_IMPORTANTS = {"ci", "module", "relais", "pile", "conn", "elec", "quartz"}


def _q(prio, usage, champ, question, pourquoi, index=None, ligne=None, groupe=None):
    return {"priorite": prio, "usage": usage, "champ": champ, "question": question, "pourquoi": pourquoi,
            "index": index, "repere": str((ligne or {}).get("id", "")) if ligne else (groupe or ""),
            "designation": str((ligne or {}).get("designation", "")) if ligne else ""}


def questions(lignes: list[dict], produit: dict) -> list[dict]:
    q = []
    # ------------------------------------------------------------ produit
    if not produit.get("date_mise_marche"):
        q.append(_q(1, "Produit", "date_mise_marche", "Date de mise sur le marché, réelle ou prévue ?",
                    "Toutes les échéances (fin de vie, support, pièces) se calculent à partir d'elle."))
    if not produit.get("duree_vie_cible_ans"):
        q.append(_q(1, "Produit", "duree_vie_cible_ans", "Durée de vie visée pour le produit, en années ?",
                    "Elle fixe l'horizon : un composant qui s'arrête avant est un risque. 10 ans par défaut."))
    if not produit.get("duree_support_annoncee_ans"):
        q.append(_q(2, "Produit", "duree_support_annoncee_ans", "Durée de support annoncée au client (mises à jour, pièces) ?",
                    "Un logiciel ou une pièce qui s'arrête avant cette promesse devient critique."))

    passifs_sans_mpn, sans_masse_e = [], []
    a_logiciel = False
    for i, l in enumerate(lignes):
        dom = str(l.get("domaine", "")).upper()[:1]
        if oui(l.get("monte")) is False:
            continue
        p = l.get("_profil", "")
        # ---------------------------------------------------- pièces d'usure probables
        if l.get("_usure_probable"):
            q.append(_q(1, "Radar et cartographie", "piece_usure",
                        f"Pièce d'usure ? (« {l['_usure_probable']} » reconnu dans la désignation). Si oui : "
                        "remplaçable par l'utilisateur, et en combien d'étapes de démontage ?",
                        "Une pièce d'usure inaccessible ou soudée est la première cause de fin de vie prématurée.",
                        i, l))
        if dom == "E":
            if not l.get("reference_fabricant"):
                if p in PROFILS_IMPORTANTS:
                    q.append(_q(1, "Radar", "reference_fabricant", "Référence fabricant (MPN) ?",
                                "Sans elle, impossible d'interroger les distributeurs : statut de fin de vie inconnu.",
                                i, l))
                else:
                    passifs_sans_mpn.append(str(l.get("id", "")))
            if p in ("ci", "module") and not l.get("fonction_critique"):
                q.append(_q(2, "Radar", "fonction_critique",
                            "Gravité de la fonction si ce composant disparaît (1 confort, 2 dégradé, 3 produit arrêté) ?",
                            "La criticité d'un risque est son exposition multipliée par cette gravité ; 2 par défaut.",
                            i, l))
            if l.get("masse_unitaire_g") in (None, "") and p in ("module", "relais", "pile", "conn", "elec", "inter"):
                sans_masse_e.append(str(l.get("id", "")))
        elif dom == "M":
            if l.get("piece_specifique") in (None, ""):
                q.append(_q(2, "Radar", "piece_specifique",
                            "Pièce spécifique (moule, outillage, plan maison) ? Si oui : plans ouverts, nombre de sources ?",
                            "Une pièce spécifique à source unique ne se retrouve plus quand le fournisseur s'arrête.",
                            i, l))
            if l.get("masse_unitaire_g") in (None, ""):
                q.append(_q(2, "ACV", "masse_unitaire_g", "Masse unitaire en grammes (CAO ou pesée) ?",
                            "La masse est la donnée principale de l'inventaire du cycle de vie.", i, l))
            if not l.get("composition"):
                q.append(_q(3, "ACV", "composition", "Matière principale ?",
                            "Elle détermine la catégorie d'inventaire (plastique, acier, aluminium...).", i, l))
        elif dom == "L":
            a_logiciel = True
            if l.get("_socle") and not l.get("logiciel_version") and not l.get("paquet_version"):
                q.append(_q(1, "Radar", "logiciel_version", "Version exacte ?",
                            "La fin de support dépend de la version (cycle) : sans elle, pas d'échéance.", i, l))
            if l.get("_socle") and not l.get("fonction_critique"):
                q.append(_q(2, "Radar", "fonction_critique", "Gravité de la fonction si cette brique n'est plus maintenue (1 à 3) ?",
                            "Un socle logiciel (système, interpréteur, micrologiciel) fait souvent tomber tout le produit.",
                            i, l))
            if l.get("_non_suivi") and not l.get("date_fin_support"):
                q.append(_q(3, "Radar", "date_fin_support", "Dépôt source ou date de fin de support connue ?",
                            "Ce composant n'est suivi par aucune base ouverte : sans dépôt ni date, son suivi reste manuel.",
                            i, l))
    if passifs_sans_mpn:
        q.append(_q(3, "Radar", "reference_fabricant",
                    f"Références fabricant des {len(passifs_sans_mpn)} composants passifs sans MPN ?",
                    "Les passifs ont presque toujours des équivalents ; leur statut compte peu dans l'indice.",
                    groupe=", ".join(passifs_sans_mpn[:12]) + (" ..." if len(passifs_sans_mpn) > 12 else "")))
    if sans_masse_e:
        q.append(_q(3, "ACV", "masse_unitaire_g",
                    f"Masse des {len(sans_masse_e)} composants sans boîtier reconnu (fiche technique ou pesée) ?",
                    "Modules, relais, piles et connecteurs pèsent l'essentiel de la masse électronique.",
                    groupe=", ".join(sans_masse_e[:12])))
    if a_logiciel:
        q.append(_q(2, "Radar", "dependance_cloud",
                    "Quelles fonctions dépendent d'un service distant (cloud, application du fabricant) ? "
                    "Un mode local existe-t-il ?",
                    "Une fonction qui dépend d'un serveur s'arrête avec lui ; la SBOM ne le dit pas.", groupe="Logiciel"))
    domaines = {str(l.get("domaine", "")).upper()[:1] for l in lignes}
    if "E" in domaines and not any(re.search(r"circuit imprimé|pcb|printed circuit", str(l.get("designation", "")), re.I)
                                   for l in lignes):
        q.append(_q(2, "ACV", "designation",
                    "Circuit imprimé nu : dimensions, épaisseur et nombre de couches ? (à ajouter en ligne de nomenclature)",
                    "La nomenclature électronique ne liste pas la carte elle-même, souvent l'un des premiers postes "
                    "d'impact de l'électronique.", groupe="Électronique"))
    for dom, nom in (("E", "composants électroniques"), ("M", "pièces mécaniques")):
        if dom in domaines and not any(l.get("zone_provenance") for l in lignes if str(l.get("domaine", "")).upper()[:1] == dom):
            q.append(_q(3, "ACV", "zone_provenance", f"Provenance principale des {nom} (Europe, Asie...) ?",
                        "Sert au transport amont de l'inventaire ; une réponse globale suffit pour commencer.",
                        groupe="Tous" if dom == "M" else "Électronique"))
    return _regrouper(q)


def _regrouper(q: list[dict], seuil: int = 4) -> list[dict]:
    """Une même question posée à plus de `seuil` lignes (priorité 2 ou 3) devient une question groupée :
    la liste des repères, et un lien vers la première case."""
    groupes: dict = {}
    for x in q:
        if x["priorite"] >= 2 and x["index"] is not None:
            groupes.setdefault((x["champ"], x["question"]), []).append(x)
    sortie = []
    deja = set()
    for x in q:
        cle = (x["champ"], x["question"])
        membres = groupes.get(cle, [])
        if len(membres) <= seuil or x["index"] is None:
            sortie.append(x)
            continue
        if cle in deja:
            continue
        deja.add(cle)
        reps = [m["repere"] for m in membres]
        g = dict(membres[0])
        g["repere"] = ", ".join(reps[:10]) + (f" (+{len(reps) - 10})" if len(reps) > 10 else "")
        g["designation"] = f"{len(reps)} lignes"
        g["question"] = x["question"] + " Répondre ligne par ligne ; la valeur par défaut reste sinon en place."
        sortie.append(g)
    sortie.sort(key=lambda x: (x["priorite"], x["index"] if x["index"] is not None else -1))
    return sortie
