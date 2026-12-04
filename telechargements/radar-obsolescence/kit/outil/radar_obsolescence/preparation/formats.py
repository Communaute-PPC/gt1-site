"""Lecture des fichiers déposés : nomenclatures de CAO électronique et mécanique, SBOM logicielles,
tableaux quelconques. Chaque fichier devient une liste de lignes au format de la nomenclature commune,
avec la trace de l'origine de chaque valeur.

Formats reconnus :
- électronique : export de nomenclature KiCad (kicad-cli ou greffons), Altium (CSV ou XLSX), tableau avec repères ;
- mécanique : tableau de nomenclature SolidWorks (Excel ou CSV), export Onshape, tableau avec matière ou masse ;
- logiciel : SBOM CycloneDX (JSON) ou SPDX (JSON), tableau de paquets et versions ;
- la nomenclature commune PPC elle-même (passage direct).

Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from ..nomenclature import COLONNES, _cle, _normaliser_entete, oui
from . import referentiels as R

FICHIER = "fichier"  # confiance d'une valeur reprise telle quelle du fichier déposé


@dataclass
class Import:
    fichier: str
    format: str
    domaine: str
    lignes: list[dict] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    colonnes: dict = field(default_factory=dict)  # en-tête du fichier -> champ reconnu


def poser(ligne: dict, champ: str, valeur, source: str, confiance: str, ecraser: bool = False) -> bool:
    """Écrit une valeur et sa trace ; ne remplace pas une valeur existante sauf si ecraser."""
    if valeur in (None, ""):
        return False
    if not ecraser and ligne.get(champ) not in (None, ""):
        return False
    ligne[champ] = valeur
    ligne.setdefault("_trace", {})[champ] = (source, confiance)
    return True


# ------------------------------------------------------------------ en-têtes

SYNONYMES = {
    # électronique
    "refs": "repere", "references": "repere", "ref_des": "repere", "refdes": "repere", "designator": "repere",
    "designators": "repere", "reperes": "repere", "repere_s": "repere", "reference_designator": "repere",
    "reference": "repere_ou_piece", "ref": "repere_ou_piece",
    "value": "valeur", "valeur": "valeur", "comment": "valeur", "val": "valeur",
    "footprint": "empreinte", "empreinte": "empreinte", "package": "empreinte", "boitier": "empreinte",
    "case": "empreinte", "case_package": "empreinte", "pattern": "empreinte",
    "dnp": "dnp", "do_not_populate": "dnp", "do_not_place": "dnp", "ne_pas_monter": "dnp", "exclude_from_bom": "dnp",
    "fitted": "monte_en", "populate": "monte_en",
    "mpn": "mpn", "manufacturer_part_number": "mpn", "mfr_pn": "mpn", "mfr_part_number": "mpn", "mfg_part_number": "mpn",
    "mfr_part": "mpn", "mfr_no": "mpn", "manufacturer_pn": "mpn", "part_number_fabricant": "mpn",
    "reference_fabricant": "mpn", "reference_fabricant_mpn": "mpn",
    "manufacturer": "fabricant", "manufacturer_name": "fabricant", "mfr": "fabricant", "mfg": "fabricant",
    "fabricant": "fabricant", "brand": "fabricant", "marque": "fabricant",
    "supplier": "fournisseur", "fournisseur": "fournisseur", "distributor": "fournisseur", "vendor": "fournisseur",
    "description": "designation", "desc": "designation", "designation": "designation", "libelle": "designation",
    "qty": "quantite", "qnty": "quantite", "quantity": "quantite", "quantite": "quantite", "qte": "quantite",
    "count": "quantite", "nombre": "quantite", "qty_per_assembly": "quantite",
    "libref": "libref", "library_ref": "libref", "lib_ref": "libref",
    # mécanique
    "item": "item", "item_no": "item", "item_number": "item", "n_d_article": "item", "no_article": "item",
    "n_article": "item", "numero_d_article": "item", "no_d_article": "item", "pos": "item", "position": "item",
    "repere_nomenclature": "item",
    "part_number": "numero_piece", "part_no": "numero_piece", "numero_de_piece": "numero_piece",
    "no_de_piece": "numero_piece", "n_de_piece": "numero_piece", "numero_piece": "numero_piece",
    "ref_piece": "numero_piece", "code_article": "numero_piece", "article": "numero_piece",
    "name": "nom", "nom": "nom", "part_name": "nom", "nom_de_piece": "nom", "nom_de_la_piece": "nom",
    "material": "matiere", "materiau": "matiere", "matiere": "matiere", "sw_material": "matiere",
    "materials": "matiere", "material_name": "matiere",
    "mass": "masse", "masse": "masse", "weight": "masse", "poids": "masse", "sw_mass": "masse",
    "masse_g": "masse", "mass_g": "masse", "masse_kg": "masse", "mass_kg": "masse", "masse_unitaire": "masse",
    "country_of_origin": "origine", "pays_d_origine": "origine", "origine": "origine", "coo": "origine",
    # logiciel
    "package": "empreinte_ou_paquet", "paquet": "paquet", "component": "paquet", "component_name": "paquet",
    "library": "paquet", "bibliotheque": "paquet", "dependency": "paquet", "dependance": "paquet",
    "version": "version", "installed_version": "version", "versioninfo": "version",
    "ecosystem": "ecosysteme", "ecosysteme": "ecosysteme", "package_manager": "ecosysteme",
    "purl": "purl", "package_url": "purl",
    "repository": "depot", "repo": "depot", "vcs": "depot", "depot": "depot", "source_url": "depot",
    "homepage": "site",
}
SYNONYMES["package"] = "empreinte_ou_paquet"

RE_REPERE = re.compile(r"^[A-Z]{1,4}\d{1,4}[A-Z]?$")


def _cle_entete(h) -> str:
    k = _cle(h)
    return re.sub(r"_\d+$", "", k)  # « Manufacturer 1 » d'Altium -> manufacturer


def _reperes(texte) -> list[str]:
    """« C1, C2 C3-C5 » -> ['C1', 'C2', 'C3', 'C4', 'C5']."""
    out = []
    for morceau in re.split(r"[,;\s]+", str(texte or "").strip()):
        if not morceau:
            continue
        m = re.match(r"^([A-Za-z]+)(\d+)-(?:[A-Za-z]+)?(\d+)$", morceau)
        if m and int(m.group(3)) >= int(m.group(2)) and int(m.group(3)) - int(m.group(2)) < 500:
            out.extend(f"{m.group(1)}{i}" for i in range(int(m.group(2)), int(m.group(3)) + 1))
        else:
            out.append(morceau)
    return out


def compacter(reperes: list[str]) -> str:
    """['C1', 'C2', 'C3', 'C7'] -> 'C1-C3, C7'."""
    groupes, sortie = {}, []
    autres = []
    for r in reperes:
        m = re.match(r"^([A-Za-z]+)(\d+)$", r)
        if m:
            groupes.setdefault(m.group(1).upper(), []).append(int(m.group(2)))
        else:
            autres.append(r)
    for pre, nums in groupes.items():
        nums = sorted(set(nums))
        debut = prec = nums[0]
        for n in nums[1:] + [None]:
            if n is not None and n == prec + 1:
                prec = n
                continue
            sortie.append(f"{pre}{debut}" if debut == prec else f"{pre}{debut}-{pre}{prec}")
            if n is not None:
                debut = prec = n
    return ", ".join(sortie + autres)


# ------------------------------------------------------------------ lecture brute

def _lire_lignes(chemin: Path, onglet: str | None = None) -> list[list]:
    suffixe = chemin.suffix.lower()
    if suffixe in (".xlsx", ".xlsm"):
        import openpyxl
        wb = openpyxl.load_workbook(chemin, read_only=True, data_only=True)
        try:
            if onglet:
                ws = next((wb[n] for n in wb.sheetnames if _cle(n) == _cle(onglet)), None)
                if ws is None:
                    raise SystemExit(f"Onglet « {onglet} » introuvable dans {chemin.name}")
            elif "Nomenclature" in wb.sheetnames:
                ws = wb["Nomenclature"]
            else:
                ws = wb.worksheets[0]
            return [list(r) for r in ws.iter_rows(values_only=True)]
        finally:
            wb.close()
    brut = chemin.read_bytes()
    for codage in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            texte = brut.decode(codage)
            break
        except UnicodeDecodeError:
            continue
    premieres = "\n".join(texte.splitlines()[:5])
    try:
        dialecte = csv.Sniffer().sniff(premieres, delimiters=";,\t")
    except csv.Error:
        dialecte = csv.excel
    return [r for r in csv.reader(io.StringIO(texte), dialecte)]


def _trouver_entete(lignes: list[list]) -> int:
    """Index de la ligne d'en-tête : la première des 20 premières qui contient au moins deux noms reconnus."""
    for i, r in enumerate(lignes[:20]):
        noms = [c for c in r if c not in (None, "")]
        reconnus = sum(1 for c in noms if _cle_entete(c) in SYNONYMES or _normaliser_entete(c) in COLONNES)
        if reconnus >= 2:
            return i
    return 0


