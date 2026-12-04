"""Référentiels de la préparation : valeurs par défaut, tables de correspondance.

Toutes les valeurs par défaut sont indicatives. Chaque valeur reprise d'ici est marquée
« estimée » (confiance C) dans le classeur, avec sa source, pour être vérifiée.
Licence MIT, Association PPC (Pérennité Programmée Circulaire), GT1.
"""

from __future__ import annotations

import re

# ------------------------------------------------------------------ électronique

# Préfixe de repère -> profil de composant
PREFIXES = [
    ("LED", "led"), ("FB", "ferrite"), ("BH", "conn"), ("BT", "pile"), ("SW", "inter"), ("RL", "relais"), ("CN", "conn"),
    ("TP", "hors"), ("MH", "hors"), ("FID", "hors"), ("H", "hors"), ("IC", "ci"),
    ("C", "mlcc"), ("R", "res"), ("L", "ferrite"), ("D", "diode"), ("U", "ci"), ("Q", "transistor"),
    ("Y", "quartz"), ("X", "quartz"), ("J", "conn"), ("P", "conn"), ("K", "relais"), ("F", "fusible"),
    ("S", "inter"), ("B", "pile"), ("M", "module"), ("A", "module"),
]

# Profil -> (nom usuel, catégorie ACV, composition, catégorie d'inventaire)
# Profils repris du banc d'essai GW-1 (inventaire du cycle de vie PPC).
PROFILS = {
    "mlcc": ("Condensateur", "Condensateurs", "Céramique BaTiO3, électrodes Ni, terminaisons Cu/Ni/Sn", "Condensateur céramique CMS"),
    "elec": ("Condensateur électrolytique", "Condensateurs", "Aluminium, électrolyte, papier, caoutchouc d'étanchéité, socle plastique", "Condensateur électrolytique aluminium"),
    "res": ("Résistance", "Résistances", "Substrat alumine, couche épaisse RuO2, terminaisons Ni/Sn", "Résistance CMS"),
    "ci": ("Circuit intégré", "Semi-conducteurs et CI", "Puce Si, cadre ou substrat Cu, résine époxy chargée silice, fils Au ou Cu", "Circuit intégré"),
    "transistor": ("Transistor", "Semi-conducteurs et CI", "Puce Si, cadre Cu, résine époxy", "Transistor"),
    "diode": ("Diode", "Protections et LED", "Puce Si, cadre Cu, résine époxy", "Diode ou protection CMS"),
    "led": ("Voyant", "Protections et LED", "Puce InGaN ou AlGaInP, cadre, résine", "Diode électroluminescente CMS"),
    "ferrite": ("Inductance ou ferrite", "Inductances et ferrites", "Ferrite NiZn, électrodes Ag, terminaisons Ni/Sn", "Inductance ou ferrite CMS"),
    "quartz": ("Quartz", "Quartz", "Cristal SiO2, boîtier céramique, couvercle métallique", "Quartz CMS"),
    "module": ("Module", "Modules", "Sous-ensemble : circuit imprimé, CI, passifs, blindage métallique", "Module électronique (à décomposer)"),
    "conn": ("Connecteur", "Connectique et interrupteurs", "Plastique technique (PBT ou LCP), contacts alliage Cu dorés ou étamés", "Connecteur"),
    "inter": ("Interrupteur", "Connectique et interrupteurs", "Plastique technique, contacts alliage Cu, ressort acier", "Interrupteur"),
    "relais": ("Relais", "Électromécanique", "Bobine Cu, noyau acier, contacts Ag, boîtier plastique", "Relais électromécanique"),
    "pile": ("Pile ou batterie", "Pile", "Lithium, dioxyde de manganèse, boîtier acier", "Pile primaire lithium (composition matière)"),
    "fusible": ("Fusible", "Protections et LED", "Céramique, élément fusible métallique, terminaisons", "Fusible CMS"),
}

MOTS_MODULE = re.compile(r"\b(module|esp32|wroom|sim\d{3}|sara-|quectel|nina-|modem|wi-?fi|bluetooth|lora)\b", re.I)
MOTS_ELECTROLYTIQUE = re.compile(r"(électrolytique|electrolytic|cp_elec|\balu\b|polymer)", re.I)

