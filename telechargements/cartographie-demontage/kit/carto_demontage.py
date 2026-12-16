#!/usr/bin/env python3
"""
Générateur de cartographie de démontage (Disassembly Map, De Fazio et al., 2021)
Association PPC, groupe de travail GT1. Code sous licence MIT.

Lit le classeur PPC-GT1 (onglets Composants et Démontage) et produit, pour chaque scénario :
  - une carte au format Mermaid (.mmd), lisible par draw.io, GitLab, GitHub, Notion, Obsidian ;
  - une carte au format Graphviz (.dot) et, si Graphviz est installé, son rendu SVG et PNG ;
  - le nombre d'étapes nécessaires pour atteindre chaque composant ;
  - un visualiseur (visualiseur.html) à ouvrir dans un navigateur : carte ajustée à l'écran,
    zoom, déplacement, comparaison côte à côte et tableaux ;
puis un tableau comparatif des scénarios (CSV et Markdown) et resume.json (chiffres clés
lus par les générateurs du dépôt pour tenir le guide et la page d'accueil à jour).

Usage :
    python carto_demontage.py classeur.xlsx [-o dossier_sortie]

Dépendance : openpyxl (pip install openpyxl). Graphviz est facultatif (https://graphviz.org).
"""
import argparse
import csv
import json
import re
import shutil
import subprocess
import unicodedata
import sys
from collections import OrderedDict
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:
    sys.exit("openpyxl est requis : pip install openpyxl")

# Couleurs : mode de démontage x effort (clair = faible, foncé = élevé), d'après la légende De Fazio
COULEURS = {
    "Main": {"Faible": "#CDEFD9", "Modéré": "#7FD1A0", "Élevé": "#2E9E5B"},
    "Outil simple": {"Faible": "#FFE3C2", "Modéré": "#FDB56B", "Élevé": "#E07B12"},
    "Outil multi-mouvements": {"Faible": "#F9D3E3", "Modéré": "#EE8DB6", "Élevé": "#C93D7A"},
}
FORMES_DOT = {"Main": "box", "Outil simple": "box", "Outil multi-mouvements": "hexagon"}
PENALITES = OrderedDict([
    ("manipulation", "M"), ("visibilité", "V"), ("outil spécifique", "O"), ("non réutilisable", "N"),
])
__version__ = "2.1.0"
__version__ = "2.1.0"
CORAIL, MARINE, SARCELLE = "#E8735A", "#1F3A5F", "#1A8C8C"


def norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def liste(s):
    return [x.strip() for x in re.split(r"[,;]", str(s or "")) if x.strip()]


def trouver_entete(ws, mot):
    for row in ws.iter_rows(min_row=1, max_row=15):
        for c in row:
            if c.value and mot.lower() in str(c.value).lower():
                return c.row
    raise ValueError(f"En-tête « {mot} » introuvable dans l'onglet {ws.title}")


def colonnes(ws, r):
    return {norm(c.value).lower(): c.column - 1 for c in ws[r] if c.value}


def col(cols, *mots):
    for k, i in cols.items():
        if all(m in k for m in mots):
            return i
    return None


def lire_composants(wb):
    ws = wb["Composants"]
    r = trouver_entete(ws, "Désignation")
    cols = colonnes(ws, r)
    i_ref, i_nom = col(cols, "réf"), col(cols, "désignation")
    i_eco, i_env, i_def = col(cols, "économique"), col(cols, "environnemental"), col(cols, "défaillance")
    seuil_crit, seuil_score = 3, 6
    if "Paramètres" in wb.sheetnames:
        for row in wb["Paramètres"].iter_rows(values_only=True):
            if row and row[0] and isinstance(row[1], (int, float)):
                if "critère déclenchant" in str(row[0]):
                    seuil_crit = row[1]
                if "score total" in str(row[0]).lower():
                    seuil_score = row[1]
    comps = OrderedDict()
    for row in ws.iter_rows(min_row=r + 1, values_only=True):
        if row[i_ref] in (None, "") or not row[i_nom]:
            continue
        notes = [row[i] if isinstance(row[i], (int, float)) else 0 for i in (i_eco, i_env, i_def)]
        motifs = [m for m, n in zip(("€", "Env", "Déf"), notes) if n >= seuil_crit]
        cible = bool(motifs) or sum(notes) >= seuil_score
        comps[str(row[i_ref]).strip()] = {"nom": norm(row[i_nom]), "cible": cible, "motifs": motifs, "notes": notes}
    return comps