# ------------------------------------------------------------------ tableaux

def lire_tableau(chemin: Path, domaine_force: str = "", onglet: str | None = None) -> Import:
    lignes = _lire_lignes(chemin, onglet)
    if not lignes:
        return Import(chemin.name, "Fichier vide", domaine_force or "?", notes=["Aucune ligne lue."])
    i0 = _trouver_entete(lignes)
    entetes = [str(h).strip() if h is not None else "" for h in lignes[i0]]
    donnees = [r for r in lignes[i0 + 1:] if any(str(c or "").strip() for c in r)]
    cles = [_cle_entete(h) for h in entetes]
    communes = [_normaliser_entete(h) for h in entetes]

    # nomenclature commune PPC : passage direct
    if {"id", "designation"} <= set(communes) and sum(c in COLONNES for c in communes) >= 4:
        imp = Import(chemin.name, "Nomenclature commune PPC", "mixte")
        for r in donnees:
            ligne = {}
            for j, col in enumerate(communes):
                if col in COLONNES and j < len(r) and r[j] not in (None, ""):
                    poser(ligne, col, r[j].strip() if isinstance(r[j], str) else r[j], chemin.name, FICHIER)
            if ligne.get("id") or ligne.get("designation"):
                imp.lignes.append(ligne)
        imp.colonnes = {h: c for h, c in zip(entetes, communes) if c in COLONNES}
        return imp

    champs = [SYNONYMES.get(k, "") for k in cles]
    for j, c in enumerate(champs):  # colonnes de la nomenclature commune mêlées à un export
        if not c and communes[j] in COLONNES:
            champs[j] = "commune:" + communes[j]

    def colonne(nom):
        return next((j for j, c in enumerate(champs) if c == nom), None)

    def valeurs(j):
        return [str(r[j]).strip() for r in donnees if j is not None and j < len(r) and r[j] not in (None, "")]

    # lever les ambiguïtés : « Reference » (repère KiCad ou numéro de pièce), « Package » (boîtier ou paquet)
    for j, c in enumerate(champs):
        if c == "repere_ou_piece":
            v = valeurs(j)
            reperes = sum(all(RE_REPERE.match(x) for x in _reperes(s)) for s in v)
            champs[j] = "repere" if v and reperes / len(v) > 0.6 and colonne("repere") is None else "numero_piece"
        if c == "empreinte_ou_paquet":
            champs[j] = "paquet" if colonne("version") is not None else "empreinte"

    present = {c for c in champs if c}
    j_rep = colonne("repere")
    reperes_ok = j_rep is not None and valeurs(j_rep) and \
        sum(all(RE_REPERE.match(x) for x in _reperes(s)) for s in valeurs(j_rep)) / len(valeurs(j_rep)) > 0.6

    # domaine du fichier
    domaine = domaine_force
    if not domaine:
        if "commune:domaine" in present:
            domaine = "mixte"
        elif {"version"} <= present and present & {"paquet", "purl", "ecosysteme"}:
            domaine = "L"
        elif "empreinte" in present or reperes_ok or "dnp" in present or "libref" in present:
            domaine = "E"
        elif present & {"matiere", "masse", "item", "numero_piece", "nom"}:
            domaine = "M"
        elif "mpn" in present:
            domaine = "E"
        else:
            domaine = "?"

    # nom du format reconnu (indicatif)
    if domaine == "E":
        if {"designator"} & set(cles) or "libref" in present or "comment" in cles:
            fmt = "Altium (nomenclature)"
        elif {"refs", "reference"} & set(cles) and {"value", "footprint"} <= set(cles):
            fmt = "KiCad (export de nomenclature)"
        else:
            fmt = "Électronique (tableau)"
    elif domaine == "M":
        if set(cles) & {"n_d_article", "no_article", "n_article", "numero_de_piece", "no_de_piece", "item_no", "sw_mass", "sw_material"}:
            fmt = "SolidWorks (tableau de nomenclature)"
        elif {"item", "part_number"} <= set(cles):
            fmt = "Onshape (export de nomenclature)"
        else:
            fmt = "CAO mécanique (tableau)"
    elif domaine == "L":
        fmt = "SBOM (tableau)"
    else:
        fmt = "Tableau générique"

    imp = Import(chemin.name, fmt, domaine)
    imp.colonnes = {h: c.replace("commune:", "") for h, c in zip(entetes, champs) if c}
    ignores = [h for h, c in zip(entetes, champs) if h and not c]
    if ignores:
        imp.notes.append("Colonnes non utilisées : " + ", ".join(ignores[:12]) + (" ..." if len(ignores) > 12 else ""))
    entete_masse = entetes[colonne("masse")] if colonne("masse") is not None else ""
    src = chemin.name
    hors, n_m = 0, 0

    for r in donnees:
        v = {c: (r[j].strip() if isinstance(r[j], str) else r[j])
             for j, c in enumerate(champs) if c and j < len(r) and r[j] not in (None, "")}
        ligne: dict = {}
        dom = domaine
        if dom == "mixte":
            dom = str(v.get("commune:domaine", "")).strip().upper()[:1] or ("E" if v.get("empreinte") else "M")
        for c, val in v.items():  # colonnes communes : reprises telles quelles
            if c.startswith("commune:"):
                poser(ligne, c[8:], val, src, FICHIER)

        if dom == "E":
            reps = _reperes(v.get("repere", ""))
            p = R.profil(reps[0] if reps else "", v.get("designation", ""), v.get("valeur", ""), v.get("empreinte", ""))
            if p == "hors":
                hors += 1
                continue
            poser(ligne, "id", compacter(reps) if reps else "", src, FICHIER)
            qte = v.get("quantite") or (len(reps) if reps else "")
            poser(ligne, "quantite", qte, src, FICHIER if v.get("quantite") else "A")
            b = R.boitier(v.get("empreinte", ""), v.get("valeur", ""), v.get("designation", ""))
            if v.get("designation"):
                poser(ligne, "designation", v["designation"], src, FICHIER)
            else:
                nom = R.PROFILS.get(p, ("Composant",))[0]
                valeur = str(v.get("valeur", "")).strip()
                mots = [m for m in re.findall(r"[A-Za-zÀ-ÿ]{3,}", valeur)
                        if m.lower() not in ("mhz", "khz", "ghz", "ohm", "watt", "volt")]
                descriptive = len(mots) >= 2 or valeur.lower().startswith(nom.lower().split()[0])
                texte = valeur if descriptive else f"{nom} {valeur}".strip()
                texte += f" ({b})" if b and b not in valeur else ""
                poser(ligne, "designation", texte, "valeur et empreinte du fichier", "A")
            poser(ligne, "fabricant", v.get("fabricant"), src, FICHIER)
            poser(ligne, "reference_fabricant", v.get("mpn"), src, FICHIER)
            poser(ligne, "fournisseur", v.get("fournisseur"), src, FICHIER)
            dnp = oui(v.get("dnp")) if v.get("dnp") not in (None, "") else None
            if v.get("dnp") and str(v["dnp"]).strip().upper() in ("DNP", "X", "NC"):
                dnp = True
            if v.get("monte_en") not in (None, ""):
                dnp = oui(v["monte_en"]) is False or str(v["monte_en"]).lower() in ("not fitted", "non monté")
            if dnp:
                poser(ligne, "monte", 0, src, FICHIER)
            ligne["_profil"], ligne["_boitier"] = p, b
            ligne["_valeur"], ligne["_empreinte"] = str(v.get("valeur", "")), str(v.get("empreinte", ""))
            if v.get("origine"):
                ligne["_origine"] = v["origine"]

        elif dom == "M":
            n_m += 1
            item = str(v.get("item", "")).strip()
            ident = ("M" + (item.zfill(2) if item.isdigit() else item)) if item else f"M{n_m:02d}"
            poser(ligne, "id", ident, src, FICHIER if item else "A")
            des = v.get("designation") or v.get("nom") or v.get("numero_piece")
            if v.get("designation") and v.get("nom") and v["nom"] not in v["designation"]:
                des = f"{v['nom']} : {v['designation']}"
            poser(ligne, "designation", des, src, FICHIER)
            poser(ligne, "quantite", v.get("quantite") or 1, src, FICHIER if v.get("quantite") else "C")
            poser(ligne, "reference_fabricant", v.get("numero_piece") or v.get("mpn"), src, FICHIER)
            poser(ligne, "fabricant", v.get("fabricant"), src, FICHIER)
            poser(ligne, "fournisseur", v.get("fournisseur"), src, FICHIER)
            if v.get("matiere"):
                poser(ligne, "composition", v["matiere"], src, FICHIER)
            if v.get("masse") not in (None, ""):
                g, note = R.masse_en_grammes(v["masse"], entete_masse)
                if g is not None:
                    conf = "C" if note else "B"
                    poser(ligne, "masse_unitaire_g", g, f"{src} (masse de la CAO" + (f", {note})" if note else ")"), conf)
                    poser(ligne, "confiance_masse", conf, "masse calculée par la CAO", conf)
                    poser(ligne, "source_masse", "Masse calculée par la CAO" + (f" ({note})" if note else ""),
                          src, "B")
            if v.get("origine"):
                ligne["_origine"] = v["origine"]

        elif dom == "L":
            purl = str(v.get("purl", "")).strip()
            nom, version = v.get("paquet") or v.get("nom") or "", v.get("version") or ""
            eco = v.get("ecosysteme") or ""
            if purl:
                ligne.update(_depuis_purl(purl, src))
            poser(ligne, "paquet", nom, src, FICHIER)
            poser(ligne, "paquet_version", version, src, FICHIER)
            poser(ligne, "ecosysteme", str(eco).lower(), src, FICHIER)
            poser(ligne, "depot", v.get("depot"), src, FICHIER)
            poser(ligne, "designation", v.get("designation") or f"{nom} {version}".strip(), src, FICHIER)

        else:
            poser(ligne, "designation", v.get("designation") or v.get("nom") or v.get("valeur"), src, FICHIER)
            poser(ligne, "reference_fabricant", v.get("mpn") or v.get("numero_piece"), src, FICHIER)
            poser(ligne, "quantite", v.get("quantite"), src, FICHIER)

        if dom in ("M", "E", "L") and not ligne.get("domaine"):
            poser(ligne, "domaine", dom, f"format reconnu : {fmt}", "A")
        if ligne.get("designation") or ligne.get("id") or ligne.get("reference_fabricant") or ligne.get("paquet"):
            imp.lignes.append(ligne)
    if hors:
        imp.notes.append(f"{hors} ligne(s) hors composants écartées (points de test, trous de fixation, mires).")
    return imp