# Masse indicative par boîtier (grammes). Les boîtiers à broches sont estimés par broche.
MASSES_BOITIER = {
    "01005": 0.0001, "0201": 0.0002, "0402": 0.0008, "0603": 0.004, "0805": 0.012, "1206": 0.015,
    "1210": 0.03, "1812": 0.05, "2010": 0.03, "2512": 0.045,
    "SOD-882": 0.001, "SOD-523": 0.0015, "SOD-323": 0.005, "SOD-123": 0.01,
    "SOT-23": 0.008, "SOT-23-5": 0.015, "SOT-23-6": 0.015, "SOT-223": 0.12, "SOT-89": 0.05,
    "SMA": 0.07, "SMB": 0.10, "SMC": 0.25, "TO-92": 0.2, "TO-220": 2.0, "TO-252": 0.3, "DPAK": 0.3,
}
MASSE_PAR_BROCHE = {"SOIC": 0.0095, "SO": 0.0095, "TSSOP": 0.0035, "MSOP": 0.003, "SSOP": 0.004,
                    "QFN": 0.0018, "VQFN": 0.0018, "DFN": 0.001, "WSON": 0.0017, "LQFP": 0.004,
                    "TQFP": 0.004, "QFP": 0.005, "BGA": 0.002, "FBGA": 0.002, "LGA": 0.002, "USON": 0.0003}

_RE_TAILLE = re.compile(r"(?<!\d)(01005|0201|0402|0603|0805|1206|1210|1812|2010|2512)(?!\d)")
_RE_BROCHES = re.compile(r"(?<![A-Za-z])(SOIC|SO|TSSOP|MSOP|SSOP|VQFN|QFN|DFN|WSON|USON|LQFP|TQFP|QFP|FBGA|BGA|LGA)"
                         r"[-_ ]?(\d{1,3})(?![\d.])", re.I)
_RE_DIVERS = re.compile(r"(?<![A-Za-z])(SOD-?\d{3}|SOT-?\d{2,3}(?:-\d)?|SM[ABC]|TO-?\d{2,3}|DPAK)(?![A-Za-z\d])", re.I)


def boitier(*textes) -> str:
    """Boîtier normalisé lu dans l'empreinte, la valeur ou la désignation (0402, SOIC-8, QFN-24...)."""
    t = " ".join(str(x or "") for x in textes)
    m = _RE_BROCHES.search(t)
    if m:
        return f"{m.group(1).upper()}-{m.group(2)}"
    m = _RE_DIVERS.search(t)
    if m:
        b = m.group(1).upper()
        b = re.sub(r"^(SOD|SOT|TO)(\d)", r"\1-\2", b)
        return b
    m = _RE_TAILLE.search(t)
    return m.group(1) if m else ""


# Masse usuelle par type de composant quand le boîtier ne suffit pas (grammes, indicatif, confiance C)
MASSES_PROFIL = {"relais": 10.0, "conn": 1.0, "inter": 0.3, "quartz": 0.03, "module": 2.0, "ci": 0.3,
                 "transistor": 0.05, "fusible": 0.01, "ferrite": 0.004, "led": 0.003, "diode": 0.01}
MASSES_PILES = [(r"18650", 46.0), (r"21700", 68.0), (r"CR2032", 3.0), (r"CR2025", 2.5), (r"CR2016", 1.8),
                (r"CR1220", 0.8), (r"\bAA\b|LR6", 23.0), (r"\bAAA\b|LR03", 11.5)]


def masse_usuelle(profil_: str, *textes) -> tuple[float | None, str]:
    """Masse usuelle d'un composant d'après son type et sa désignation ; (None, '') si inconnue."""
    t = " ".join(str(x or "") for x in textes)
    if profil_ in ("pile", "conn") and re.search(r"support|porte-pile|holder", t, re.I):
        return 1.5, "masse usuelle d'un support de pile"
    if profil_ == "pile":
        for motif, m in MASSES_PILES:
            if re.search(motif, t, re.I):
                return m, f"masse usuelle d'une pile {re.search(motif, t, re.I).group(0)}"
        return None, ""
    if profil_ == "elec":
        dims = re.search(r"(\d+(?:[.,]\d+)?)\s*[x×]\s*(\d+(?:[.,]\d+)?)", t)
        if dims:
            d, h = (float(v.replace(",", ".")) for v in dims.groups())
            if 3 <= d <= 40 and 3 <= h <= 60:
                return round(0.0015 * 3.1416 * (d / 2) ** 2 * h, 2), f"volume du boîtier Ø{d} × {h} mm"
        return 1.0, "masse usuelle d'un condensateur électrolytique"
    if profil_ == "conn" and re.search(r"rj45|ethernet", t, re.I):
        return 8.0, "masse usuelle d'une embase RJ45"
    if profil_ == "conn" and re.search(r"bornier|terminal", t, re.I):
        return 2.5, "masse usuelle d'un bornier"
    if profil_ in MASSES_PROFIL:
        return MASSES_PROFIL[profil_], f"masse usuelle par type de composant ({profil_})"
    return None, ""