def lire_etapes(wb):
    ws = wb["Démontage"]
    r = trouver_entete(ws, "N° étape")
    cols = colonnes(ws, r)
    idx = {
        "scenario": col(cols, "scénario"), "id": col(cols, "n° étape"), "action": col(cols, "action"),
        "libere": col(cols, "libérés"), "prereq": col(cols, "prérequises"), "mode": col(cols, "mode"),
        "outil": col(cols, "outil (abrév"), "effort": col(cols, "effort"), "fixation": col(cols, "type de fixation"),
        "nb": col(cols, "nb de fixations"),
    }
    i_pen = {k: col(cols, "pénalité", k) for k in PENALITES}
    scen = OrderedDict()
    for row in ws.iter_rows(min_row=r + 1, values_only=True):
        if not row[idx["id"]] or not row[idx["action"]]:
            continue
        s = norm(row[idx["scenario"]]) or "Actuel"
        e = {k: row[i] if i is not None else None for k, i in idx.items()}
        e["id"], e["libere"], e["prereq"] = norm(e["id"]), liste(e["libere"]), liste(e["prereq"])
        e["mode"] = norm(e["mode"]) or "Main"
        e["effort"] = norm(e["effort"]) or "Faible"
        e["penalites"] = [code for k, code in PENALITES.items()
                          if i_pen[k] is not None and norm(row[i_pen[k]]).lower() == "oui"]
        scen.setdefault(s, OrderedDict())[e["id"]] = e
    return scen


def verifier(etapes, comps, scenario):
    alertes = []
    for e in etapes.values():
        for p in e["prereq"]:
            if p not in etapes:
                alertes.append(f"[{scenario}] {e['id']} : prérequis inconnu {p}")
        for c in e["libere"]:
            if c not in comps:
                alertes.append(f"[{scenario}] {e['id']} : composant {c} absent de l'onglet Composants")
    # détection de cycle
    etat = {}

    def visite(n, pile):
        etat[n] = 1
        for p in etapes[n]["prereq"]:
            if p in etapes:
                if etat.get(p) == 1:
                    alertes.append(f"[{scenario}] boucle dans les prérequis : {' > '.join(pile + [p])}")
                elif not etat.get(p):
                    visite(p, pile + [p])
        etat[n] = 2

    for n in etapes:
        if not etat.get(n):
            visite(n, [n])
    return alertes


def ancetres(etapes, eid, memo):
    if eid in memo:
        return memo[eid]
    memo[eid] = {eid}
    res = {eid}
    for p in etapes[eid]["prereq"]:
        if p in etapes:
            res |= ancetres(etapes, p, memo)
    memo[eid] = res
    return res


def etapes_par_composant(etapes):
    memo, res = {}, {}
    for e in etapes.values():
        n = len(ancetres(etapes, e["id"], memo))
        for c in e["libere"]:
            res[c] = min(res.get(c, 10**6), n)
    return res


def libelle_action(e, sep):
    l1 = norm(e["action"])
    det = [x for x in (norm(e["fixation"]), f"x{e['nb']}" if e["nb"] not in (None, "", 1) else "") if x]
    if e["outil"]:
        det.append(f"[{norm(e['outil'])}]")
    lignes = [f"{e['id']} {l1}"]
    if det:
        lignes.append(" ".join(det))
    if e["penalites"]:
        lignes.append("Pénalités : " + " ".join(e["penalites"]))
    return sep.join(lignes)


def libelle_comp(refs, comps, sep):
    noms = [comps.get(c, {"nom": "?"})["nom"] for c in refs]
    return ", ".join(refs) + sep + ", ".join(noms)


def est_cible(refs, comps):
    return any(comps.get(c, {}).get("cible") for c in refs)


def to_mermaid(scenario, etapes, comps, nb):
    q = lambda s: s.replace('"', "'")
    out = ["%% Cartographie de démontage, scénario " + scenario,
           "%% Généré par carto_demontage.py (Association PPC, GT1, CC BY-SA 4.0)",
           "flowchart TD",
           '    P0(("Produit<br/>assemblé")):::produit']
    sortie = {}
    for e in etapes.values():
        a = f"A_{e['id']}"
        lab = q(libelle_action(e, "<br/>"))
        forme = {"Main": f'{a}("{lab}")', "Outil simple": f'{a}["{lab}"]'}.get(e["mode"], f'{a}{{{{"{lab}"}}}}')
        out.append(f"    {forme}:::{classe(e)}")
        if e["libere"]:
            c = f"C_{e['id']}"
            pas = max(nb.get(x, 0) for x in e["libere"])
            out.append(f'    {c}(("{q(libelle_comp(e["libere"], comps, "<br/>"))}<br/>{pas} étape{"s" if pas > 1 else ""}")):::{"cible" if est_cible(e["libere"], comps) else "comp"}')
            out.append(f"    {a} --> {c}")
            sortie[e["id"]] = c
        else:
            sortie[e["id"]] = a
    for e in etapes.values():
        a = f"A_{e['id']}"
        pre = [p for p in e["prereq"] if p in etapes]
        if not pre:
            out.append(f"    P0 --> {a}")
        elif len(pre) == 1:
            out.append(f"    {sortie[pre[0]]} --> {a}")
        else:
            et = f"ET_{e['id']}"
            out.append(f'    {et}(("&")):::et')
            for p in pre:
                out.append(f"    {sortie[p]} --> {et}")
            out.append(f"    {et} --> {a}")
    out += ["    classDef produit fill:#1F3A5F,color:#fff,stroke:#1F3A5F",
            "    classDef comp fill:#fff,stroke:#1F3A5F,stroke-width:1.5px,color:#1F3A5F",
            f"    classDef cible fill:#FDECE8,stroke:{CORAIL},stroke-width:3px,color:#1F3A5F",
            "    classDef et fill:#1A8C8C,color:#fff,stroke:#1A8C8C"]
    for mode, tons in COULEURS.items():
        for eff, coul in tons.items():
            txt = "#fff" if eff == "Élevé" else "#1F3A5F"
            out.append(f"    classDef {nom_classe(mode, eff)} fill:{coul},stroke:#555,color:{txt}")
    return "\n".join(out) + "\n"


