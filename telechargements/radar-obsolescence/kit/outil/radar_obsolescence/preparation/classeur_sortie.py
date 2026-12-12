"""Classeur de la nomenclature préparée : le classeur du kit, rempli, avec la trace de chaque valeur.

Onglets ajoutés : Préparation (ce qui a été lu, ce qui reste à faire), Questions (classées par impact,
avec un lien vers la case), Sources des valeurs, et trois vues par usage (radar, cycle de vie,
cartographie) qui relisent l'onglet Nomenclature sans rien dupliquer.
Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from ..classeur import CREME, GRIS_FOND, GRIS_TXT, LIBELLES, MARINE, POLICE, PRODUIT, SARCELLE, generer
from ..nomenclature import COLONNES

TEINTE = {"A": "DDF0EF", "B": "DDF0EF", "C": "FBEBCB"}  # sarcelle clair : source ; ambre clair : estimation
AMBRE = "B7791F"
LIBELLE_CONFIANCE = {"fichier": "repris du fichier déposé", "A": "A : source sûre", "B": "B : déduction fiable",
                     "C": "C : estimation par défaut, à vérifier"}

VUES = {
    "Vue radar": ("Ce qu'utilise le radar d'obsolescence", [
        "id", "designation", "domaine", "quantite", "fonction_critique", "fabricant", "reference_fabricant",
        "nb_sources", "statut_cycle_vie", "piece_specifique", "piece_usure", "remplacable_utilisateur",
        "etapes_demontage", "disponibilite_pieces_ans", "logiciel_produit", "logiciel_version", "ecosysteme",
        "paquet", "paquet_version", "depot", "dependance_cloud", "date_fin_support"]),
    "Vue cycle de vie": ("Ce qu'utilise l'inventaire du cycle de vie (préparation de l'ACV)", [
        "id", "designation", "domaine", "quantite", "categorie_acv", "masse_unitaire_g", "confiance_masse",
        "source_masse", "composition", "categorie_inventaire", "unite_flux", "zone_provenance",
        "statut_provenance", "remplacement", "nb_remplacements"]),
    "Vue cartographie": ("Ce qu'utilise la cartographie de démontage", [
        "id", "designation", "domaine", "quantite", "fonction_critique", "piece_usure", "remplacable_utilisateur",
        "ref_demontage", "etapes_demontage"]),
}


def ecrire_classeur(prep, chemin: Path) -> Path:
    import openpyxl
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    donnees = [{k: v for k, v in l.items() if not k.startswith("_")} for l in prep.lignes]
    generer(chemin, donnees=donnees, produit=prep.produit)
    wb = openpyxl.load_workbook(chemin)
    fin = Side(style="thin", color="D5DDE5")
    bord = Border(left=fin, right=fin, top=fin, bottom=fin)
    rempl = lambda c: PatternFill("solid", start_color=c)
    f = lambda **k: Font(name=POLICE, size=k.pop("size", 9), **k)
    lettre = {c: get_column_letter(i) for i, c in enumerate(COLONNES, start=1)}

    # ------------------------------------------------------------ teintes et commentaires de trace
    wn = wb["Nomenclature"]
    wn["A1"] = "Nomenclature préparée"
    wn["A2"] = ("Valeurs reprises des fichiers déposés (crème), trouvées dans une source (sarcelle clair) ou "
                "estimées par défaut (ambre clair, à vérifier). Survoler une case pour sa source.")
    wn["A3"] = "Fond crème : fichier ou saisie    Sarcelle clair : source ou déduction    Ambre clair : estimation à vérifier"
    compte = Counter()
    for i, l in enumerate(prep.lignes):
        for col, (source, conf) in l.get("_trace", {}).items():
            if col not in lettre:
                continue
            compte[conf] += 1
            if conf in TEINTE:
                c = wn[f"{lettre[col]}{6 + i}"]
                c.fill = rempl(TEINTE[conf])
                c.comment = Comment(f"Source : {source}\nConfiance : {LIBELLE_CONFIANCE[conf]}", "PPC",
                                    width=260, height=70)
    wn.sheet_properties.tabColor = SARCELLE

    # ------------------------------------------------------------ Questions
    wq = wb.create_sheet("Questions", 1)
    wq.sheet_properties.tabColor = AMBRE
    wq["A1"] = "Questions classées par impact"
    wq["A1"].font = f(size=16, bold=True, color=MARINE)
    wq["A2"] = ("Seules les données qui changent le résultat sont demandées. Répondre dans l'onglet Nomenclature "
                "(lien « Aller à la case ») ou Produit, en commençant par la priorité 1.")
    wq["A2"].font = f(color=GRIS_TXT)
    wq.sheet_view.showGridLines = False
    titres = (("Priorité", 9), ("Usage", 18), ("Repère", 16), ("Désignation", 34), ("Question", 60),
              ("Pourquoi c'est utile", 60), ("Aller à la case", 14))
    for j, (t, w) in enumerate(titres, start=1):
        c = wq.cell(4, j, t)
        c.font = f(bold=True, color="FFFFFF")
        c.fill = rempl(MARINE)
        c.border = bord
        wq.column_dimensions[get_column_letter(j)].width = w
    lignes_produit = {cle: 5 + k for k, (cle, _, _) in enumerate(PRODUIT)}
    for r, q in enumerate(prep.questions, start=5):
        valeurs = (q["priorite"], q["usage"], q["repere"], q["designation"], q["question"], q["pourquoi"])
        for j, v in enumerate(valeurs, start=1):
            c = wq.cell(r, j, v)
            c.font = f(bold=(j == 1))
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = bord
        wq.cell(r, 1).fill = rempl({1: "F6D2CB", 2: "FBEBCB", 3: GRIS_FOND}[q["priorite"]])
        cible = None
        if q["usage"] == "Produit" and q["champ"] in lignes_produit:
            cible = f"'Produit'!B{lignes_produit[q['champ']]}"
        elif q["index"] is not None and q["champ"] in lettre:
            cible = f"'Nomenclature'!{lettre[q['champ']]}{6 + q['index']}"
        c = wq.cell(r, 7, "Aller à la case" if cible else "")
        if cible:
            from openpyxl.worksheet.hyperlink import Hyperlink
            c.hyperlink = Hyperlink(ref=c.coordinate, location=cible, display="Aller à la case")
            c.font = f(color=SARCELLE, underline="single")
        c.border = bord
    wq.freeze_panes = "A5"
    if prep.questions:
        wq.auto_filter.ref = f"A4:G{4 + len(prep.questions)}"

    # ------------------------------------------------------------ Sources des valeurs
    ws = wb.create_sheet("Sources des valeurs")
    ws.sheet_properties.tabColor = GRIS_TXT
    ws["A1"] = "Sources des valeurs"
    ws["A1"].font = f(size=16, bold=True, color=MARINE)
    ws["A2"] = "Une ligne par valeur ajoutée ou reprise : d'où elle vient et quelle confiance lui accorder."
    ws["A2"].font = f(color=GRIS_TXT)
    for j, (t, w) in enumerate((("Repère", 14), ("Colonne", 30), ("Valeur", 40), ("Source", 50), ("Confiance", 30)), start=1):
        c = ws.cell(4, j, t)
        c.font = f(bold=True, color="FFFFFF")
        c.fill = rempl(MARINE)
        ws.column_dimensions[get_column_letter(j)].width = w
    r = 5
    for l in prep.lignes:
        for col, (source, conf) in l.get("_trace", {}).items():
            if col not in LIBELLES:
                continue
            for j, v in enumerate((str(l.get("id", "")), LIBELLES[col].replace("\n", " "), l.get(col),
                                   source, LIBELLE_CONFIANCE.get(conf, conf)), start=1):
                ws.cell(r, j, v).font = f()
            if conf in TEINTE:
                ws.cell(r, 5).fill = rempl(TEINTE[conf])
            r += 1
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:E{max(r - 1, 5)}"

    # ------------------------------------------------------------ vues par usage (formules, sans copie)
    n = len(prep.lignes)
    for nom, (note, cols) in VUES.items():
        wv = wb.create_sheet(nom)
        wv.sheet_properties.tabColor = GRIS_TXT
        wv["A1"] = nom
        wv["A1"].font = f(size=16, bold=True, color=MARINE)
        wv["A2"] = note + " : lecture seule, saisir dans l'onglet Nomenclature."
        wv["A2"].font = f(color=GRIS_TXT)
        wv.sheet_view.showGridLines = False
        extra = nom == "Vue cycle de vie"
        for j, col in enumerate(cols + (["masse_totale"] if extra else []), start=1):
            libelle = "Masse totale (g)" if col == "masse_totale" else LIBELLES[col]
            c = wv.cell(4, j, libelle)
            c.font = f(bold=True, color="FFFFFF")
            c.fill = rempl(MARINE)
            c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
            c.border = bord
            wv.column_dimensions[get_column_letter(j)].width = 34 if col == "designation" else 14
        wv.row_dimensions[4].height = 42
        for i in range(n):
            ligne_src = 6 + i
            for j, col in enumerate(cols, start=1):
                ref = f"Nomenclature!{lettre[col]}{ligne_src}"
                c = wv.cell(5 + i, j, f'=IF({ref}="","",{ref})')
                c.font = f()
                c.fill = rempl(GRIS_FOND)
                c.border = bord
            if extra:
                q, m = f"Nomenclature!{lettre['quantite']}{ligne_src}", f"Nomenclature!{lettre['masse_unitaire_g']}{ligne_src}"
                c = wv.cell(5 + i, len(cols) + 1, f'=IF(OR({q}="",{m}=""),"",{q}*{m})')
                c.font = f(bold=True)
                c.fill = rempl(GRIS_FOND)
                c.number_format = "0.000"
                c.border = bord
        if extra and n:
            lt = get_column_letter(len(cols) + 1)
            c = wv.cell(6 + n, len(cols), "Total (g)")
            c.font = f(bold=True)
            c = wv.cell(6 + n, len(cols) + 1, f"=SUM({lt}5:{lt}{4 + n})")
            c.font = f(bold=True, color=MARINE)
            c.number_format = "0.0"
        wv.freeze_panes = "C5"

    # ------------------------------------------------------------ Préparation (premier onglet)
    wp = wb.create_sheet("Préparation", 0)
    wp.sheet_properties.tabColor = MARINE
    wp.sheet_view.showGridLines = False
    wp.column_dimensions["A"].width = 3
    for col, w in zip("BCDEFG", (34, 34, 12, 8, 60, 4)):
        wp.column_dimensions[col].width = w
    wp["B2"] = "Nomenclature préparée automatiquement"
    wp["B2"].font = f(size=18, bold=True, color=MARINE)
    wp["B3"] = "Association pour la Pérennité Programmée Circulaire (PPC), GT1, licence CC BY-SA 4.0"
    wp["B3"].font = f(size=10, color=GRIS_TXT)
    r = 5
    wp.cell(r, 2, "Fichiers lus").font = f(size=12, bold=True, color=MARINE)
    r += 1
    for j, t in enumerate(("Fichier", "Format reconnu", "Domaine", "Lignes", "Remarques"), start=2):
        c = wp.cell(r, j, t)
        c.font = f(bold=True, color="FFFFFF")
        c.fill = rempl(MARINE)
    for imp in prep.imports:
        r += 1
        dom = {"E": "Électronique", "M": "Mécanique", "L": "Logiciel"}.get(imp.domaine, imp.domaine)
        for j, v in enumerate((imp.fichier, imp.format, dom, len(imp.lignes), " ; ".join(imp.notes)), start=2):
            c = wp.cell(r, j, v)
            c.font = f()
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = bord
    r += 2
    wp.cell(r, 2, "Ce que l'outil a fait").font = f(size=12, bold=True, color=MARINE)
    par_dom = Counter(str(l.get("domaine", "?")).upper()[:1] for l in prep.lignes)
    stats = [
        ("Lignes de nomenclature", f"{len(prep.lignes)} (mécanique {par_dom.get('M', 0)}, électronique "
                                   f"{par_dom.get('E', 0)}, logiciel {par_dom.get('L', 0)})", None),
        ("Valeurs reprises des fichiers", compte["fichier"], CREME),
        ("Valeurs trouvées ou déduites", compte["A"] + compte["B"], TEINTE["A"]),
        ("Valeurs estimées, à vérifier", compte["C"], TEINTE["C"]),
        ("Questions", f"{len(prep.questions)} dont {sum(q['priorite'] == 1 for q in prep.questions)} "
                      "de priorité 1 (onglet Questions)", None),
    ]
    for k, v, teinte in stats:
        r += 1
        wp.cell(r, 2, k).font = f(size=10)
        c = wp.cell(r, 3, v)
        c.font = f(size=10, bold=True)
        c.alignment = Alignment(horizontal="left")
        if teinte:
            c.fill = rempl(teinte)
    for ligne in prep.journal:
        r += 1
        wp.cell(r, 2, ligne).font = f(color=GRIS_TXT)
    r += 2
    wp.cell(r, 2, "Étapes suivantes").font = f(size=12, bold=True, color=MARINE)
    etapes = [
        ("1. Répondre aux questions", "Onglet Questions, priorité 1 d'abord : chaque ligne renvoie à la case à remplir."),
        ("2. Vérifier les estimations", "Cases ambre clair de l'onglet Nomenclature : masses par boîtier, matières "
                                        "déduites. Survoler une case pour sa source."),
        ("3. Lancer le radar", "python radar.py ce_classeur.xlsx, ou glisser le classeur sur lancer_radar_windows.bat."),
        ("4. Préparer l'ACV", "L'inventaire du cycle de vie lit ce même classeur (onglet Vue cycle de vie pour contrôler)."),
        ("5. Cartographier", "Les repères de la Vue cartographie se reportent dans la carte de démontage ; son fichier "
                             "etapes_par_composant.csv complète ensuite les étapes avec l'option --carte."),
    ]
    for k, v in etapes:
        r += 1
        wp.cell(r, 2, k).font = f(size=10, bold=True)
        c = wp.cell(r, 3, v)
        c.font = f(size=10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        wp.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
        wp.row_dimensions[r].height = 26
    r += 2
    wp.cell(r, 2, "Légende").font = f(size=12, bold=True, color=MARINE)
    for k, teinte in (("Repris du fichier ou saisi", CREME), ("Trouvé dans une source ou déduit (A, B)", TEINTE["A"]),
                      ("Estimé par défaut, à vérifier (C)", TEINTE["C"]), ("Calculé (vues)", GRIS_FOND)):
        r += 1
        c = wp.cell(r, 2, k)
        c.font = f(size=10)
        c.fill = rempl(teinte)
        c.border = bord
    wb.active = 0
    for feuille in wb.worksheets:
        feuille.sheet_view.tabSelected = feuille.title == "Préparation"
        feuille.page_setup.orientation = "landscape"
        feuille.sheet_properties.pageSetUpPr.fitToPage = True
        feuille.page_setup.fitToWidth = 1
        feuille.page_setup.fitToHeight = 0
    wb.save(chemin)
    _ecrire_resume(prep, compte, chemin.with_suffix(".json"))
    return chemin


def _ecrire_resume(prep, compte: Counter, chemin: Path):
    """Chiffres clés de la préparation (repris par le guide du kit)."""
    import json
    par_dom = Counter(str(l.get("domaine", "?")).upper()[:1] for l in prep.lignes)
    resume = {
        "fichiers": [{"fichier": i.fichier, "format": i.format, "domaine": i.domaine, "lignes": len(i.lignes)}
                     for i in prep.imports],
        "nb_fichiers": len(prep.imports),
        "lignes": len(prep.lignes), "par_domaine": dict(par_dom),
        "valeurs_ajoutees": compte["A"] + compte["B"] + compte["C"],
        "valeurs": {"fichier": compte["fichier"], "trouvees": compte["A"] + compte["B"], "estimees": compte["C"]},
        "questions": len(prep.questions), "prioritaires": sum(q["priorite"] == 1 for q in prep.questions),
    }
    chemin.write_text(json.dumps(resume, ensure_ascii=False, indent=1), encoding="utf-8")
