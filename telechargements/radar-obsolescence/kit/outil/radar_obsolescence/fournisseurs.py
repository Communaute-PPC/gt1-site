"""Repère de solidité des fournisseurs : un premier niveau, fondé sur des faits publics, pas une analyse financière.

Pour chaque fournisseur identifié par son SIREN, l'outil interroge deux sources ouvertes de l'État
(licence ouverte Etalab 2.0) :
- l'API Recherche d'entreprises (INSEE Sirene et INPI) : état actif ou cessé, date de création,
  catégorie, chiffre d'affaires et résultat net quand les comptes sont publiés ;
- l'API du BODACC (DILA) : procédures collectives, ventes et cessions, radiations, dépôts des comptes.

Il applique six règles explicites et donne un état par fournisseur : « rien à signaler », « à surveiller »,
« alerte », ou « non évalué » (pas de SIREN, fournisseur étranger). Chaque constat cite sa source et sa date.
Le repère sert à prendre conscience et à décider d'aller plus loin ; il ne prédit pas une défaillance.
Méthode pour aller plus loin : https://gt1.perennite-programmee-circulaire.org/economie/repere-fournisseurs/

    python -m radar_obsolescence.fournisseurs fournisseurs.csv -o resultats_fournisseurs
    python -m radar_obsolescence.fournisseurs --depuis nomenclature.xlsx -o fournisseurs_a_completer.csv

Colonnes du CSV d'entrée : nom, siren, pays, role, fournit, source_unique (oui ou non).
Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
import urllib.parse
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

RECHERCHE = "https://recherche-entreprises.api.gouv.fr/search"
BODACC = "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/records"
FICHE = "https://annuaire-entreprises.data.gouv.fr/entreprise/{siren}"
METHODE = "https://gt1.perennite-programmee-circulaire.org/economie/repere-fournisseurs/"

ETATS = ["rien à signaler", "à surveiller", "alerte"]
NON_EVALUE = "non évalué"
COLONNES = ["nom", "siren", "pays", "role", "fournit", "source_unique"]

CONSEILS = {
    "alerte": "Activer le plan de repli : seconde source, stock de sécurité, accès au code et aux outils. "
              "En cas de procédure collective, déclarer ses créances dans les deux mois de la publication au BODACC.",
    "à surveiller": "Demander au fournisseur sa situation (trésorerie, actionnaires, clients) et sa cotation Banque de France ; "
                    "vérifier qu'une seconde source est qualifiée ; revoir ce repère à chaque trimestre.",
    "rien à signaler": "Aucun signal public. Revoir ce repère chaque année et à chaque changement de fournisseur.",
    NON_EVALUE: "Renseigner le SIREN pour un fournisseur français ; pour un fournisseur étranger, consulter le registre "
                "de son pays ou un service spécialisé, et poser les questions de la fiche méthode.",
}


@dataclass
class Constat:
    regle: str
    niveau: str
    texte: str
    source: str
    date: str = ""


@dataclass
class Fournisseur:
    nom: str
    siren: str = ""
    pays: str = ""
    role: str = ""
    fournit: str = ""
    source_unique: bool = False
    nom_officiel: str = ""
    constats: list[Constat] = field(default_factory=list)
    infos: dict = field(default_factory=dict)
    erreur: str = ""

    @property
    def etat(self) -> str:
        if not self.siren or self.erreur:
            return NON_EVALUE
        if not self.constats:
            return "rien à signaler"
        return max((c.niveau for c in self.constats), key=ETATS.index)


# ------------------------------------------------------------------ accès aux sources

def _get_json(url: str, cache) -> dict | None:
    from .sources import get_json
    return get_json(url, cache, timeout=30)


def fiche_entreprise(siren: str, cache) -> dict | None:
    r = _get_json(f"{RECHERCHE}?q={siren}&page=1&per_page=1", cache) or {}
    for res in r.get("results", []):
        if res.get("siren") == siren:
            return res
    return None


def annonces_bodacc(siren: str, cache) -> list[dict]:
    espace = f"{siren[:3]} {siren[3:6]} {siren[6:]}"
    where = f'registre like "%{siren}%" or registre like "%{espace}%"'
    q = urllib.parse.urlencode({"where": where, "order_by": "dateparution desc", "limit": 100,
                                "select": "id,dateparution,familleavis,familleavis_lib,jugement,depot,url_complete"})
    r = _get_json(f"{BODACC}?{q}", cache) or {}
    return r.get("results", [])


def suggerer_siren(nom: str, cache) -> list[dict]:
    """Candidats pour un nom d'entreprise : à confirmer par l'utilisateur, jamais retenus d'office."""
    q = urllib.parse.urlencode({"q": nom, "page": 1, "per_page": 3})
    r = _get_json(f"{RECHERCHE}?{q}", cache) or {}
    return [{"siren": x.get("siren"), "nom": x.get("nom_complet"), "commune": (x.get("siege") or {}).get("libelle_commune"),
             "etat": x.get("etat_administratif")} for x in r.get("results", [])]