def masse_boitier(b: str) -> float | None:
    if not b:
        return None
    if b in MASSES_BOITIER:
        return MASSES_BOITIER[b]
    m = re.match(r"([A-Z]+)-(\d+)$", b)
    if m and m.group(1) in MASSE_PAR_BROCHE:
        return round(MASSE_PAR_BROCHE[m.group(1)] * int(m.group(2)), 4)
    return None


def profil(repere: str, designation: str = "", valeur: str = "", empreinte: str = "") -> str:
    """Profil de composant déduit du repère, puis de la désignation."""
    texte = f"{designation} {valeur} {empreinte}"
    p = ""
    tete = re.match(r"([A-Za-z]+)", str(repere or "").strip())
    if tete:
        lettres = tete.group(1).upper()
        p = next((prof for pre, prof in PREFIXES if lettres == pre), "")
        if not p:
            p = next((prof for pre, prof in PREFIXES if lettres.startswith(pre)), "")
    if MOTS_MODULE.search(texte) and p in ("", "ci", "module"):
        return "module"
    if p == "mlcc" and MOTS_ELECTROLYTIQUE.search(texte):
        return "elec"
    if p == "diode" and re.search(r"\bled\b|voyant", texte, re.I):
        return "led"
    if not p:
        for mot, prof in (("condensateur", "mlcc"), ("capacitor", "mlcc"), ("résistance", "res"), ("resistor", "res"),
                          ("relais", "relais"), ("relay", "relais"), ("connecteur", "conn"), ("connector", "conn"),
                          ("quartz", "quartz"), ("crystal", "quartz"), ("fusible", "fusible"), ("fuse", "fusible"),
                          ("pile", "pile"), ("batterie", "pile"), ("battery", "pile"), ("led", "led")):
            if re.search(rf"\b{mot}\b", texte, re.I):
                return "elec" if prof == "mlcc" and MOTS_ELECTROLYTIQUE.search(texte) else prof
    return p


# ------------------------------------------------------------------ pièces d'usure probables (à confirmer)

MOTS_USURE = re.compile(
    r"(pile|batterie|accu|battery|relais|relay|ventilateur|\bfan\b|électrolytique|electrolytic|joint|courroie|belt|"
    r"roulement|bearing|balai|charbon|filtre|filter|lampe|ampoule|fusible|fuse|brosse|lame|pneu|chambre à air|"
    r"plaquette|patin|câble d'alimentation|cordon|charnière|clapet|membrane|écran tactile|bouton poussoir)", re.I)


RE_PAS_USURE = re.compile(r"\b(support|trappe|porte-|logement|capot|guide|boîtier|carte|traversée)\b", re.I)


def usure_probable(designation: str) -> str:
    if RE_PAS_USURE.search(str(designation or "")):
        return ""
    m = MOTS_USURE.search(str(designation or ""))
    return m.group(1).lower() if m else ""


# ------------------------------------------------------------------ mécanique

RE_NORMALISEE = re.compile(
    r"\b(vis|écrou|ecrou|rondelle|goupille|circlip|insert|entretoise|rivet|clip din|joint torique|"
    r"o-ring|screw|nut|washer|standoff|ISO\s?\d{3,5}|DIN\s?\d{2,5}|EN\s?\d{3,5}|NF\s?E\s?\d+|M\d{1,2}\s?[x×]\s?\d+|"
    r"roulement\s?\d{3,5}|bearing\s?\d{3,5}|\b6[0-3]\d{2}(-2RS|ZZ)?\b)", re.I)

RE_SPECIFIQUE = re.compile(r"(moule dédié|moule|sur mesure|spécifique|dédié|outillage|custom|gravé|découpe laser|"
                           r"tôle découpée|injecté|usiné sur plan)", re.I)