def nom_classe(mode, eff):
    m = {"Main": "main", "Outil simple": "simple", "Outil multi-mouvements": "multi"}.get(mode, "main")
    f = {"Faible": "f", "Modéré": "m", "Élevé": "e"}.get(eff, "f")
    return f"{m}_{f}"


def classe(e):
    return nom_classe(e["mode"] if e["mode"] in COULEURS else "Main", e["effort"])


def to_dot(scenario, etapes, comps, nb, legende=True):
    q = lambda s: s.replace('"', '\\"')
    out = [f'digraph "{q(scenario)}" {{',
           '  graph [rankdir=TB, fontname="Arial", nodesep=0.35, ranksep=0.35, bgcolor="white",',
           (f'         label="Cartographie de démontage : scénario {q(scenario)}", labelloc=t, fontsize=16, fontcolor="{MARINE}"];' if legende else '         pad=0.2];'),
           '  node [fontname="Arial", fontsize=10];',
           '  edge [color="#555555", arrowsize=0.7];',
           f'  P0 [label="Produit\\nassemblé", shape=circle, style=filled, fillcolor="{MARINE}", fontcolor=white, width=1.1, fixedsize=true];']
    sortie = {}
    for e in etapes.values():
        mode = e["mode"] if e["mode"] in COULEURS else "Main"
        coul = COULEURS[mode].get(e["effort"], COULEURS[mode]["Faible"])
        style = "rounded,filled" if mode == "Main" else "filled"
        txt = "white" if e["effort"] == "Élevé" else MARINE
        out.append(f'  A_{e["id"]} [label="{q(libelle_action(e, chr(10)))}", shape={FORMES_DOT[mode]}, style="{style}", '
                   f'fillcolor="{coul}", fontcolor="{txt}", color="#555555", fontsize=9];')
        if e["libere"]:
            cible = est_cible(e["libere"], comps)
            motifs = sorted({m for c in e["libere"] for m in comps.get(c, {}).get("motifs", [])})
            pas = max(nb.get(c, 0) for c in e["libere"])
            lab = libelle_comp(e["libere"], comps, "\n") + f"\n{pas} étape{'s' if pas > 1 else ''}"
            if cible and motifs:
                lab += "\n" + " ".join(motifs)
            out.append(f'  C_{e["id"]} [label="{q(lab)}", shape=circle, width=1.15, fixedsize=false, margin=0.02, fontsize=8.5, '
                       f'style=filled, fillcolor="{"#FDECE8" if cible else "white"}", color="{CORAIL if cible else MARINE}", '
                       f'penwidth={3 if cible else 1.2}, fontcolor="{MARINE}"];')
            out.append(f'  A_{e["id"]} -> C_{e["id"]};')
            sortie[e["id"]] = f"C_{e['id']}"
        else:
            sortie[e["id"]] = f"A_{e['id']}"
    for e in etapes.values():
        pre = [p for p in e["prereq"] if p in etapes]
        if not pre:
            out.append(f'  P0 -> A_{e["id"]};')
        elif len(pre) == 1:
            out.append(f'  {sortie[pre[0]]} -> A_{e["id"]};')
        else:
            out.append(f'  ET_{e["id"]} [label="&", shape=circle, style=filled, fillcolor="{SARCELLE}", fontcolor=white, width=0.35, fixedsize=true];')
            for p in pre:
                out.append(f'  {sortie[p]} -> ET_{e["id"]};')
            out.append(f'  ET_{e["id"]} -> A_{e["id"]};')
    if legende:
        out.append(legende_dot())
    out.append("}")
    return "\n".join(out) + "\n"