# ------------------------------------------------------------------ règles

def _date(s) -> date | None:
    try:
        return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _mois(d1: date, d2: date) -> float:
    return (d2 - d1).days / 30.44


def _jugement(a: dict) -> dict:
    j = a.get("jugement")
    if isinstance(j, str):
        try:
            j = json.loads(j)
        except ValueError:
            j = {}
    return j or {}


def classer_jugement(nature: str) -> tuple[str, str] | None:
    """Niveau et libellé d'un jugement de procédure collective ; None pour un simple avis de dépôt."""
    n = (nature or "").lower()
    if not n or "dépôt" in n or "liste des créances" in n or "désignation des organes" in n:
        return None
    if "insuffisance d'actif" in n:
        return "alerte", "procédure close pour insuffisance d'actif : l'entreprise a disparu"
    if "clôture" in n:
        return "rien à signaler", "procédure close"
    if "liquidation" in n:
        return "alerte", "liquidation judiciaire"
    if "plan de cession" in n:
        return "alerte", "activité cédée à un repreneur par le tribunal"
    if "plan" in n:
        return "à surveiller", "plan de sauvegarde ou de redressement en cours d'exécution"
    if "ouverture" in n or "sauvegarde" in n or "redressement" in n:
        return "alerte", "procédure collective ouverte (sauvegarde ou redressement)"
    return "à surveiller", "jugement de procédure collective"


