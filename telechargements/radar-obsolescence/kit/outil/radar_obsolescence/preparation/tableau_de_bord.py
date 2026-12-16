"""Tableau de bord de la nomenclature préparée : une page HTML autonome, lisible dans un navigateur,
qui montre par type de données ce qui a été lu, ce que l'outil a ajouté, ce que cela donne pour
l'inventaire du cycle de vie (ACV) et pour le radar d'obsolescence.

Aussi : un résumé Markdown des mêmes chiffres (affiché tel quel dans le résumé d'une exécution GitHub).
Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from ..classeur import LIBELLES
from ..nomenclature import oui

UTILES = {
    "E": ["designation", "quantite", "fabricant", "reference_fabricant", "statut_cycle_vie", "nb_sources",
          "fonction_critique", "piece_usure", "categorie_acv", "masse_unitaire_g", "composition",
          "categorie_inventaire", "zone_provenance"],
    "M": ["designation", "quantite", "reference_fabricant", "piece_specifique", "nb_sources", "piece_usure",
          "fonction_critique", "categorie_acv", "masse_unitaire_g", "composition", "categorie_inventaire",
          "zone_provenance"],
    "L": ["designation", "paquet", "paquet_version", "ecosysteme", "logiciel_produit", "logiciel_version", "depot",
          "dependance_cloud", "fonction_critique"],
}
NOMS_DOMAINE = {"M": "Mécanique (MCAD)", "E": "Électronique (ECAD)", "L": "Logiciel (SBOM)"}
VUES = {
    "Identification": ["id", "designation", "domaine", "quantite", "fabricant", "reference_fabricant", "fournisseur"],
    "Radar": ["id", "designation", "domaine", "statut_cycle_vie", "nb_sources", "piece_specifique", "piece_usure",
              "fonction_critique", "logiciel_produit", "logiciel_version", "ecosysteme", "paquet", "paquet_version",
              "depot", "dependance_cloud"],
    "ACV": ["id", "designation", "domaine", "quantite", "categorie_acv", "masse_unitaire_g", "confiance_masse",
            "composition", "categorie_inventaire", "unite_flux", "zone_provenance"],
}


def _origine(l: dict, champ: str) -> str:
    if l.get(champ) in (None, ""):
        return "vide"
    conf = l.get("_trace", {}).get(champ, ("", "fichier"))[1]
    return {"fichier": "fichier", "A": "trouve", "B": "trouve", "C": "estime"}.get(conf, "fichier")


def _nombre(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def donnees(prep, res=None, liens: dict | None = None) -> dict:
    lignes = prep.lignes
    # ------------------------------------------------ enrichissement : avant / après par domaine et par champ
    par_dom = {}
    ajouts = defaultdict(Counter)  # champ -> (origine, source) -> nombre
    for l in lignes:
        dom = str(l.get("domaine", "")).upper()[:1]
        if dom not in UTILES:
            continue
        d = par_dom.setdefault(dom, Counter())
        for champ in UTILES[dom]:
            d[_origine(l, champ)] += 1
        for champ, (source, conf) in l.get("_trace", {}).items():
            if conf in ("A", "B", "C") and champ in LIBELLES and champ not in ("id", "domaine", "confiance_masse",
                                                                              "source_masse", "unite_flux"):
                ajouts[champ][("estime" if conf == "C" else "trouve", _source_courte(source))] += 1
    tableau_ajouts = []
    for champ, c in ajouts.items():
        for (orig, source), n in c.items():
            tableau_ajouts.append({"champ": LIBELLES[champ].replace("\n", " "), "origine": orig, "source": source, "n": n})
    tableau_ajouts.sort(key=lambda x: (-x["n"], x["champ"]))

    # ------------------------------------------------ cycle de vie (ACV)
    acv_cat = defaultdict(lambda: {"fichier": 0.0, "trouve": 0.0, "estime": 0.0, "lignes": 0, "sans_masse": 0})
    contributeurs, sans_masse = [], []
    for l in lignes:
        dom = str(l.get("domaine", "")).upper()[:1]
        if dom not in ("M", "E") or oui(l.get("monte")) is False:
            continue
        cat = l.get("categorie_acv") or "Non classé"
        q = _nombre(l.get("quantite")) or 1
        m = _nombre(l.get("masse_unitaire_g"))
        e = acv_cat[cat]
        e["lignes"] += 1
        if m is None:
            e["sans_masse"] += 1
            sans_masse.append({"id": str(l.get("id", "")), "designation": str(l.get("designation", ""))})
            continue
        orig = _origine(l, "masse_unitaire_g")
        e[orig if orig != "vide" else "fichier"] += q * m
        contributeurs.append({"id": str(l.get("id", "")), "designation": str(l.get("designation", "")),
                              "categorie": cat, "masse": round(q * m, 3), "origine": orig,
                              "source": str(l.get("source_masse", "") or l.get("_trace", {}).get("masse_unitaire_g", ("",))[0])})
    contributeurs.sort(key=lambda x: -x["masse"])
    total = sum(v["fichier"] + v["trouve"] + v["estime"] for v in acv_cat.values())
    acv = {"categories": [{"categorie": k, **{kk: round(vv, 3) if isinstance(vv, float) else vv for kk, vv in v.items()}}
                          for k, v in sorted(acv_cat.items(), key=lambda kv: -(kv[1]["fichier"] + kv[1]["trouve"] + kv[1]["estime"]))],
           "total_g": round(total, 1),
           "part_sourcee": round(100 * sum(v["fichier"] + v["trouve"] for v in acv_cat.values()) / total) if total else 0,
           "contributeurs": contributeurs[:12], "sans_masse": sans_masse,
           "provenance_connue": sum(1 for l in lignes if l.get("zone_provenance")),
           "lignes_physiques": sum(v["lignes"] for v in acv_cat.values())}

    # ------------------------------------------------ radar
    radar = None
    max_par_id, statut_par_id = {}, {}
    if res is not None:
        from ..analyse import LIBELLES_DONNEES, synthese
        s = synthese(res)
        for c in res.constats:
            i = str(c.ligne.get("id", c.ligne.numero))
            max_par_id[i] = max(max_par_id.get(i, 0), c.criticite)
        for cv in res.cycles_vie:
            statut_par_id[cv["ligne"].split(" : ")[0]] = cv["statut"]
        statuts = Counter(cv["statut"] or "INCONNU" for cv in res.cycles_vie)
        radar = {
            "indice": s["indice"], "taux": s["taux_connaissance"], "par_domaine": s["connaissance_par_domaine"],
            "critiques": s["lignes_critiques"], "a_surveiller": s["lignes_a_surveiller"],
            "statuts": dict(statuts), "sources_statut": dict(Counter(cv["source"] or "aucune" for cv in res.cycles_vie)),
            "constats": [{"ligne": c.ligne.libelle, "domaine": c.ligne.domaine, "code": c.code, "intitule": c.intitule,
                          "crit": c.criticite, "niveau": c.niveau, "detail": c.detail, "preuve": c.preuve,
                          "auto": c.automatique}
                         for c in sorted(res.constats, key=lambda c: (-c.criticite, c.ligne.numero))[:40]],
            "echeances": sorted(res.echeances, key=lambda e: e["date"])[:30],
            "manquants": [{"donnee": LIBELLES_DONNEES.get(k, k), "n": n} for k, n in s["donnees_manquantes"].items()],
            "horizon": res.produit.horizon.isoformat(),
        }

    # ------------------------------------------------ nomenclature (table filtrable)
    colonnes = sorted({c for cols in VUES.values() for c in cols}, key=lambda c: list(LIBELLES).index(c) if c in LIBELLES else 99)
    table = []
    for l in lignes:
        i = str(l.get("id", ""))
        table.append({"monte": oui(l.get("monte")) is not False,
                      "radar": max_par_id.get(i), "statut_radar": statut_par_id.get(i, ""),
                      "v": {c: [str(l.get(c, "") if l.get(c) is not None else ""), _origine(l, c),
                                l.get("_trace", {}).get(c, ("",))[0]] for c in colonnes}})

    return {
        "produit": prep.produit.get("nom") or "Produit", "genere": date.today().isoformat(),
        "fichiers": [{"fichier": i.fichier, "format": i.format, "domaine": i.domaine, "lignes": len(i.lignes),
                      "colonnes": i.colonnes, "notes": i.notes} for i in prep.imports],
        "par_domaine": {k: dict(v) for k, v in par_dom.items()}, "noms_domaine": NOMS_DOMAINE,
        "ajouts": tableau_ajouts, "acv": acv, "radar": radar,
        "libelles": {c: LIBELLES[c].replace("\n", " ") for c in colonnes}, "vues": VUES, "table": table,
        "questions": prep.questions, "journal": prep.journal, "liens": liens or {},
        "nb_lignes": len(lignes),
    }


def _source_courte(source: str) -> str:
    s = str(source)
    for motif, court in (("masse de la CAO", "CAO mécanique"), ("table PPC des masses", "masse par boîtier"),
                         ("profil", "profil de composant"), ("matière", "matière"), ("endoflife", "endoflife.date"),
                         ("purl", "identifiant de paquet (purl)"), ("normalisée", "pièce normalisée"),
                         ("moule", "pièce dédiée"), ("valeur et empreinte", "valeur et empreinte"),
                         ("Mouser", "Mouser"), ("DigiKey", "DigiKey"), ("Farnell", "Farnell"), ("Nexar", "Nexar"),
                         ("version de la SBOM", "SBOM"), ("format reconnu", "format du fichier"),
                         ("pays d'origine", "pays d'origine"), ("domaine mécanique", "domaine mécanique")):
        if motif.lower() in s.lower():
            return court
    return s[:40]


# ------------------------------------------------------------------ Markdown (résumé GitHub)

def resume_markdown(prep, res=None) -> str:
    d = donnees(prep, res)
    o = [f"# Nomenclature préparée : {d['produit']}", ""]
    o += ["## Fichiers lus", "", "| Fichier | Format reconnu | Lignes |", "|---|---|---|"]
    o += [f"| {f['fichier']} | {f['format']} | {f['lignes']} |" for f in d["fichiers"]]
    o += ["", "## Enrichissement de la BOM", "",
          "Données utiles par domaine : ce que donnaient les fichiers, ce que l'outil a trouvé ou déduit, ce qu'il a estimé, ce qui manque.", "",
          "| Domaine | Fourni par le fichier | Trouvé ou déduit | Estimé, à vérifier | Manquant |", "|---|---|---|---|---|"]
    for dom, c in d["par_domaine"].items():
        tot = sum(c.values()) or 1
        pct = lambda k: f"{round(100 * c.get(k, 0) / tot)} %"
        o.append(f"| {NOMS_DOMAINE.get(dom, dom)} | {pct('fichier')} | {pct('trouve')} | {pct('estime')} | {pct('vide')} |")
    o += ["", "| Donnée ajoutée | Origine | Source | Lignes |", "|---|---|---|---|"]
    o += [f"| {a['champ']} | {'estimée' if a['origine'] == 'estime' else 'trouvée'} | {a['source']} | {a['n']} |"
          for a in d["ajouts"][:15]]
    a = d["acv"]
    o += ["", "## Préparation de l'ACV", "",
          f"Masse totale estimée du produit : **{a['total_g']:.0f} g**, dont **{a['part_sourcee']} %** avec une source "
          f"(fichier, CAO) et le reste estimé. {len(a['sans_masse'])} ligne(s) sans masse.", "",
          "| Catégorie | Masse (g) | dont estimée | Lignes |", "|---|---|---|---|"]
    for c in a["categories"]:
        m = c["fichier"] + c["trouve"] + c["estime"]
        o.append(f"| {c['categorie']} | {m:.1f} | {c['estime']:.1f} | {c['lignes']} |")
    if d["radar"]:
        r = d["radar"]
        o += ["", "## Radar d'obsolescence", "",
              f"Indice de pérennité **{r['indice']}/100**, taux de connaissance **{r['taux']} %**, "
              f"{r['critiques']} ligne(s) critique(s), {r['a_surveiller']} à surveiller.", ""]
        if r["statuts"]:
            o += ["Statuts de cycle de vie des composants électroniques : "
                  + ", ".join(f"{k} {v}" for k, v in sorted(r["statuts"].items(), key=lambda kv: -kv[1])), ""]
        o += ["| Criticité | Ligne | Constat | Détail |", "|---|---|---|---|"]
        o += [f"| {c['crit']} | {c['ligne']} | {c['intitule']} | {c['detail']} |" for c in r["constats"][:12]]
    p1 = [q for q in d["questions"] if q["priorite"] == 1]
    if p1:
        o += ["", "## Questions prioritaires", ""]
        o += [f"- {q['repere'] + ' : ' if q['repere'] else ''}{q['question']}" for q in p1]
    o += ["", "Détail : télécharger l'artefact de cette exécution et ouvrir `tableau_de_bord.html`."]
    return "\n".join(o) + "\n"


# ------------------------------------------------------------------ HTML

def ecrire_tableau_de_bord(prep, chemin: str | Path, res=None, liens: dict | None = None) -> Path:
    js = json.dumps(donnees(prep, res, liens), ensure_ascii=False, default=str).replace("</", "<\\/")
    Path(chemin).write_text(GABARIT.replace("__DONNEES__", js), encoding="utf-8")
    return Path(chemin)


GABARIT = r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nomenclature préparée</title>
<style>
:root { --marine:#1F3A5F; --sarcelle:#1A8C8C; --corail:#E8735A; --ambre:#E9A93B; --vert:#4FAE7B; --fond:#F4F7F9;
  --carte:#fff; --ligne:#D5DDE5; --texte:#1B2633; --doux:#5B6B7C; --fichier:#1F3A5F; --trouve:#1A8C8C; --estime:#E9A93B; --vide:#D5DDE5; }
* { box-sizing:border-box; }
body { margin:0; font-family:"Segoe UI", system-ui, sans-serif; color:var(--texte); background:var(--fond); }
header { background:var(--marine); color:#fff; padding:16px 24px; display:flex; flex-wrap:wrap; gap:12px; align-items:center; justify-content:space-between; }
header h1 { margin:0; font-size:22px; font-family:Georgia, serif; }
header p { margin:2px 0 0; font-size:12px; opacity:.8; }
nav { display:flex; flex-wrap:wrap; gap:6px; }
nav button { border:1px solid rgba(255,255,255,.5); background:transparent; color:#fff; padding:7px 14px; border-radius:20px; cursor:pointer; font-size:13px; }
nav button.actif { background:#fff; color:var(--marine); font-weight:600; }
main { max-width:1200px; margin:0 auto; padding:20px; }
.vue { display:none; } .vue.actif { display:block; }
.bloc { background:var(--carte); border-radius:12px; padding:18px 20px; margin-bottom:16px; box-shadow:0 1px 3px rgba(0,0,0,.06); }
h2 { margin:0 0 6px; font-size:18px; color:var(--marine); font-family:Georgia, serif; }
.note { font-size:13px; color:var(--doux); line-height:1.45; margin:4px 0 10px; }
.grille { display:grid; gap:12px; grid-template-columns:repeat(auto-fit, minmax(170px, 1fr)); }
.kpi { background:var(--fond); border-radius:10px; padding:12px 14px; }
.kpi b { display:block; font-size:28px; font-family:Georgia, serif; color:var(--marine); }
.kpi span { font-size:12px; color:var(--doux); }
.flux { display:grid; grid-template-columns:1fr auto 1fr auto 1fr; gap:10px; align-items:stretch; }
.flux .col { display:flex; flex-direction:column; gap:8px; }
.flux .fleche { align-self:center; font-size:26px; color:var(--marine); }
.entree { border:1px solid var(--ligne); border-radius:10px; padding:10px 12px; background:#fff; }
.entree b { color:var(--marine); } .entree small { display:block; color:var(--doux); }
.etape { background:var(--sarcelle); color:#fff; border-radius:10px; padding:14px; height:100%; }
.etape b { display:block; font-size:15px; margin-bottom:6px; }
.etape li, .sortie li { font-size:13px; margin:3px 0; }
.sortie { background:var(--marine); color:#fff; border-radius:10px; padding:14px; height:100%; }
.sortie a { color:#fff; }
.barre { display:flex; height:26px; border-radius:6px; overflow:hidden; background:var(--vide); }
.barre div { height:100%; display:flex; align-items:center; justify-content:center; color:#fff; font-size:11px; white-space:nowrap; overflow:hidden; }
.ligne-barre { display:grid; grid-template-columns:200px 1fr 70px; gap:10px; align-items:center; margin:8px 0; font-size:13px; }
.legende { display:flex; flex-wrap:wrap; gap:14px; font-size:12px; color:var(--doux); margin:8px 0; }
.legende i { display:inline-block; width:12px; height:12px; border-radius:3px; margin-right:5px; vertical-align:-2px; }
table { border-collapse:collapse; width:100%; font-size:13px; }
th { background:var(--marine); color:#fff; text-align:left; padding:7px 8px; position:sticky; top:0; font-weight:600; }
td { border-bottom:1px solid var(--ligne); padding:6px 8px; vertical-align:top; }
td.fichier { background:#FFF8E7; } td.trouve { background:#DDF0EF; } td.estime { background:#FBEBCB; }
.defile { max-height:560px; overflow:auto; border:1px solid var(--ligne); border-radius:8px; }
.filtres { display:flex; flex-wrap:wrap; gap:8px; margin:8px 0 12px; align-items:center; }
.filtres button { border:1px solid var(--ligne); background:#fff; padding:6px 12px; border-radius:16px; cursor:pointer; font-size:12px; }
.filtres button.actif { background:var(--marine); color:#fff; border-color:var(--marine); }
.filtres input { padding:7px 10px; border:1px solid var(--ligne); border-radius:8px; min-width:220px; }
.puce { display:inline-block; padding:2px 8px; border-radius:10px; font-size:11px; font-weight:600; color:#fff; }
.p1 { background:var(--corail); } .p2 { background:var(--ambre); } .p3 { background:var(--doux); }
.n-CRITIQUE { background:var(--corail); } .n-A.SURVEILLER, .n-A_SURVEILLER { background:var(--ambre); } .n-FAIBLE { background:var(--vert); }
.statuts { display:flex; flex-wrap:wrap; gap:10px; }
.statuts div { border-radius:10px; padding:10px 14px; color:#fff; min-width:110px; }
.statuts b { display:block; font-size:24px; }
.vide-radar { padding:18px; border:1px dashed var(--ligne); border-radius:10px; color:var(--doux); }
footer { text-align:center; font-size:11px; color:var(--doux); padding:18px; }
@media (max-width:760px) { .flux { grid-template-columns:1fr; } .flux .fleche { transform:rotate(90deg); justify-self:center; }
  .ligne-barre { grid-template-columns:1fr; gap:4px; } }
</style></head>
<body>
<header><div><h1 id="titre"></h1><p id="sous-titre"></p></div><nav id="nav"></nav></header>
<main id="main"></main>
<footer>Association PPC (Pérennité Programmée Circulaire), GT1. Outil libre sous licence MIT ; contenus CC BY-SA 4.0. Valeurs estimées à vérifier avant toute décision.</footer>
<script>
const D = __DONNEES__;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const fmt = (n, d=1) => Number(n).toLocaleString("fr-FR", {maximumFractionDigits:d});
const COUL = {fichier:"var(--fichier)", trouve:"var(--trouve)", estime:"var(--estime)", vide:"var(--vide)"};
const NOM_ORIG = {fichier:"Fourni par le fichier", trouve:"Trouvé ou déduit", estime:"Estimé, à vérifier", vide:"Manquant"};
const VUES_NAV = [["ensemble","Vue d'ensemble"],["enrichissement","Enrichissement de la BOM"],["acv","Cycle de vie (ACV)"],
  ["radar","Radar d'obsolescence"],["nomenclature","Nomenclature"],["questions","Questions"]];
$("#titre").textContent = "Nomenclature préparée : " + D.produit;
$("#sous-titre").textContent = `${D.fichiers.length} fichier(s) lu(s), ${D.nb_lignes} lignes ; généré le ${D.genere.split("-").reverse().join("/")}`;
$("#nav").innerHTML = VUES_NAV.map(([id, t]) => `<button data-vue="${id}">${t}</button>`).join("");
$("#main").innerHTML = VUES_NAV.map(([id]) => `<section class="vue" id="vue-${id}"></section>`).join("");
function montrer(id) {
  document.querySelectorAll("nav button").forEach(b => b.classList.toggle("actif", b.dataset.vue === id));
  document.querySelectorAll(".vue").forEach(v => v.classList.toggle("actif", v.id === "vue-" + id));
  history.replaceState(null, "", "#" + id);
}
$("#nav").addEventListener("click", e => { if (e.target.dataset.vue) montrer(e.target.dataset.vue); });
const legende = () => `<div class="legende">${Object.keys(NOM_ORIG).map(k => `<span><i style="background:${COUL[k]}"></i>${NOM_ORIG[k]}</span>`).join("")}</div>`;
function barre(c) {
  const tot = Object.values(c).reduce((a, b) => a + b, 0) || 1;
  return `<div class="barre">${["fichier","trouve","estime","vide"].map(k => {
    const p = 100 * (c[k] || 0) / tot; return p ? `<div style="width:${p}%;background:${COUL[k]};${k==="vide"?"color:var(--doux)":""}" title="${NOM_ORIG[k]} : ${Math.round(p)} %">${p >= 8 ? Math.round(p) + " %" : ""}</div>` : ""; }).join("")}</div>`;
}

// ------------------------------------------------------------ Vue d'ensemble
(function () {
  const tot = {fichier:0, trouve:0, estime:0, vide:0};
  Object.values(D.par_domaine).forEach(c => Object.keys(tot).forEach(k => tot[k] += c[k] || 0));
  const somme = Object.values(tot).reduce((a, b) => a + b, 0) || 1;
  const avant = Math.round(100 * tot.fichier / somme), apres = Math.round(100 * (somme - tot.vide) / somme);
  const ent = D.fichiers.map(f => `<div class="entree"><b>${esc(D.noms_domaine[f.domaine] || f.domaine)}</b><small>${esc(f.fichier)}</small><small>${esc(f.format)} : ${f.lignes} lignes</small></div>`).join("");
  const r = D.radar;
  const liens = Object.entries(D.liens).map(([t, h]) => `<li><a href="${esc(h)}">${esc(t)}</a></li>`).join("");
  $("#vue-ensemble").innerHTML = `
  <div class="bloc"><h2>Trois fichiers déposés, une nomenclature commune</h2>
    <p class="note">Les exports de CAO mécanique, de CAO électronique et la SBOM logicielle sont reconnus, fusionnés et enrichis. Chaque valeur ajoutée garde sa source.</p>
    <div class="flux"><div class="col">${ent}</div><div class="fleche">➜</div>
      <div class="etape"><b>Préparation automatique</b><ul><li>formats reconnus, lignes fusionnées</li><li>profils, matières, masses par boîtier</li><li>logiciels reconnus (endoflife.date, paquets)</li><li>${D.journal.length ? esc(D.journal[D.journal.length - 1]) : "distributeurs : option --en-ligne"}</li></ul></div>
      <div class="fleche">➜</div>
      <div class="sortie"><b>Résultats</b><ul><li>nomenclature commune (classeur du kit)</li><li>données prêtes pour l'ACV</li><li>${r ? "radar d'obsolescence calculé" : "radar à lancer sur le classeur"}</li><li>${D.questions.length} questions classées</li>${liens}</ul></div></div></div>
  <div class="bloc"><h2>Ce que l'enrichissement apporte</h2>
    <p class="note">Part des données utiles au radar et à l'ACV qui sont connues, avant et après la préparation.</p>
    <div class="grille">
      <div class="kpi"><b>${avant} %</b><span>connues dans les fichiers déposés</span></div>
      <div class="kpi"><b style="color:var(--sarcelle)">${apres} %</b><span>connues après préparation (dont estimées)</span></div>
      <div class="kpi"><b>${fmt(D.acv.total_g, 0)} g</b><span>masse totale pour l'ACV, ${D.acv.part_sourcee} % sourcée</span></div>
      ${r ? `<div class="kpi"><b style="color:var(--marine)">${r.indice}</b><span>indice de pérennité sur 100 (données du radar connues : ${r.taux} %)</span></div>` : ""}
      <div class="kpi"><b style="color:var(--corail)">${D.questions.filter(q => q.priorite === 1).length}</b><span>questions prioritaires à poser</span></div>
    </div>
    ${legende()}
    ${Object.entries(D.par_domaine).map(([d, c]) => `<div class="ligne-barre"><span>${esc(D.noms_domaine[d] || d)}</span>${barre(c)}<span></span></div>`).join("")}
  </div>`;
})();

// ------------------------------------------------------------ Enrichissement
$("#vue-enrichissement").innerHTML = `
  <div class="bloc"><h2>Avant et après, par domaine</h2>
    <p class="note">Chaque barre compte les données utiles de toutes les lignes du domaine.</p>${legende()}
    ${Object.entries(D.par_domaine).map(([d, c]) => `<div class="ligne-barre"><span>${esc(D.noms_domaine[d] || d)}</span>${barre(c)}<span>${Object.values(c).reduce((a,b)=>a+b,0)} données</span></div>`).join("")}</div>
  <div class="bloc"><h2>Ce que l'outil a ajouté, et d'où cela vient</h2>
    <div class="defile"><table><tr><th>Donnée</th><th>Origine</th><th>Source</th><th>Lignes</th></tr>
    ${D.ajouts.map(a => `<tr><td>${esc(a.champ)}</td><td class="${a.origine}">${NOM_ORIG[a.origine]}</td><td>${esc(a.source)}</td><td>${a.n}</td></tr>`).join("")}</table></div></div>
  <div class="bloc"><h2>Fichiers lus et colonnes reconnues</h2>
    ${D.fichiers.map(f => `<p><b>${esc(f.fichier)}</b> : ${esc(f.format)}, ${f.lines || f.lignes} lignes. ${Object.entries(f.colonnes).map(([h, c]) => `<code>${esc(h)}</code> → ${esc(c)}`).join(" ; ")}${f.notes.length ? "<br><span class='note'>" + esc(f.notes.join(" ; ")) + "</span>" : ""}</p>`).join("")}</div>`;

// ------------------------------------------------------------ ACV
(function () {
  const a = D.acv;
  const maxi = Math.max(...a.categories.map(c => c.fichier + c.trouve + c.estime), 1);
  const ligne = c => { const m = c.fichier + c.trouve + c.estime;
    return `<div class="ligne-barre"><span>${esc(c.categorie)} <small style="color:var(--doux)">(${c.lignes} lignes${c.sans_masse ? ", " + c.sans_masse + " sans masse" : ""})</small></span>
    <div class="barre" style="background:transparent">${["fichier","trouve","estime"].map(k => c[k] ? `<div style="width:${100 * c[k] / maxi}%;background:${COUL[k]}" title="${NOM_ORIG[k]} : ${fmt(c[k])} g"></div>` : "").join("")}</div><span>${fmt(m)} g</span></div>`; };
  $("#vue-acv").innerHTML = `
  <div class="bloc"><h2>Inventaire du cycle de vie : la matière du produit</h2>
    <p class="note">Masse par catégorie d'inventaire, quantités comprises, pièces non montées exclues. La teinte dit d'où vient la masse : fichier ou CAO, source trouvée, ou estimation par défaut (par boîtier pour l'électronique).</p>
    <div class="grille">
      <div class="kpi"><b>${fmt(a.total_g, 0)} g</b><span>masse totale du produit</span></div>
      <div class="kpi"><b style="color:var(--sarcelle)">${a.part_sourcee} %</b><span>de la masse avec une source</span></div>
      <div class="kpi"><b style="color:var(--ambre)">${100 - a.part_sourcee} %</b><span>estimée, à vérifier</span></div>
      <div class="kpi"><b>${a.sans_masse.length}</b><span>lignes sans masse (onglet Questions)</span></div>
      <div class="kpi"><b>${a.provenance_connue} / ${a.lignes_physiques}</b><span>lignes avec provenance connue</span></div>
    </div>${legende()}${a.categories.map(ligne).join("")}</div>
  <div class="bloc"><h2>Les plus gros contributeurs</h2><table><tr><th>Repère</th><th>Désignation</th><th>Catégorie</th><th>Masse (g)</th><th>Source de la masse</th></tr>
    ${a.contributeurs.map(c => `<tr><td>${esc(c.id)}</td><td>${esc(c.designation)}</td><td>${esc(c.categorie)}</td><td class="${c.origine}">${fmt(c.masse)}</td><td>${esc(c.source)}</td></tr>`).join("")}</table></div>
  ${a.sans_masse.length ? `<div class="bloc"><h2>Lignes sans masse</h2><p class="note">${a.sans_masse.map(s => esc(s.id + " " + s.designation)).join(" ; ")}</p></div>` : ""}
  <div class="bloc"><p class="note">Étape suivante : l'inventaire du cycle de vie PPC lit directement le classeur préparé (onglet Nomenclature) ; l'onglet « Vue cycle de vie » du classeur reprend ces données colonne par colonne.</p></div>`;
})();

// ------------------------------------------------------------ Radar
(function () {
  const r = D.radar;
  if (!r) { $("#vue-radar").innerHTML = `<div class="bloc"><h2>Radar d'obsolescence</h2><div class="vide-radar">Le radar n'a pas encore été lancé sur cette nomenclature. Lancer : <code>python radar.py fichier_MCAD fichier_ECAD SBOM.json -o resultats</code> ; le tableau de bord du dossier de résultats montre alors cette vue remplie.</div></div>`; return; }
  const CS = {ACTIF:"var(--vert)", ACTIVE:"var(--vert)", PRODUCTION:"var(--vert)", NOUVEAU:"var(--sarcelle)", NRND:"var(--ambre)", LTB:"var(--corail)", EOL:"var(--corail)", OBSOLETE:"var(--corail)", INCONNU:"var(--doux)"};
  const lien = p => /^https?:/.test(p) ? `<a href="${esc(p)}" target="_blank">source</a>` : esc(p);
  $("#vue-radar").innerHTML = `
  <div class="bloc"><h2>Radar d'obsolescence</h2>
    <div class="grille">
      <div class="kpi"><b>${r.indice}</b><span>indice de pérennité sur 100</span></div>
      <div class="kpi"><b style="color:var(--sarcelle)">${r.taux} %</b><span>des données utiles connues${r.taux < 50 ? " : indice provisoire" : ""}</span></div>
      <div class="kpi"><b style="color:var(--corail)">${r.critiques}</b><span>lignes critiques</span></div>
      <div class="kpi"><b style="color:var(--ambre)">${r.a_surveiller}</b><span>lignes à surveiller</span></div>
    </div>
    ${D.liens["Visualiseur du radar"] ? `<p class="note">Analyse complète (radar par famille, frise, constats filtrables) : <a href="${esc(D.liens["Visualiseur du radar"])}">ouvrir le visualiseur du radar</a>.</p>` : ""}</div>
  <div class="bloc"><h2>Statuts de cycle de vie des composants électroniques</h2>
    <p class="note">${Object.keys(r.sources_statut).every(s => s === "aucune") ? "Aucune source de composants configurée ou joignable : statuts inconnus. Ils se remplissent quand les clés Mouser, DigiKey ou Farnell sont déclarées (exécution GitHub ou configurer_cles_windows.bat)." : "Sources des statuts : " + esc(Object.entries(r.sources_statut).map(([s,n]) => s + " " + n).join(", ")) + "."}</p>
    <div class="statuts">${Object.entries(r.statuts).sort((a,b) => b[1]-a[1]).map(([s, n]) => `<div style="background:${CS[s] || "var(--doux)"}"><b>${n}</b>${esc(s)}</div>`).join("")}</div></div>
  <div class="bloc"><h2>Constats les plus critiques</h2><div class="defile"><table><tr><th>Criticité</th><th>Ligne</th><th>Constat</th><th>Détail</th><th>Preuve</th></tr>
    ${r.constats.map(c => `<tr><td><span class="puce n-${c.niveau.replace(" ","_")}" style="background:${c.crit>=6?"var(--corail)":c.crit>=3?"var(--ambre)":"var(--vert)"}">${c.crit}</span></td><td>${esc(c.ligne)}</td><td>${esc(c.intitule)}</td><td>${esc(c.detail)}</td><td>${lien(c.preuve)}</td></tr>`).join("") || "<tr><td colspan=5>Aucun constat.</td></tr>"}</table></div></div>
  <div class="bloc"><h2>Échéances connues (horizon ${r.horizon.split("-").reverse().join("/")})</h2><table><tr><th>Date</th><th>Ligne</th><th>Échéance</th><th>Source</th></tr>
    ${r.echeances.map(e => `<tr><td>${e.date.split("-").reverse().join("/")}</td><td>${esc(e.ligne)}</td><td>${esc(e.nature)}</td><td>${esc(e.source)}</td></tr>`).join("") || "<tr><td colspan=4>Aucune échéance trouvée.</td></tr>"}</table></div>
  <div class="bloc"><h2>Données à compléter</h2><p class="note">Elles ne baissent pas l'indice, mais un risque peut s'y cacher.</p>
    <table><tr><th>Donnée</th><th>Lignes</th></tr>${r.manquants.map(m => `<tr><td>${esc(m.donnee)}</td><td>${m.n}</td></tr>`).join("")}</table></div>`;
})();

// ------------------------------------------------------------ Nomenclature
(function () {
  let vue = "Identification", dom = "", texte = "";
  const el = $("#vue-nomenclature");
  el.innerHTML = `<div class="bloc"><h2>Nomenclature commune, par typologie de données</h2>
    <p class="note">Choisir la typologie, filtrer par domaine ; survoler une case pour sa source.</p>${legende()}
    <div class="filtres" id="f-vue">${Object.keys(D.vues).map(v => `<button data-v="${v}">${v === "ACV" ? "Cycle de vie (ACV)" : v}</button>`).join("")}</div>
    <div class="filtres" id="f-dom"><button data-d="">Tous</button>${Object.keys(D.par_domaine).map(d => `<button data-d="${d}">${esc(D.noms_domaine[d])}</button>`).join("")}
      <input id="f-texte" placeholder="Rechercher (repère, désignation, référence)"></div>
    <div class="defile" id="tableau"></div></div>`;
  function rendre() {
    el.querySelectorAll("#f-vue button").forEach(b => b.classList.toggle("actif", b.dataset.v === vue));
    el.querySelectorAll("#f-dom button").forEach(b => b.classList.toggle("actif", b.dataset.d === dom));
    const cols = D.vues[vue];
    const lignes = D.table.filter(l => (!dom || (l.v.domaine[0] || "").toUpperCase().startsWith(dom)) &&
      (!texte || Object.values(l.v).some(c => c[0].toLowerCase().includes(texte))));
    $("#tableau").innerHTML = `<table><tr>${cols.map(c => `<th>${esc(D.libelles[c])}</th>`).join("")}${vue === "Radar" && D.radar ? "<th>Criticité max.</th>" : ""}</tr>
      ${lignes.map(l => `<tr style="${l.monte ? "" : "opacity:.5"}">${cols.map(c => { const [v, o, s] = l.v[c];
        return `<td class="${o === "vide" ? "" : o}" title="${esc(s ? NOM_ORIG[o] + " : " + s : (o === "vide" ? "" : NOM_ORIG[o]))}">${esc(v)}</td>`; }).join("")}
        ${vue === "Radar" && D.radar ? `<td>${l.radar ? `<span class="puce" style="background:${l.radar>=6?"var(--corail)":l.radar>=3?"var(--ambre)":"var(--vert)"}">${l.radar}</span>` : ""}</td>` : ""}</tr>`).join("")}</table>`;
  }
  el.addEventListener("click", e => { if (e.target.dataset.v) { vue = e.target.dataset.v; rendre(); } if (e.target.dataset.d !== undefined) { dom = e.target.dataset.d; rendre(); } });
  el.querySelector("#f-texte").addEventListener("input", e => { texte = e.target.value.toLowerCase(); rendre(); });
  rendre();
})();

// ------------------------------------------------------------ Questions
$("#vue-questions").innerHTML = `<div class="bloc"><h2>Questions classées par impact</h2>
  <p class="note">Seules les données qui changent le résultat sont demandées. Répondre dans le classeur (onglet Questions, lien « Aller à la case »), puis relancer.</p>
  <table><tr><th>Priorité</th><th>Usage</th><th>Repère</th><th>Question</th><th>Pourquoi</th></tr>
  ${D.questions.map(q => `<tr><td><span class="puce p${q.priorite}">${q.priorite}</span></td><td>${esc(q.usage)}</td><td>${esc(q.repere)}</td><td>${esc(q.question)}</td><td class="note">${esc(q.pourquoi)}</td></tr>`).join("")}</table></div>`;

function depuisAdresse() { const h = location.hash.slice(1); montrer(VUES_NAV.some(v => v[0] === h) ? h : "ensemble"); }
window.addEventListener("hashchange", depuisAdresse);
depuisAdresse();
</script></body></html>
"""