def legende_dot():
    l = ['  subgraph cluster_legende {', '    label="Légende"; fontsize=11; fontcolor="#1F3A5F"; color="#C9D2DC"; style=rounded;']
    for i, (mode, forme) in enumerate(FORMES_DOT.items()):
        st = "rounded,filled" if mode == "Main" else "filled"
        l.append(f'    L{i} [label="{mode}", shape={forme}, style="{st}", fillcolor="{COULEURS[mode]["Modéré"]}", fontsize=8];')
    l.append('    L3 [label="Teinte claire à foncée :\\neffort faible, modéré, élevé\\n\\nPénalités : M manipulation,\\nV visibilité réduite, O outil\\nspécifique, N fixation non\\nréutilisable", shape=note, fontsize=8, color="#C9D2DC"];')
    l.append(f'    L4 [label="Composant\\ncible", shape=circle, style=filled, fillcolor="#FDECE8", color="{CORAIL}", penwidth=3, fontsize=8, width=0.8, fixedsize=true];')
    l.append('    L5 [label="Cibles : € valeur économique,\\nEnv environnement, Déf défaillance", shape=plaintext, fontsize=8];')
    l.append('    L0 -> L1 -> L2 -> L3 -> L4 -> L5 [style=invis];')
    l.append("  }")
    return "\n".join(l)