# ------------------------------------------------------------------ SBOM

def _depuis_purl(purl: str, src: str) -> dict:
    """pkg:pypi/requests@2.31.0 -> écosystème, paquet, version ; pkg:github/o/r@v -> dépôt."""
    ligne: dict = {}
    m = re.match(r"pkg:([a-z0-9.+-]+)/(.+?)(?:@([^?#]+))?(?:[?#].*)?$", purl, re.I)
    if not m:
        return ligne
    typ, chemin_p, version = m.group(1).lower(), m.group(2), m.group(3) or ""
    from urllib.parse import unquote
    chemin_p, version = unquote(chemin_p), unquote(version)
    if typ in R.ECOSYSTEMES:
        nom = chemin_p.replace("/", ":") if typ == "maven" else chemin_p
        poser(ligne, "ecosysteme", R.ECOSYSTEMES[typ], f"{src} (purl)", "A")
        poser(ligne, "paquet", nom, f"{src} (purl)", "A")
        poser(ligne, "paquet_version", version, f"{src} (purl)", "A")
    elif typ == "github":
        poser(ligne, "depot", "https://github.com/" + chemin_p, f"{src} (purl)", "A")
        poser(ligne, "paquet", chemin_p.split("/")[-1], f"{src} (purl)", "A")
        poser(ligne, "paquet_version", version, f"{src} (purl)", "A")
    else:  # deb, rpm, apk, generic... : nom du paquet système
        poser(ligne, "paquet", chemin_p.split("/")[-1], f"{src} (purl)", "A")
        poser(ligne, "paquet_version", version, f"{src} (purl)", "A")
        ligne["_purl_type"] = typ
    return ligne


