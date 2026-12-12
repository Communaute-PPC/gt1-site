"""Référentiel PPC des familles de causes d'obsolescence et des règles d'évaluation.

Les familles reprennent la taxonomie de l'état de l'art PPC
(causes-obsolescence-etat-de-l-art.md, section 2).
"""

FAMILLES = {
    "A": "Défaillance physique (usure, casse, panne, maturité)",
    "B": "Disponibilité / approvisionnement (raréfaction des sources ou DMSMS, fournisseurs, pièces)",
    "C": "Compatibilité / interopérabilité",
    "D": "Sécurité et support logiciel (fin de vie, dépendances, cloud)",
    "E": "Réglementaire",
    "F": "Technologique / performance",
    "G": "Économique (coût de réparation, d'usage)",
    "H": "Psychologique / usage",
    "I": "Intentionnelle (verrous, appairage, limitations artificielles)",
    "J": "Matière (perte à l'usage, mélange ou transformation sans retour, retour trop lent, matière critique non accessible)",
}

DOMAINES = {"M": "Mécanique", "E": "Électronique", "L": "Logiciel"}

# Criticité = exposition (0-3) x gravité (1-3) -> 0 à 9
SEUILS = [
    (6, "CRITIQUE"),
    (3, "A SURVEILLER"),
    (1, "FAIBLE"),
    (0, "MAITRISE"),
]


def niveau(criticite: int) -> str:
    for seuil, libelle in SEUILS:
        if criticite >= seuil:
            return libelle
    return "MAITRISE"