# --------------------------------------------------------------------------- visualiseur HTML
VISU = r"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cartographie de démontage</title>
<style>
:root { --marine:#1F3A5F; --sarcelle:#1A8C8C; --corail:#E8735A; --fond:#F4F7F9; --carte:#FFFFFF; --ligne:#D5DDE5; --texte:#1B2633; --doux:#5B6B7C; }
* { box-sizing:border-box; }
html, body { margin:0; height:100%; }
body { font-family: Calibri, "Segoe UI", Arial, sans-serif; color:var(--texte); background:var(--fond); display:flex; flex-direction:column; font-size:15px; }
header { background:var(--marine); color:#fff; padding:12px 20px; display:flex; flex-wrap:wrap; align-items:center; gap:10px 24px; }
header h1 { font-family: Cambria, Georgia, serif; font-size:20px; margin:0; font-weight:700; }
header .src { font-size:12px; opacity:.8; }
nav { display:flex; flex-wrap:wrap; gap:6px; margin-left:auto; }
nav button { font:inherit; font-size:14px; border:1px solid rgba(255,255,255,.35); background:transparent; color:#fff; padding:6px 14px; border-radius:18px; cursor:pointer; }
nav button.actif { background:#fff; color:var(--marine); font-weight:700; }
main { flex:1; display:flex; min-height:0; }
.vue { display:none; flex:1; min-height:0; }
.vue.actif { display:flex; }
.panneau { width:330px; flex-shrink:0; overflow:auto; padding:16px; background:var(--carte); border-right:1px solid var(--ligne); }
.panneau h2 { font-size:15px; color:var(--marine); margin:18px 0 8px; }
.panneau h2:first-child { margin-top:0; }
.kpi { display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:8px; }
.kpi div { background:var(--fond); border-radius:8px; padding:8px 10px; }
.kpi b { display:block; font-size:24px; color:var(--sarcelle); font-family:Cambria, Georgia, serif; }
.kpi span { font-size:12px; color:var(--doux); }
.cibles { list-style:none; padding:0; margin:0; }
.cibles li { display:flex; justify-content:space-between; padding:6px 8px; border-radius:6px; cursor:pointer; }
.cibles li:hover { background:#FDECE8; }
.cibles li b { color:var(--corail); }
.leg { display:grid; grid-template-columns:auto 1fr; gap:6px 10px; align-items:center; font-size:13px; }
.sw { width:34px; height:18px; border:1px solid #555; }
.sw.main { background:#7FD1A0; border-radius:8px; } .sw.simple { background:#FDB56B; } .sw.multi { background:#EE8DB6; clip-path:polygon(20% 0,80% 0,100% 50%,80% 100%,20% 100%,0 50%); border:none; }
.sw.cible { width:20px; height:20px; border-radius:50%; background:#FDECE8; border:3px solid var(--corail); }
.sw.et { width:20px; height:20px; border-radius:50%; background:var(--sarcelle); border:none; color:#fff; font-size:12px; text-align:center; line-height:20px; }
.note { font-size:12px; color:var(--doux); line-height:1.4; }
.scene { flex:1; display:flex; flex-direction:column; min-width:0; min-height:0; }
.outils { display:flex; gap:6px; padding:8px 12px; background:var(--carte); border-bottom:1px solid var(--ligne); align-items:center; flex-wrap:wrap; }
.outils button { font:inherit; font-size:13px; border:1px solid var(--ligne); background:#fff; padding:5px 11px; border-radius:6px; cursor:pointer; color:var(--marine); }
.outils button:hover { border-color:var(--sarcelle); }
.outils .aide { font-size:12px; color:var(--doux); margin-left:auto; }
.toile { flex:1; min-height:0; overflow:auto; cursor:grab; background:#fff; position:relative; }
.toile.prise { cursor:grabbing; }
.toile .svgbox { transform-origin:0 0; display:inline-block; padding:16px; }
.toile svg { display:block; }
.duo { flex:1; display:grid; grid-template-columns:1fr 1fr; min-height:0; }
.duo .scene + .scene { border-left:2px solid var(--ligne); }
.duo h3 { margin:0; padding:8px 12px; font-size:15px; color:var(--marine); background:var(--carte); border-bottom:1px solid var(--ligne); }
.page { flex:1; overflow:auto; padding:24px; }
.page .bloc { background:var(--carte); border-radius:10px; padding:18px 20px; margin-bottom:18px; max-width:1100px; }
table { border-collapse:collapse; width:100%; font-size:14px; }
th { background:var(--marine); color:#fff; text-align:left; padding:8px 10px; font-weight:600; }
td { padding:7px 10px; border-bottom:1px solid var(--ligne); vertical-align:top; }
tr.cible td:first-child { border-left:4px solid var(--corail); }
td.num { text-align:center; }
.gain { color:#2E9E5B; font-weight:700; } .perte { color:var(--corail); font-weight:700; }
.pill { display:inline-block; font-size:11px; padding:1px 7px; border-radius:9px; background:#FDECE8; color:var(--corail); margin-left:4px; }
.alerte { background:#FFF4D6; border-radius:8px; padding:10px 14px; font-size:13px; margin-bottom:12px; }
.dl a { display:inline-block; margin:3px 6px 3px 0; padding:5px 10px; border:1px solid var(--ligne); border-radius:6px; text-decoration:none; color:var(--marine); font-size:13px; background:#fff; }
.dl a:hover { border-color:var(--sarcelle); }
.surligne { animation: flash 1.6s ease 2; }
@keyframes flash { 50% { filter: drop-shadow(0 0 8px #E8735A); } }
@media (max-width: 900px) { .vue.actif { flex-direction:column; } .vue .scene { min-height:70vh; } .panneau { width:auto; border-right:none; border-bottom:1px solid var(--ligne); max-height:40vh; } .duo { grid-template-columns:1fr; } }
</style>
</head>
<body>
<header>
  <div><h1>Cartographie de démontage</h1><div class="src">Source : __SOURCE__  |  Association PPC, GT1  |  CC BY-SA 4.0</div></div>
  <nav id="nav"></nav>
</header>
<main id="main"></main>
<script type="application/json" id="donnees">__DATA__</script>
__MERMAID__
<script>
const D = JSON.parse(document.getElementById("donnees").textContent);
const nav = document.getElementById("nav"), main = document.getElementById("main");
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const vues = [];

function legende() {
  return `<h2>Légende</h2><div class="leg">
    <span class="sw main"></span><span>Main, sans outil</span>
    <span class="sw simple"></span><span>Outil simple, un seul geste</span>
    <span class="sw multi"></span><span>Outil multi-mouvements</span>
    <span class="sw cible"></span><span>Composant cible</span>
    <span class="sw et">&amp;</span><span>Relation ET entre branches</span></div>
    <p class="note">Teinte claire à foncée : effort faible, modéré, élevé.<br>Pénalités : M manipulation, V visibilité réduite, O outil spécifique, N fixation non réutilisable.<br>Cibles : € valeur économique, Env environnement, Déf défaillance.<br>Branches indépendantes : à faire dans l'ordre voulu ; E1, E2 sont des repères, pas un ordre imposé.</p>`;
}

function scene(sc, compact) {
  const el = document.createElement("div"); el.className = "scene";
  el.innerHTML = `<div class="outils">
      <button data-a="ajuster">Ajuster à l'écran</button><button data-a="largeur">Pleine largeur</button>
      <button data-a="moins">−</button><button data-a="plus">+</button><button data-a="100">100 %</button>
      ${compact ? "" : '<span class="aide">Glisser pour se déplacer, Ctrl + molette pour zoomer</span>'}</div>
    <div class="toile"><div class="svgbox"></div></div>`;
  const toile = el.querySelector(".toile"), box = el.querySelector(".svgbox");
  if (sc.svg) box.innerHTML = sc.svg;
  else { box.innerHTML = `<pre class="mermaid">${esc(sc.mermaid)}</pre>`; }
  let z = 1, W = 0, H = 0;
  const mesure = () => { const s = box.querySelector("svg"); if (!s) return false;
    const vb = s.viewBox && s.viewBox.baseVal; W = vb && vb.width ? vb.width : s.getBoundingClientRect().width; H = vb && vb.height ? vb.height : s.getBoundingClientRect().height;
    s.removeAttribute("width"); s.removeAttribute("height"); s.style.maxWidth = "none"; return true; };
  const appliquer = () => { const s = box.querySelector("svg"); if (!s) return; s.style.width = (W * z) + "px"; s.style.height = (H * z) + "px"; };
  const ajuster = (mode) => { if (!W && !mesure()) return; const cw = toile.clientWidth - 40, ch = toile.clientHeight - 40;
    z = mode === "largeur" ? cw / W : Math.min(cw / W, ch / H); z = Math.max(0.15, Math.min(z, 2.5)); appliquer(); toile.scrollTo(0, 0); };
  el.querySelector(".outils").addEventListener("click", e => { const a = e.target.dataset.a; if (!a) return;
    if (a === "ajuster" || a === "largeur") ajuster(a); else { z = a === "100" ? 1 : Math.max(0.15, Math.min(4, z * (a === "plus" ? 1.25 : 0.8))); appliquer(); } });
  toile.addEventListener("wheel", e => { if (!e.ctrlKey) return; e.preventDefault(); z = Math.max(0.15, Math.min(4, z * (e.deltaY < 0 ? 1.1 : 0.9))); appliquer(); }, { passive:false });
  let px, py, sx, sy, glisse = false;
  toile.addEventListener("pointerdown", e => { glisse = true; px = e.clientX; py = e.clientY; sx = toile.scrollLeft; sy = toile.scrollTop; toile.classList.add("prise"); });
  window.addEventListener("pointermove", e => { if (!glisse) return; toile.scrollLeft = sx - (e.clientX - px); toile.scrollTop = sy - (e.clientY - py); });
  window.addEventListener("pointerup", () => { glisse = false; toile.classList.remove("prise"); });
  el.surligner = (id) => { const g = box.querySelector(`g.node[id$="${id}"], g#${id}`) || [...box.querySelectorAll("g.node")].find(n => (n.querySelector("title")||{}).textContent === id);
    if (!g) return; if (z < 0.9) { z = 1; appliquer(); } const r = g.getBoundingClientRect(), t = toile.getBoundingClientRect();
    toile.scrollBy({ left: r.left - t.left - t.width / 2 + r.width / 2, top: r.top - t.top - t.height / 2 + r.height / 2, behavior:"smooth" });
    g.classList.remove("surligne"); void g.getBBox(); g.classList.add("surligne"); };
  // Mermaid ne sait pas mesurer le texte d'un bloc masqué : la carte est tracée quand son onglet s'affiche.
  el.ajuster = async () => { const pre = box.querySelector("pre.mermaid:not([data-processed])");
    if (pre && window.mermaid) await mermaid.run({ nodes: [pre] }); ajuster("ajuster"); };
  return el;
}

function vueScenario(sc) {
  const v = document.createElement("div"); v.className = "vue";
  const p = document.createElement("aside"); p.className = "panneau";
  const cibles = sc.composants.filter(c => c.cible);
  const maxc = cibles.length ? Math.max(...cibles.map(c => c.etapes)) : 0;
  p.innerHTML = `<h2>Scénario ${esc(sc.nom)}</h2>
    <div class="kpi"><div><b>${sc.etapes.length}</b><span>étapes au total</span></div><div><b>${maxc}</b><span>étapes vers la cible la plus profonde</span></div></div>
    <h2>Composants cibles</h2><ul class="cibles">${cibles.map(c => `<li data-n="${c.noeud}">${esc(c.ref)} ${esc(c.nom)} <b>${c.etapes} ét.</b></li>`).join("") || '<li>Aucun</li>'}</ul>
    <p class="note">Cliquer sur un composant pour le situer sur la carte.</p>${legende()}`;
  const s = scene(sc);
  p.querySelector(".cibles").addEventListener("click", e => { const li = e.target.closest("li"); if (li && li.dataset.n) s.surligner(li.dataset.n); });
  v.append(p, s); v.surAffiche = () => s.ajuster();
  return v;
}

function vueDuo() {
  const v = document.createElement("div"); v.className = "vue";
  const duo = document.createElement("div"); duo.className = "duo"; const sc = [];
  D.scenarios.slice(0, 2).forEach(x => { const w = document.createElement("div"); w.className = "scene";
    w.innerHTML = `<h3>${esc(x.nom)}</h3>`; const s = scene(x, true); w.append(s); s.style.flex = "1"; duo.append(w); sc.push(s); });
  v.append(duo); v.surAffiche = () => sc.forEach(s => s.ajuster());
  return v;
}

function vueTableau() {
  const v = document.createElement("div"); v.className = "vue";
  const noms = D.scenarios.map(s => s.nom);
  const delta = (a, b) => (a === "" || b === "" || a === b) ? "" : (b < a ? `<span class="gain">${b - a}</span>` : `<span class="perte">+${b - a}</span>`);
  let h = `<div class="page">`;
  if (D.alertes.length) h += `<div class="alerte"><b>Points à vérifier dans le classeur</b><br>${D.alertes.map(esc).join("<br>")}</div>`;
  h += `<div class="bloc"><h2 style="margin-top:0;color:var(--marine)">Étapes pour atteindre chaque composant</h2><table><tr><th>Réf.</th><th>Composant</th>${noms.map(n => `<th class="num">${esc(n)}</th>`).join("")}${noms.length > 1 ? "<th class='num'>Écart</th>" : ""}</tr>`;
  D.tableau.forEach(r => { h += `<tr class="${r.cible ? "cible" : ""}"><td>${esc(r.ref)}</td><td>${esc(r.nom)}${r.cible ? '<span class="pill">cible</span>' : ""}</td>${r.valeurs.map(x => `<td class="num">${x}</td>`).join("")}${noms.length > 1 ? `<td class="num">${delta(r.valeurs[0], r.valeurs[noms.length - 1])}</td>` : ""}</tr>`; });
  h += `</table></div>`;
  D.scenarios.forEach(sc => {
    h += `<div class="bloc"><h2 style="margin-top:0;color:var(--marine)">Séquence de démontage : ${esc(sc.nom)}</h2><table><tr><th>N°</th><th>Action</th><th>Libère</th><th>Après</th><th>Mode</th><th>Effort</th><th>Fixation</th><th>Pénalités</th></tr>`;
    sc.etapes.forEach(e => { h += `<tr><td>${esc(e.id)}</td><td>${esc(e.action)}</td><td>${esc(e.libere)}</td><td>${esc(e.prereq)}</td><td>${esc(e.mode)}${e.outil ? " (" + esc(e.outil) + ")" : ""}</td><td>${esc(e.effort)}</td><td>${esc(e.fixation)}</td><td>${esc(e.penalites)}</td></tr>`; });
    h += `</table></div>`;
  });
  h += `<div class="bloc dl"><h2 style="margin-top:0;color:var(--marine)">Fichiers générés</h2>${D.fichiers.map(f => `<a href="${encodeURI(f)}" download>${esc(f)}</a>`).join("")}
    <p class="note">.mmd : carte Mermaid, à coller dans draw.io (Organiser, Insérer, Avancé, Mermaid) ou sur mermaid.live. .dot, .svg, .png : carte Graphviz. .csv : tableau ci-dessus pour un tableur.</p></div></div>`;
  v.innerHTML = h; v.surAffiche = () => {};
  return v;
}

D.scenarios.forEach(sc => vues.push(["Carte " + sc.nom, vueScenario(sc)]));
if (D.scenarios.length > 1) vues.push(["Comparer", vueDuo()]);
vues.push(["Tableaux", vueTableau()]);
const afficher = (i) => { vues.forEach(([_, v], k) => { v.classList.toggle("actif", k === i); nav.children[k].classList.toggle("actif", k === i); });
  requestAnimationFrame(() => vues[i][1].surAffiche()); };
vues.forEach(([t, v], i) => { const b = document.createElement("button"); b.textContent = t; b.onclick = () => afficher(i); nav.append(b); main.append(v); });
const demarrer = () => afficher(0);
if (window.mermaid) mermaid.initialize({ startOnLoad:false, securityLevel:"loose", flowchart:{ htmlLabels:true } });
demarrer();
window.addEventListener("resize", () => { const i = vues.findIndex(([_, v]) => v.classList.contains("actif")); if (i >= 0) vues[i][1].surAffiche(); });
</script>
</body>
</html>
"""


def svg_en_ligne(dot_txt, graphviz):
    if not graphviz:
        return None
    r = subprocess.run([graphviz, "-Tsvg"], input=dot_txt.encode("utf-8"), capture_output=True)
    if r.returncode != 0:
        return None
    s = r.stdout.decode("utf-8")
    return s[s.find("<svg"):]


def ecrire_visualiseur(out, source, scenarios, tableau, alertes, fichiers, graphviz):
    import json
    data = {"scenarios": scenarios, "tableau": tableau, "alertes": alertes, "fichiers": fichiers}
    mermaid = ""
    if not all(s["svg"] for s in scenarios):
        mermaid = '<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>'
    html = (VISU.replace("__SOURCE__", source.replace("<", "&lt;"))
            .replace("__MERMAID__", mermaid)
            .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    (out / "visualiseur.html").write_text(html, encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Génère la cartographie de démontage depuis le classeur PPC-GT1.")
    ap.add_argument("classeur")
    ap.add_argument("-o", "--sortie", default="cartes")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = ap.parse_args(argv)
    wb = load_workbook(a.classeur, data_only=True)
    comps = lire_composants(wb)
    scen = lire_etapes(wb)
    out = Path(a.sortie)
    out.mkdir(parents=True, exist_ok=True)
    graphviz = shutil.which("dot")
    resultats, alertes, visu, fichiers = OrderedDict(), [], [], []
    for s, etapes in scen.items():
        al = verifier(etapes, comps, s)
        alertes += al
        if any("boucle" in x for x in al):
            continue
        nb = etapes_par_composant(etapes)
        resultats[s] = nb
        base = re.sub(r"[^a-z0-9-]+", "_", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()).strip("_")
        (out / f"carte_{base}.mmd").write_text(to_mermaid(s, etapes, comps, nb), encoding="utf-8")
        dot = out / f"carte_{base}.dot"
        dot.write_text(to_dot(s, etapes, comps, nb), encoding="utf-8")
        fichiers += [f"carte_{base}.mmd", f"carte_{base}.dot"]
        if graphviz:
            for fmt in ("svg", "png"):
                subprocess.run([graphviz, f"-T{fmt}", "-Gdpi=110", str(dot), "-o", str(out / f"carte_{base}.{fmt}")], check=False)
                fichiers.append(f"carte_{base}.{fmt}")
            svgf = out / f"carte_{base}.svg"
            if svgf.exists():  # s'adapte à la fenêtre au lieu de s'afficher en taille réelle
                txt = svgf.read_text(encoding="utf-8")
                txt = re.sub(r'<svg width="[^"]*" height="[^"]*"', '<svg width="100%" height="100%" preserveAspectRatio="xMidYMin meet"', txt, count=1)
                svgf.write_text(txt, encoding="utf-8")
        noeud = {c: f"C_{e['id']}" for e in etapes.values() for c in e["libere"]}
        visu.append({
            "nom": s, "svg": svg_en_ligne(to_dot(s, etapes, comps, nb, legende=False), graphviz),
            "mermaid": to_mermaid(s, etapes, comps, nb),
            "composants": [{"ref": r, "nom": comps[r]["nom"] if r in comps else "?", "cible": bool(comps.get(r, {}).get("cible")),
                            "etapes": n, "noeud": noeud.get(r, "")} for r, n in sorted(nb.items(), key=lambda x: -x[1])],
            "etapes": [{"id": e["id"], "action": norm(e["action"]),
                        "libere": ", ".join(f"{c} {comps.get(c, {}).get('nom', '')}".strip() for c in e["libere"]),
                        "prereq": ", ".join(e["prereq"]), "mode": e["mode"], "outil": norm(e["outil"]), "effort": e["effort"],
                        "fixation": " ".join(x for x in (norm(e["fixation"]), f"x{e['nb']}" if e["nb"] not in (None, "", 1) else "") if x),
                        "penalites": " ".join(e["penalites"])} for e in etapes.values()],
        })
    noms = list(resultats)
    lignes = []
    for ref, c in comps.items():
        vals = [resultats[s].get(ref, "") for s in noms]
        if any(v != "" for v in vals):
            lignes.append([ref, c["nom"], "Oui" if c["cible"] else "Non"] + vals)
    lignes.sort(key=lambda x: (x[2] != "Oui", int(x[0]) if str(x[0]).isdigit() else 0))
    with open(out / "etapes_par_composant.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Réf.", "Composant", "Cible"] + [f"Étapes ({s})" for s in noms])
        w.writerows(lignes)
    md = ["| Réf. | Composant | Cible | " + " | ".join(noms) + " |", "|---|---|---|" + "---|" * len(noms)]
    md += ["| " + " | ".join(str(x) for x in l) + " |" for l in lignes]
    (out / "etapes_par_composant.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    fichiers += ["etapes_par_composant.csv", "etapes_par_composant.md"]
    tableau = [{"ref": l[0], "nom": l[1], "cible": l[2] == "Oui", "valeurs": l[3:]} for l in lignes]
    ecrire_visualiseur(out, Path(a.classeur).name, visu, tableau, alertes, fichiers, graphviz)
    resume = {
        "version_outil": __version__,
        "scenarios": noms,
        "nb_etapes": {s: len(scen[s]) for s in noms},
        "par_scenario": {s: {"nb_etapes": len(scen[s]),
                             "effort_eleve": sum(e["effort"] == "Élevé" for e in scen[s].values()),
                             "avec_outil": sum(e["mode"] != "Main" for e in scen[s].values()),
                             "penalites": sum(len(e["penalites"]) for e in scen[s].values()),
                             "outils": sorted({norm(e["outil"]) for e in scen[s].values() if norm(e["outil"])})}
                         for s in noms},
        "composants": [{"ref": r, "nom": c["nom"], "cible": c["cible"], "motifs": c["motifs"],
                        "notes": c["notes"], "score": sum(c["notes"]),
                        "etapes": {s: resultats[s].get(r) for s in noms}} for r, c in comps.items()],
        "cibles": [r for r, c in comps.items() if c["cible"]],
        "alertes": alertes,
    }
    (out / "resume.json").write_text(json.dumps(resume, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))
    for x in alertes:
        print("ALERTE", x)
    print(f"\nFichiers écrits dans {out.resolve()}. Ouvrir visualiseur.html dans un navigateur." + ("" if graphviz else " (installer Graphviz pour obtenir les rendus SVG et PNG)"))


if __name__ == "__main__":
    sys.exit(main())