def evaluer(f: Fournisseur, fiche: dict | None, annonces: list[dict], aujourd_hui: date | None = None) -> Fournisseur:
    """Applique les règles R1 à R6. Les dates viennent des sources ; « aujourd_hui » sert aux tests."""
    auj = aujourd_hui or date.today()
    if not fiche:
        f.erreur = "SIREN introuvable dans le répertoire des entreprises"
        return f
    f.nom_officiel = fiche.get("nom_complet") or ""
    creation = _date(fiche.get("date_creation"))
    fin = fiche.get("finances") or {}
    exercices = sorted(fin.items(), key=lambda kv: kv[0])
    f.infos = {"creation": str(creation or ""), "categorie": fiche.get("categorie_entreprise") or "",
               "etat_administratif": fiche.get("etat_administratif"), "finances": dict(exercices),
               "fiche": FICHE.format(siren=f.siren)}
    src_rep = "Recherche d'entreprises (INSEE, INPI)"

    # R1 : entreprise cessée ou radiée
    if fiche.get("etat_administratif") == "C":
        f.constats.append(Constat("R1", "alerte", "entreprise cessée au répertoire Sirene", src_rep, str(fiche.get("date_fermeture") or "")))
    for a in annonces:
        if a.get("familleavis") == "radiation":
            f.constats.append(Constat("R1", "alerte", "radiation du registre publiée", "BODACC", a.get("dateparution", "")))
            break

    # R2 : procédure collective, d'après le dernier jugement significatif
    for a in annonces:
        if a.get("familleavis") != "collective":
            continue
        j = _jugement(a)
        c = classer_jugement(j.get("nature", ""))
        if not c:
            continue
        niveau, texte = c
        d = _date(j.get("date")) or _date(a.get("dateparution"))
        if niveau == "à surveiller" and d and _mois(d, auj) > 120:
            break  # un plan de plus de dix ans est en principe achevé
        if niveau != "rien à signaler":
            f.constats.append(Constat("R2", niveau, f"{texte} ({j.get('nature', '').strip()})", "BODACC",
                                      str(d or a.get("dateparution", ""))))
        break

    # R3 : vente ou cession de fonds publiée depuis moins de 24 mois
    for a in annonces:
        d = _date(a.get("dateparution"))
        if a.get("familleavis") == "vente" and d and _mois(d, auj) <= 24:
            f.constats.append(Constat("R3", "à surveiller", "vente ou cession de fonds publiée depuis moins de deux ans : "
                                      "vérifier qui reprend l'activité et les engagements", "BODACC", str(d)))
            break

    # R4 : dernier dépôt des comptes publié il y a plus de 24 mois (entreprise de plus de deux ans)
    depots = [_date(a.get("dateparution")) for a in annonces if a.get("familleavis") == "dpc"]
    depots = [d for d in depots if d]
    if creation and _mois(creation, auj) > 30 and fiche.get("etat_administratif") != "C":
        dernier = max(depots) if depots else None
        if not dernier or _mois(dernier, auj) > 24:
            quand = f"dernier dépôt publié le {dernier}" if dernier else "aucun dépôt des comptes publié"
            f.constats.append(Constat("R4", "à surveiller", f"{quand} : comptes absents ou en retard", "BODACC", str(dernier or "")))

    # R5 : pertes sur les deux derniers exercices publiés
    resultats = [(an, v.get("resultat_net")) for an, v in exercices if isinstance(v, dict) and v.get("resultat_net") is not None]
    if len(resultats) >= 2 and resultats[-1][1] < 0 and resultats[-2][1] < 0:
        f.constats.append(Constat("R5", "à surveiller", f"pertes sur les exercices {resultats[-2][0]} et {resultats[-1][0]}",
                                  src_rep, resultats[-1][0]))

    # R6 : jeune entreprise, sans bénéfice publié, et source unique dans la nomenclature
    jeune = creation and _mois(creation, auj) < 60
    sans_benefice = not resultats or resultats[-1][1] < 0
    if jeune and sans_benefice and f.source_unique:
        f.constats.append(Constat("R6", "à surveiller", "entreprise de moins de cinq ans, sans bénéfice publié, "
                                  "et seule source d'une brique du produit", src_rep, str(creation)))
    return f


def analyser(fournisseurs: list[Fournisseur], cache, aujourd_hui: date | None = None, journal: list | None = None) -> list[Fournisseur]:
    from .sources import ErreurSource
    for f in fournisseurs:
        if not f.siren:
            continue
        try:
            evaluer(f, fiche_entreprise(f.siren, cache), annonces_bodacc(f.siren, cache), aujourd_hui)
        except ErreurSource as e:
            f.erreur = str(e)
            if journal is not None:
                journal.append(f"{f.nom} : {e}")
    return fournisseurs


# ------------------------------------------------------------------ entrées

def _siren(v) -> str:
    s = re.sub(r"\D", "", str(v or ""))
    return s[:9] if len(s) in (9, 14) else ""


def _oui(v) -> bool:
    return str(v or "").strip().lower() in ("oui", "o", "yes", "y", "1", "vrai", "true", "x")