# Catalogue des règles : code -> (famille, intitulé, recommandation de conception)
REGLES = {
    "A1": ("A", "Pièce d'usure non remplaçable par l'utilisateur",
           "Rendre la pièce d'usure accessible et remplaçable sans outil spécifique "
           "(connecteur, support, fixation démontable) ; privilégier une référence standard "
           "et surdimensionner (déclassement thermique/électrique, cycles)."),
    "A2": ("A", "Pièce d'usure difficile d'accès (nombre d'étapes de démontage élevé)",
           "Réduire le nombre d'étapes d'accès (Disassembly Map) : placer les pièces d'usure "
           "en périphérie, fixations démontables."),
    "A3": ("A", "Point faible connu de la catégorie de produit (données de réparation)",
           "Surdimensionner ou rendre remplaçable ce sous-ensemble ; prévoir le diagnostic."),
    "B1": ("B", "Composant en fin de vie ou statut de cycle de vie défavorable",
           "Rechercher une référence de remplacement compatible broche à broche, planifier un "
           "dernier achat (LTB) ou une refonte ; surveiller les avis J-STD-048."),
    "B2": ("B", "Source unique ou nombre de sources insuffisant",
           "Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références."),
    "B3": ("B", "Pièce spécifique (outillage, moule, composant sur mesure)",
           "Publier ou conserver les plans (STEP, schémas), sécuriser la propriété des outillages, "
           "prévoir une alternative standard ou imprimable."),
    "B4": ("B", "Disponibilité des pièces détachées inférieure à la durée de vie cible",
           "Allonger l'engagement de disponibilité ou ouvrir les fichiers de fabrication."),
    "B5": ("B", "Statut de cycle de vie inconnu (donnée manquante : compte dans le taux de connaissance, pas dans l'indice)",
           "Renseigner la référence fabricant et vérifier le statut (Mouser, DigiKey, Nexar ou site du fabricant)."),
    "C1": ("C", "Interface ou connectique non standard",
           "Utiliser des interfaces normalisées et documentées (USB-C, protocoles ouverts)."),
    "C2": ("C", "Technologie de réseau en cours d'arrêt (2G, 3G...)",
           "Passer à une technologie pérenne (LTE-M, NB-IoT, 4G/5G) ou rendre le module radio "
           "remplaçable sur connecteur standard (M.2, mini-PCIe)."),
    "C3": ("C", "Fonction dépendante d'une infrastructure (électricité, eau, réseau) sans autonomie suffisante",
           "Prévoir un mode dégradé : réserve d'énergie ou batterie remplaçable, fonctionnement hors ligne, "
           "réserve d'eau ou commande manuelle ; viser au moins la durée de coupure de référence (72 h) et "
           "redémarrer sans intervention ni perte de réglages."),
    "D1": ("D", "Logiciel dont la fin de vie survient avant l'horizon du produit",
           "Choisir une version LTS couvrant la durée de support, prévoir la montée de version "
           "et la marge mémoire nécessaire."),
    "D2": ("D", "Paquet logiciel déprécié ou avec vulnérabilités connues",
           "Remplacer la dépendance ; suivre les avis de sécurité via une SBOM (Dependency-Track)."),
    "D3": ("D", "Projet open source peu ou pas maintenu",
           "Évaluer un fork, une alternative maintenue, ou internaliser la maintenance."),
    "D4": ("D", "Fonction dépendante d'un service distant (cloud)",
           "Garantir un mode de fonctionnement local et un plan de sortie (API ouverte, "
           "firmware alternatif, transfert des clés)."),
    "D5": ("D", "Date de fin de support déclarée avant l'horizon du produit",
           "Négocier un support étendu, choisir une alternative, ou documenter la sortie de support."),
    "D6": ("D", "Paquet sans publication récente",
           "Vérifier l'activité du projet ; prévoir une alternative si l'abandon se confirme."),
    # Changement climatique : marge thermique, sites exposés, réglementation climatique
    "A4": ("A", "Marge thermique insuffisante face au climat de l'horizon du produit",
           "Choisir une référence qualifiée plus chaud (105 °C au lieu de 85 °C), éloigner la pièce "
           "des sources de chaleur, prévoir une dissipation passive et une réduction de performance "
           "plutôt qu'un arrêt ; rendre la pièce remplaçable."),
    "A5": ("A", "Durée de vie thermique inférieure à la durée de vie du produit",
           "Choisir une référence de durée de vie nominale plus longue ou qualifiée plus chaud, baisser "
           "la température de la pièce (placement, dissipation), ou la rendre remplaçable et prévoir "
           "son remplacement dans le plan de maintenance."),
    "B6": ("B", "Source unique ou double sur un site exposé aux aléas climatiques",
           "Qualifier une seconde source dans une autre région, constituer un stock tampon, "
           "suivre l'exposition du site (inondation, sécheresse, chaleur, réseau électrique)."),
    "E1": ("E", "Fluide ou matériau visé par une réglementation climatique ou environnementale",
           "Passer à un fluide naturel ou à faible potentiel de réchauffement (R290, R744), "
           "qualifier un matériau sans PFAS, sécuriser les pièces et fluides de maintenance "
           "pour toute la durée de vie."),
    # Famille J, obsolescence de la matière : ce qui rend la matière inutilisable après l'usage.
    # Catalogue proposé le 4 décembre 2026 (réversibilité de la matière, AG 134) ; pas encore détecté
    # automatiquement : la nomenclature doit d'abord porter la matière et la nuance de chaque ligne.
    "J1": ("J", "Perte de matière à l'usage (garnitures, balais, joints, revêtements qui s'usent en particules)",
           "Choisir une matière d'usure que les cycles naturels savent défaire, réduire l'abrasion, "
           "estimer et déclarer la masse perdue sur la durée de service."),
    "J2": ("J", "Mélange irréversible (pièce collée, surmoulée, peinte, ou alliage hors nuance)",
           "Une nuance par pièce, liaison démontable plutôt que colle ou surmoulage, revêtement du même métal "
           "ou retirable par un procédé chiffré."),
    "J3": ("J", "Transformation sans retour (thermodurcissable, composite, élastomère vulcanisé, céramique cuite)",
           "Chercher une matière qui redevient la même (thermoplastique mono-matière, métal), ou un autre service."),
    "J4": ("J", "Retour de la matière plus long que la durée d'usage du produit",
           "Allonger l'usage, choisir une matière dont la chaîne de retour existe, identifier l'aval qui la reprend."),
    "J5": ("J", "Matière critique non accessible (terres rares, cobalt, gallium enfermés sans accès prévu)",
           "Rendre le sous-ensemble extractible en peu de gestes (aimants, batteries, cartes), "
           "déclarer la matière ; liste du règlement (UE) 2024/1252."),
}