def lire_cyclonedx(chemin: Path, data: dict) -> Import:
    imp = Import(chemin.name, f"CycloneDX {data.get('specVersion', '')}".strip(), "L")
    src = chemin.name

    def parcourir(composants):
        for c in composants or []:
            yield c
            yield from parcourir(c.get("components"))

    for c in parcourir(data.get("components")):
        ligne = _depuis_purl(c.get("purl", ""), src) if c.get("purl") else {}
        nom = c.get("name", "")
        if c.get("group") and not ligne.get("paquet"):
            nom = f"{c['group']}/{nom}" if c.get("purl", "").startswith("pkg:npm") else f"{c['group']}:{nom}"
        poser(ligne, "paquet", nom, src, FICHIER)
        poser(ligne, "paquet_version", c.get("version", ""), src, FICHIER)
        for ref in c.get("externalReferences") or []:
            if ref.get("type") == "vcs" and "github.com" in str(ref.get("url", "")):
                depot = re.sub(r"^git\+|\.git$", "", str(ref["url"]))
                poser(ligne, "depot", depot, src, FICHIER)
        typ = R.TYPES_LOGICIEL.get(c.get("type", ""), "Composant logiciel")
        poser(ligne, "designation", c.get("description") or f"{typ} {c.get('name', '')} {c.get('version', '')}".strip(),
              src, FICHIER)
        poser(ligne, "domaine", "L", "format reconnu : SBOM CycloneDX", "A")
        ligne["_type_logiciel"] = c.get("type", "")
        imp.lignes.append(ligne)
    if not imp.lignes:
        imp.notes.append("Aucun composant dans la SBOM.")
    return imp