def lire_csv(chemin: str | Path) -> list[Fournisseur]:
    texte = Path(chemin).read_text(encoding="utf-8-sig")
    sep = ";" if texte.splitlines()[0].count(";") > texte.splitlines()[0].count(",") else ","
    res = []
    for l in csv.DictReader(texte.splitlines(), delimiter=sep):
        l = {str(k).strip().lower(): (v or "").strip() for k, v in l.items() if k}
        if not l.get("nom"):
            continue
        res.append(Fournisseur(nom=l["nom"], siren=_siren(l.get("siren")), pays=l.get("pays", ""), role=l.get("role", ""),
                               fournit=l.get("fournit", ""), source_unique=_oui(l.get("source_unique"))))
    return res


def depuis_nomenclature(fichiers: list[str]) -> list[dict]:
    """Fabricants et fournisseurs d'une nomenclature, avec le nombre de lignes où ils apparaissent.
    La colonne source_unique reste à remplir : une seule référence chez un fabricant ne dit pas qu'elle est introuvable ailleurs."""
    from .preparation.formats import lire
    compte: dict[str, dict] = {}
    for fch in fichiers:
        for l in lire(fch).lignes:
            for role in ("fabricant", "fournisseur"):
                nom = str(l.get(role) or "").strip()
                if not nom:
                    continue
                e = compte.setdefault(nom.lower(), {"nom": nom, "role": role, "lignes": 0, "references": set()})
                e["lignes"] += 1
                e["references"].add(str(l.get("reference_fabricant") or l.get("designation") or ""))
    return sorted(compte.values(), key=lambda e: -e["lignes"])


# ------------------------------------------------------------------ sorties

def ecrire(fournisseurs: list[Fournisseur], dossier: str | Path, aujourd_hui: date | None = None) -> Path:
    d = Path(dossier)
    d.mkdir(parents=True, exist_ok=True)
    auj = (aujourd_hui or date.today()).isoformat()
    donnees = [{"nom": f.nom, "nom_officiel": f.nom_officiel, "siren": f.siren, "pays": f.pays, "role": f.role,
                "fournit": f.fournit, "source_unique": f.source_unique, "etat": f.etat, "erreur": f.erreur,
                "constats": [c.__dict__ for c in f.constats], "infos": f.infos, "conseil": CONSEILS[f.etat]}
               for f in fournisseurs]
    (d / "repere_fournisseurs.json").write_text(json.dumps({"date": auj, "methode": METHODE, "fournisseurs": donnees},
                                                           ensure_ascii=False, indent=1), encoding="utf-8")
    with open(d / "repere_fournisseurs.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Fournisseur", "SIREN", "État", "Constats", "Sources et dates", "Conseil"])
        for x in donnees:
            w.writerow([x["nom"], x["siren"], x["etat"], " ; ".join(c["texte"] for c in x["constats"]) or x["erreur"],
                        " ; ".join(f"{c['source']} {c['date']}".strip() for c in x["constats"]), x["conseil"]])
    _html(donnees, d / "repere_fournisseurs.html", auj)
    _resume(donnees, d / "resume_fournisseurs.md", auj)
    return d


COULEURS = {"alerte": "#e8735a", "à surveiller": "#e0a526", "rien à signaler": "#2e9e5b", NON_EVALUE: "#8a97a6"}