# Température ambiante maximale par défaut à l'horizon du produit (°C) : canicule en France
# hexagonale autour de 2050 (TRACC : +2,7 °C). À adapter à l'usage : intérieur climatisé 30,
# extérieur à l'ombre 45, véhicule ou toiture au soleil 70 et plus.
TEMPERATURE_AMBIANTE_MAX = 40
TEMPERATURE_AMBIANTE_MOYENNE = 25
ECHAUFFEMENT_INTERNE = 10
HEURES_FONCTIONNEMENT_AN = 8760

# Composants sensibles à la chaleur : leur température maximale doit être connue (sinon lacune)
SENSIBLES_CHALEUR = (
    "électrolytique", "electrolytique", "electrolytic", "batterie", "battery", "accumulateur",
    "li-ion", "lithium", "pile", "ventilateur", "fan", "écran", "ecran", "lcd", "oled", "display",
    "relais", "relay", "joint", "élastomère", "elastomere", "colle", "adhésif", "adhesif",
    "alimentation", "supercondensateur",
)

# Fluides et matériaux visés par une réglementation climatique ou environnementale :
# motif (insensible à la casse) -> (exposition, libellé, source)
F_GAZ = "https://eur-lex.europa.eu/eli/reg/2024/573/oj"
PFAS = "https://echa.europa.eu/hot-topics/perfluoroalkyl-chemicals-pfas"
SUBSTANCES_REGLEMENTEES = [
    (r"\bR-?(404A|507A?|422D|434A|428A)\b|\bR-23\b", 3,
     "HFC à très fort potentiel de réchauffement (règlement (UE) 2024/573)", F_GAZ),
    (r"\bR-?(410A|134A|407[ACF]|449A|452A|513A|1234YF|1234ZE)\b|\bR-32\b", 2,
     "fluide fluoré soumis à la réduction des HFC ou au débat sur les PFAS (règlement (UE) 2024/573)", F_GAZ),
    (r"\bSF6\b|hexafluorure de soufre", 2,
     "SF6 dans un appareillage électrique (règlement (UE) 2024/573)", F_GAZ),
    (r"\b(PTFE|PVDF|FKM|FFKM|FEP|PFA|ETFE|ECTFE|PFAS)\b|t[ée]flon|viton|fluoropolym|fluoro[ée]lastom", 2,
     "matériau fluoré (PFAS) visé par la restriction européenne en préparation", PFAS),
]

# Infrastructures dont dépend une fonction en usage (colonne « infrastructure »), et durée de coupure
# de référence : la stratégie européenne de préparation (mars 2025) vise 72 h d'autosuffisance.
INFRASTRUCTURES = {
    "electricite": "réseau électrique", "électricité": "réseau électrique", "secteur": "réseau électrique",
    "eau": "réseau d'eau",
    "reseau mobile": "réseau mobile", "réseau mobile": "réseau mobile", "mobile": "réseau mobile",
    "cellulaire": "réseau mobile", "internet": "accès internet", "fibre": "accès internet", "box": "accès internet",
    "gnss": "positionnement par satellite", "gps": "positionnement par satellite",
}
DUREE_COUPURE_CIBLE_H = 72

EXPOSITION_SITE = {"forte": 3, "fort": 3, "élevée": 3, "elevee": 3, "moyenne": 2, "moyen": 2,
                   "faible": 0, "aucune": 0}

STATUTS_CYCLE_VIE = {
    # statut normalisé -> exposition
    "ACTIF": 0,
    "ACTIVE": 0,
    "PRODUCTION": 0,
    "NOUVEAU": 1,          # produit jeune : risque de maturité / d'arrêt précoce
    "NEW": 1,
    "NRND": 2,             # Not Recommended for New Design
    "LTB": 3,              # Last Time Buy annoncé
    "EOL": 3,
    "OBSOLETE": 3,
    "DISCONTINUED": 3,
    "ARRET_DISTRIBUTEUR": 1,  # retiré du catalogue d'un distributeur, pas forcément du fabricant
    "INCONNU": None,       # traité par la règle B5
    "": None,
}


# Technologies de réseau dont l'arrêt est engagé en Europe (cf. observatoire Arcep 2G/3G)
RESEAUX_EN_ARRET = {
    "2g": "2G", "gsm": "2G (GSM)", "gprs": "2G (GPRS)",
    "3g": "3G", "umts": "3G (UMTS)", "hspa": "3G (HSPA)", "wcdma": "3G (WCDMA)",
}