def lire_spdx(chemin: Path, data: dict) -> Import:
    imp = Import(chemin.name, f"SPDX {data.get('spdxVersion', '')}".strip(), "L")
    src = chemin.name
    racines = set(data.get("documentDescribes") or [])
    paquets = data.get("packages") or []
    if len(paquets) > 1:
        paquets = [p for p in paquets if p.get("SPDXID") not in racines] or paquets
    for p in paquets:
        ligne: dict = {}
        for ref in p.get("externalRefs") or []:
            if ref.get("referenceType") == "purl":
                ligne.update(_depuis_purl(ref.get("referenceLocator", ""), src))
        poser(ligne, "paquet", p.get("name", ""), src, FICHIER)
        poser(ligne, "paquet_version", p.get("versionInfo", ""), src, FICHIER)
        dl = str(p.get("downloadLocation", ""))
        if "github.com" in dl:
            poser(ligne, "depot", re.sub(r"^git\+|\.git$|@.*$", "", dl), src, FICHIER)
        poser(ligne, "designation", p.get("summary") or p.get("description") or
              f"Composant logiciel {p.get('name', '')} {p.get('versionInfo', '')}".strip(), src, FICHIER)
        poser(ligne, "domaine", "L", "format reconnu : SBOM SPDX", "A")
        imp.lignes.append(ligne)
    return imp