# Mot de la matière -> (catégorie d'inventaire, libellé de composition normalisé)
MATIERES = [
    (r"\b(pc|polycarbonate)\b", "Plastique PC injecté"),
    (r"\babs\b", "Plastique ABS injecté"),
    (r"\b(pa\s?6|pa\s?66|pa\s?6\.6|pa12|polyamide|nylon)\b", "Plastique PA injecté"),
    (r"\b(pom|acétal|acetal|delrin)\b", "Plastique POM injecté"),
    (r"\b(pp|polypropyl[eè]ne)\b", "Plastique PP injecté"),
    (r"\b(pmma|plexiglas|altuglas|acrylique)\b", "Plastique PMMA injecté"),
    (r"\b(pbt)\b", "Plastique PBT injecté"),
    (r"\b(pla|petg|résine d'impression)\b", "Plastique imprimé 3D"),
    (r"\b(pet|polyester)\b", "Plastique PET (film ou étiquette)"),
    (r"\b(epdm|silicone|nbr|caoutchouc|rubber|tpe|tpu|élastomère|elastomer)\b", "Élastomère moulé"),
    (r"\b(inox|stainless|a2|a4|304|316)\b", "Acier inoxydable"),
    (r"\b(acier|steel|s235|s355|dc01|zingué|galva)\b", "Acier, tôle découpée"),
    (r"\b(alu|aluminium|aluminum|almg|6061|6082|5754)\b", "Aluminium usiné ou extrudé"),
    (r"\b(laiton|brass)\b", "Laiton usiné"),
    (r"\b(cuivre|copper)\b", "Cuivre"),
    (r"\b(zamak|zinc)\b", "Zamak moulé"),
    (r"\b(bois|wood|contreplaqué|mdf)\b", "Bois"),
    (r"\b(verre|glass)\b", "Verre"),
    (r"\b(carton|papier|paper)\b", "Carton ou papier"),
]


def categorie_matiere(matiere: str) -> str:
    t = str(matiere or "")
    for motif, cat in MATIERES:
        if re.search(motif, t, re.I):
            return cat
    return ""


def masse_en_grammes(valeur, entete: str = "") -> tuple[float | None, str]:
    """Masse lue dans une cellule de CAO : '120 g', '0,12 kg', '0.26 lb', 120.0. Renvoie (grammes, note)."""
    if valeur in (None, ""):
        return None, ""
    if isinstance(valeur, (int, float)):
        nombre, unite = float(valeur), ""
    else:
        t = str(valeur).strip().lower().replace(",", ".")
        m = re.match(r"([-+]?\d*\.?\d+(?:e[-+]?\d+)?)\s*([a-zéè]*)", t)
        if not m:
            return None, ""
        nombre, unite = float(m.group(1)), m.group(2)
    h = entete.lower()
    if not unite:
        unite = "kg" if re.search(r"\bkg\b|\(kg\)|_kg", h) else "lb" if re.search(r"\blb", h) else \
            "g" if re.search(r"\bg\b|\(g\)|_g\b|gram", h) else ""
    facteurs = {"kg": 1000.0, "kilogramme": 1000.0, "kilogrammes": 1000.0, "g": 1.0, "gr": 1.0, "gramme": 1.0,
                "grammes": 1.0, "mg": 0.001, "lb": 453.592, "lbs": 453.592, "oz": 28.3495}
    if unite in facteurs:
        return round(nombre * facteurs[unite], 4), ""
    return round(nombre, 4), "unité absente : grammes supposés"


# ------------------------------------------------------------------ logiciel

# type de purl -> écosystème deps.dev
ECOSYSTEMES = {"npm": "npm", "pypi": "pypi", "cargo": "cargo", "maven": "maven", "golang": "go", "nuget": "nuget"}

# nom de composant -> produit endoflife.date (liste prudente de produits suivis par endoflife.date)
PRODUITS_EOL = {
    "python": "python", "cpython": "python", "python3": "python", "node": "nodejs", "nodejs": "nodejs",
    "openssl": "openssl", "libssl": "openssl", "linux": "linux", "linux-kernel": "linux", "kernel": "linux",
    "debian": "debian", "ubuntu": "ubuntu", "alpine": "alpine", "postgresql": "postgresql", "mysql": "mysql",
    "redis": "redis", "nginx": "nginx", "php": "php", "django": "django", "electron": "electron",
    "angular": "angular", "@angular/core": "angular", "spring-boot": "spring-boot", "dotnet": "dotnet",
    "go": "go", "golang": "go", "ruby": "ruby", "rails": "rails", "qt": "qt", "android": "android",
    "node-red": "", "mosquitto": "",
}

MOTS_CLOUD = re.compile(r"(aws|azure|firebase|google-cloud|gcloud|cloud|amplify|iot-hub|iothub|thingsboard|"
                        r"onesignal|twilio|sentry|mqtt|http|requests|axios)", re.I)

TYPES_LOGICIEL = {"library": "Bibliothèque", "framework": "Cadriciel", "operating-system": "Système d'exploitation",
                  "firmware": "Micrologiciel", "application": "Application", "container": "Conteneur",
                  "platform": "Plateforme", "device-driver": "Pilote", "file": "Fichier"}