def _html(donnees: list[dict], chemin: Path, auj: str):
    e = html.escape
    cartes = []
    for x in sorted(donnees, key=lambda x: (["alerte", "à surveiller", "rien à signaler", NON_EVALUE].index(x["etat"]), x["nom"])):
        c = COULEURS[x["etat"]]
        lignes = "".join(f"<li>{e(k['texte'])} <span class='src'>({e(k['source'])}{', ' + e(k['date']) if k['date'] else ''})</span></li>"
                         for k in x["constats"]) or (f"<li>{e(x['erreur'])}</li>" if x["erreur"] else "")
        fiche = f" · <a href='{e(x['infos'].get('fiche', ''))}'>fiche publique</a>" if x["infos"].get("fiche") else ""
        cartes.append(
            f"<section class='carte' style='border-left-color:{c}'><h2>{e(x['nom'])}"
            f"<span class='etat' style='background:{c}'>{e(x['etat'])}</span></h2>"
            f"<p class='meta'>{e(x['nom_officiel'] or '')} {('SIREN ' + e(x['siren'])) if x['siren'] else ''}{fiche}"
            f"{' · fournit : ' + e(x['fournit']) if x['fournit'] else ''}{' · source unique' if x['source_unique'] else ''}</p>"
            f"<ul>{lignes}</ul><p class='conseil'>{e(x['conseil'])}</p></section>")
    compte = {k: sum(1 for x in donnees if x["etat"] == k) for k in [*ETATS[::-1], NON_EVALUE]}
    bandeau = " · ".join(f"<b style='color:{COULEURS[k]}'>{v}</b> {e(k)}" for k, v in compte.items())
    chemin.write_text(f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Repère de solidité des fournisseurs</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><style>
body{{font-family:Calibri,'Segoe UI',Arial,sans-serif;color:#1b2633;max-width:860px;margin:2rem auto;padding:0 1rem;line-height:1.5}}
h1{{color:#1f3a5f;font-family:Cambria,Georgia,serif}} .carte{{border-left:6px solid;padding:.6rem 1rem;margin:1rem 0;background:#f4f7f9;border-radius:.4rem}}
.carte h2{{margin:.2rem 0;font-size:1.15rem;display:flex;justify-content:space-between;gap:1rem;color:#1f3a5f}}
.etat{{color:#fff;border-radius:999px;padding:.05rem .7rem;font-size:.85rem;white-space:nowrap}}
.meta,.src{{color:#5b6b7c;font-size:.9rem}} .conseil{{color:#1a8c8c;font-size:.95rem}} .note{{color:#5b6b7c;font-size:.9rem}}
</style></head><body><h1>Repère de solidité des fournisseurs</h1>
<p>{bandeau}</p><p class="note">Relevé du {e(auj)} à partir de sources publiques ouvertes : répertoire des entreprises (INSEE, INPI) et BODACC (DILA).
Ce repère signale des faits ; il ne note pas la santé financière et ne prédit pas une défaillance.
Pour aller plus loin : <a href="{METHODE}">méthode du GT1</a>.</p>
{''.join(cartes)}
<p class="note">Association PPC, GT1. Code sous licence MIT ; données sous licence ouverte Etalab 2.0.</p></body></html>""", encoding="utf-8")


def _resume(donnees: list[dict], chemin: Path, auj: str):
    lignes = [f"## Repère de solidité des fournisseurs ({auj})", "", "| Fournisseur | État | Constats |", "|---|---|---|"]
    for x in donnees:
        lignes.append(f"| {x['nom']} | {x['etat']} | {' ; '.join(c['texte'] for c in x['constats']) or x['erreur'] or ''} |")
    lignes += ["", f"Méthode pour aller plus loin : {METHODE}"]
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ exemple fictif

def exemple_fictif() -> list[Fournisseur]:
    """Quatre fournisseurs inventés (SIREN fictifs) pour montrer le repère sans exposer de vraie entreprise."""
    def fic(nom, **k):
        return {"siren": "", "nom_complet": nom, "etat_administratif": "A", "date_creation": "2008-05-01",
                "categorie_entreprise": "PME", "finances": {"2024": {"resultat_net": 120000}, "2025": {"resultat_net": 95000}}, **k}

    def jug(nature, d):
        return {"familleavis": "collective", "dateparution": d, "jugement": json.dumps({"nature": nature, "date": d})}

    dpc = {"familleavis": "dpc", "dateparution": "2026-07-02"}
    cas = [
        (Fournisseur("Moteurs du Rhône (fictif)", "000000001", "FR", "fabricant", "moteur de roue"), fic("MOTEURS DU RHONE"), [dpc]),
        (Fournisseur("Jeune pousse batterie (fictif)", "000000002", "FR", "fabricant", "pack batterie", True),
         fic("JEUNE POUSSE BATTERIE", date_creation="2023-02-01", finances={"2024": {"resultat_net": -800000}, "2025": {"resultat_net": -1200000}}), [dpc]),
        (Fournisseur("Plasturgie Alpes (fictif)", "000000003", "FR", "sous-traitant", "carters moulés", True), fic("PLASTURGIE ALPES"),
         [jug("Jugement d'ouverture d'une procédure de redressement judiciaire", "2026-09-15"), dpc]),
        (Fournisseur("Cloud Connect (fictif)", "000000004", "FR", "hébergeur", "service connecté"), fic("CLOUD CONNECT"),
         [{"familleavis": "vente", "dateparution": "2026-03-10"}, dpc]),
        (Fournisseur("Fabricant de puces (fictif)", "", "US", "fabricant", "microcontrôleur"), None, []),
    ]
    res = []
    for f, fi, an in cas:
        if fi:
            fi["siren"] = f.siren
            evaluer(f, fi, an, date(2026, 11, 14))
            f.infos["fiche"] = ""  # pas de lien vers une fiche publique pour une entreprise inventée
        res.append(f)
    return res


# ------------------------------------------------------------------ ligne de commande

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="radar_obsolescence.fournisseurs", description="Repère de solidité des fournisseurs (premier niveau)")
    ap.add_argument("entree", nargs="*", help="CSV des fournisseurs (nom, siren, pays, role, fournit, source_unique)")
    ap.add_argument("--depuis", nargs="+", metavar="NOMENCLATURE", help="Lister les fabricants et fournisseurs d'une nomenclature dans un CSV à compléter")
    ap.add_argument("--suggerer", action="store_true", help="Avec --depuis : proposer des SIREN candidats (à confirmer)")
    ap.add_argument("-o", "--sortie", default="resultats_fournisseurs", help="Dossier de sortie, ou CSV avec --depuis")
    ap.add_argument("--cache", default=".cache_radar")
    ap.add_argument("--hors-ligne", action="store_true")
    ap.add_argument("--exemple", action="store_true", help="Écrire le repère d'un exemple fictif, sans réseau")
    a = ap.parse_args(argv)
    if a.exemple:
        ecrire(exemple_fictif(), a.sortie, date(2026, 11, 14))
        print(f"Exemple fictif écrit dans {a.sortie}")
        return 0
    from .sources import Cache
    cache = Cache(a.cache, ttl_jours=1, hors_ligne=a.hors_ligne)

    if a.depuis:
        liste = depuis_nomenclature(a.depuis)
        sortie = Path(a.sortie if a.sortie.endswith(".csv") else "fournisseurs_a_completer.csv")
        with open(sortie, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(COLONNES + ["lignes", "siren_candidats"])
            for e in liste:
                cand = ""
                if a.suggerer:
                    try:
                        cand = " | ".join(f"{c['siren']} {c['nom']} ({c['commune']})" for c in suggerer_siren(e["nom"], cache))
                    except Exception as err:  # réseau indisponible : la liste reste utilisable
                        cand = f"recherche impossible : {err}"
                w.writerow([e["nom"], "", "", e["role"], "", "", e["lignes"], cand])
        print(f"{len(liste)} fabricants et fournisseurs listés dans {sortie} : compléter le SIREN des entreprises françaises.")
        return 0

    if not a.entree:
        ap.error("indiquer un CSV de fournisseurs, ou --depuis une nomenclature")
    fournisseurs = [f for ch in a.entree for f in lire_csv(ch)]
    journal: list[str] = []
    analyser(fournisseurs, cache, journal=journal)
    ecrire(fournisseurs, a.sortie)
    for f in fournisseurs:
        print(f"{f.etat:>16} : {f.nom}" + (f" ({'; '.join(c.texte for c in f.constats)})" if f.constats else ""))
    for j in journal:
        print("  ", j, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