# ------------------------------------------------------------------ point d'entrée

def lire(chemin: str | Path) -> Import:
    """Lit un fichier ; préfixe facultatif « E= », « M= » ou « L= » pour imposer le domaine
    (le signe égal évite toute confusion avec une lettre de lecteur Windows)."""
    texte = str(chemin)
    domaine = ""
    m = re.match(r"^([EMLeml])=(.+)$", texte)
    if m:
        domaine, texte = m.group(1).upper(), m.group(2)
    chemin = Path(texte)
    if not chemin.exists():
        raise SystemExit(f"Fichier introuvable : {chemin}")
    suffixe = chemin.suffix.lower()
    if suffixe == ".json":
        data = json.loads(chemin.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict) and data.get("bomFormat") == "CycloneDX":
            return lire_cyclonedx(chemin, data)
        if isinstance(data, dict) and data.get("spdxVersion"):
            return lire_spdx(chemin, data)
        raise SystemExit(f"{chemin.name} : JSON non reconnu (CycloneDX ou SPDX attendu).")
    if suffixe in (".xml", ".spdx", ".rdf"):
        raise SystemExit(f"{chemin.name} : exportez la SBOM en JSON (CycloneDX ou SPDX), format lu par l'outil.")
    if suffixe in (".xlsx", ".xlsm", ".csv", ".txt", ".tsv"):
        return lire_tableau(chemin, domaine)
    if suffixe == ".xls":
        raise SystemExit(f"{chemin.name} : enregistrez le fichier au format .xlsx ou .csv.")
    raise SystemExit(f"{chemin.name} : format non pris en charge (CSV, XLSX, JSON CycloneDX ou SPDX).")
