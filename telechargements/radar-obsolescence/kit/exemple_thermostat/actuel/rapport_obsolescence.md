# Radar d'obsolescence : Thermostat connecté, exemple PPC

Généré le 12/12/2026 par l'outil libre PPC « radar-obsolescence » version 0.6.0.

## Synthèse

- **Indice de pérennité : 35 / 100** (100 = aucun risque détecté)
- **Taux de connaissance de la nomenclature : 83 %** (part des données utiles renseignées ou trouvées ; une donnée manquante ne baisse pas l'indice)
- Lignes de nomenclature analysées : 20
- Lignes **critiques** (criticité ≥ 6) : 16 ; **à surveiller** (3 à 5) : 2
- Mise sur le marché : 15/01/2026 ; durée de vie cible : 15 ans (horizon 15/01/2041) ; support annoncé jusqu'au 15/01/2033

### Par famille de causes

| Famille | Constats | Criticité max | Critiques |
|---|---:|---:|---:|
| A. Défaillance physique (usure, casse, panne, maturité) | 8 | 9 | 6 |
| B. Disponibilité / approvisionnement (raréfaction des sources ou DMSMS, fournisseurs, pièces) | 20 | 6 | 10 |
| C. Compatibilité / interopérabilité | 3 | 6 | 2 |
| D. Sécurité et support logiciel (fin de vie, dépendances, cloud) | 12 | 9 | 8 |

### Par domaine

| Domaine | Constats | Criticité max | Critiques |
|---|---:|---:|---:|
| Mécanique | 11 | 6 | 4 |
| Électronique | 20 | 9 | 14 |
| Logiciel | 12 | 9 | 8 |

## Constats classés par criticité

Criticité = exposition (0-3) × gravité de la fonction (1-3).

| Criticité | Niveau | Ligne | Domaine | Constat | Détail | Preuve |
|---:|---|---|---|---|---|---|
| 9 | CRITIQUE | E3 : Condensateur électrolytique 470 µF 25 V 85 °C (alimentation) | E | A1 : Pièce d'usure non remplaçable par l'utilisateur | Pièce d'usure déclarée non remplaçable par l'utilisateur. |  |
| 9 | CRITIQUE | E4 : Relais de puissance 16 A (commande chauffage) | E | A1 : Pièce d'usure non remplaçable par l'utilisateur | Pièce d'usure déclarée non remplaçable par l'utilisateur. |  |
| 9 | CRITIQUE | L1 : Système d'exploitation passerelle Debian 11 | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 11 déjà en fin de vie depuis le 31/08/2026 (dernier cycle : 13). | [source](https://endoflife.date/debian) |
| 9 | CRITIQUE | L3 : Bibliothèque OpenSSL | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 3.0 déjà en fin de vie depuis le 07/09/2026 (dernier cycle : 4.1). | [source](https://endoflife.date/openssl) |
| 9 | CRITIQUE | L8 : Application mobile et service cloud du fabricant | L | D4 : Fonction dépendante d'un service distant (cloud) | Dépend d'un service distant sans mode de fonctionnement local. |  |
| 9 | CRITIQUE | L8 : Application mobile et service cloud du fabricant | L | D5 : Date de fin de support déclarée avant l'horizon du produit | Fin de support déclarée le 31/12/2031 (horizon produit 15/01/2041). | saisie nomenclature |
| 6 | CRITIQUE | M1 : Boîtier ABS injecté (moule dédié) | M | B2 : Source unique ou nombre de sources insuffisant | Source unique. |  |
| 6 | CRITIQUE | M3 : Joint d'étanchéité façade silicone | M | A1 : Pièce d'usure non remplaçable par l'utilisateur | Pièce d'usure déclarée non remplaçable par l'utilisateur. |  |
| 6 | CRITIQUE | M3 : Joint d'étanchéité façade silicone | M | B2 : Source unique ou nombre de sources insuffisant | Source unique. |  |
| 6 | CRITIQUE | M3 : Joint d'étanchéité façade silicone | M | B4 : Disponibilité des pièces détachées inférieure à la durée de vie cible | Pièces détachées garanties 5 ans pour une durée de vie cible de 15 ans. |  |
| 6 | CRITIQUE | E1 : Module Wi-Fi/Bluetooth | E | B1 : Composant en fin de vie ou statut de cycle de vie défavorable | Statut de cycle de vie : NRND. | saisie nomenclature |
| 6 | CRITIQUE | E1 : Module Wi-Fi/Bluetooth | E | B2 : Source unique ou nombre de sources insuffisant | Source unique. |  |
| 6 | CRITIQUE | E1 : Module Wi-Fi/Bluetooth | E | B6 : Source unique ou double sur un site exposé aux aléas climatiques | Site de fabrication à exposition climatique moyenne ; source unique. | saisie nomenclature |
| 6 | CRITIQUE | E2 : Microcontrôleur Cortex-M3 | E | C3 : Fonction dépendante d'une infrastructure (électricité, eau, réseau) sans autonomie suffisante | Dépend de : réseau électrique ; 24 h d'autonomie pour 72 h visées (exposition climatique du lieu d'usage : moyenne). | fiche produit et saisie nomenclature |
| 6 | CRITIQUE | E3 : Condensateur électrolytique 470 µF 25 V 85 °C (alimentation) | E | A2 : Pièce d'usure difficile d'accès (nombre d'étapes de démontage élevé) | 6 étapes de démontage pour atteindre la pièce (seuil 5). | carte de démontage (Étapes (Actuel)) |
| 6 | CRITIQUE | E3 : Condensateur électrolytique 470 µF 25 V 85 °C (alimentation) | E | A5 : Durée de vie thermique inférieure à la durée de vie du produit | 2000 h à 85 °C, soit environ 10,3 ans à 30 °C pour 15 ans visés ; 8,4 ans si l'usage se réchauffe de 3 °C. | loi d'Arrhenius simplifiée (+10 °C divise la durée de vie par deux) |
| 6 | CRITIQUE | E4 : Relais de puissance 16 A (commande chauffage) | E | A2 : Pièce d'usure difficile d'accès (nombre d'étapes de démontage élevé) | 6 étapes de démontage pour atteindre la pièce (seuil 5). | carte de démontage (Étapes (Actuel)) |
| 6 | CRITIQUE | E5 : Module GSM/GPRS 2G pour alertes SMS | E | C2 : Technologie de réseau en cours d'arrêt (2G, 3G...) | Technologie 2G : arrêt des réseaux engagé en Europe. | [source](https://en.arcep.fr/fileadmin/user_upload/38-26-english-version.pdf) |
| 6 | CRITIQUE | E6 : Écran LCD segmenté sur mesure | E | B2 : Source unique ou nombre de sources insuffisant | Source unique. |  |
| 6 | CRITIQUE | E6 : Écran LCD segmenté sur mesure | E | B6 : Source unique ou double sur un site exposé aux aléas climatiques | Site de fabrication à exposition climatique forte ; source unique. | saisie nomenclature |
| 6 | CRITIQUE | E7 : Batterie Li-ion 18650 de secours | E | B4 : Disponibilité des pièces détachées inférieure à la durée de vie cible | Pièces détachées garanties 5 ans pour une durée de vie cible de 15 ans. |  |
| 6 | CRITIQUE | E8 : Connecteur d'alimentation propriétaire 4 broches | E | B2 : Source unique ou nombre de sources insuffisant | Source unique. |  |
| 6 | CRITIQUE | L2 : Interpréteur Python 3.8 (scripts passerelle) | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 3.8 déjà en fin de vie depuis le 07/10/2024 (dernier cycle : 3.15). | [source](https://endoflife.date/python) |
| 6 | CRITIQUE | L4 : Serveur web local Node.js | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 20 déjà en fin de vie depuis le 30/04/2026 (dernier cycle : 26). | [source](https://endoflife.date/nodejs) |
| 6 | CRITIQUE | L5 : Client HTTP npm « request » | L | D2 : Paquet logiciel déprécié ou avec vulnérabilités connues | Paquet déprécié : request has been deprecated, see https://github.com/request/request/issues/3142. | [source](https://deps.dev/npm/request) |
| 6 | CRITIQUE | L5 : Client HTTP npm « request » | L | D3 : Projet open source peu ou pas maintenu | OpenSSF Scorecard « Maintained » = 0/10 (0 commit(s) and 0 issue activity found in the last 90 days -- score normalized to 0) ; score global 3.6/10. | [source](https://scorecard.dev/viewer/?uri=github.com/request/request) |
| 4 | A SURVEILLER | M1 : Boîtier ABS injecté (moule dédié) | M | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |  |
| 4 | A SURVEILLER | M1 : Boîtier ABS injecté (moule dédié) | M | B4 : Disponibilité des pièces détachées inférieure à la durée de vie cible | Pièces détachées garanties 7 ans pour une durée de vie cible de 15 ans. |  |
| 4 | A SURVEILLER | M3 : Joint d'étanchéité façade silicone | M | A2 : Pièce d'usure difficile d'accès (nombre d'étapes de démontage élevé) | 7 étapes de démontage pour atteindre la pièce (seuil 5). | carte de démontage (Étapes (Actuel)) |
| 4 | A SURVEILLER | M3 : Joint d'étanchéité façade silicone | M | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |  |
| 4 | A SURVEILLER | E5 : Module GSM/GPRS 2G pour alertes SMS | E | B2 : Source unique ou nombre de sources insuffisant | Source unique. |  |
| 4 | A SURVEILLER | E6 : Écran LCD segmenté sur mesure | E | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |  |
| 4 | A SURVEILLER | E8 : Connecteur d'alimentation propriétaire 4 broches | E | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |  |
| 4 | A SURVEILLER | E8 : Connecteur d'alimentation propriétaire 4 broches | E | C1 : Interface ou connectique non standard | Interface ou connectique propriétaire. |  |
| 4 | A SURVEILLER | L5 : Client HTTP npm « request » | L | D2 : Paquet logiciel déprécié ou avec vulnérabilités connues | 1 avis de sécurité sur la version 2.88.2 (GHSA-p8p7-x288-28g6). | [source](https://deps.dev/npm/request) |
| 4 | A SURVEILLER | L5 : Client HTTP npm « request » | L | D6 : Paquet sans publication récente | Dernière publication le 2020-02-11 (6 ans). | [source](https://deps.dev/npm/request) |
| 3 | A SURVEILLER | M4 : Charnière trappe batterie | M | B4 : Disponibilité des pièces détachées inférieure à la durée de vie cible | Pièces détachées garanties 10 ans pour une durée de vie cible de 15 ans. |  |
| 3 | A SURVEILLER | E2 : Microcontrôleur Cortex-M3 | E | B2 : Source unique ou nombre de sources insuffisant | Deux sources seulement. |  |
| 3 | A SURVEILLER | L7 : Lecture capteur DHT (bibliothèque Adafruit_Python_DHT) | L | D3 : Projet open source peu ou pas maintenu | OpenSSF Scorecard « Maintained » = 0/10 (project is archived) ; score global 2.8/10. | [source](https://scorecard.dev/viewer/?uri=github.com/adafruit/Adafruit_Python_DHT) |
| 2 | FAIBLE | E7 : Batterie Li-ion 18650 de secours | E | A4 : Marge thermique insuffisante face au climat de l'horizon du produit | Température maximale 45 °C pour 45 °C attendus lors d'une canicule à l'horizon (ambiance 40 °C + échauffement interne 5 °C) : marge 0 °C ; pièce remplaçable. | fiche produit et saisie nomenclature |
| 2 | FAIBLE | L7 : Lecture capteur DHT (bibliothèque Adafruit_Python_DHT) | L | D6 : Paquet sans publication récente | Dernière publication le 2018-11-07 (8 ans). | [source](https://deps.dev/pypi/Adafruit_DHT) |
| 1 | FAIBLE | M4 : Charnière trappe batterie | M | B2 : Source unique ou nombre de sources insuffisant | Deux sources seulement. |  |
| 1 | FAIBLE | M4 : Charnière trappe batterie | M | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique (plans ouverts disponibles). |  |

## Statuts de cycle de vie des composants

Statut retenu pour chaque composant électronique, y compris quand il ne pose pas de problème. La source indique d'où vient le statut (distributeur interrogé ou saisie dans la nomenclature).

| Ligne | Référence | Statut | Source | Détail |
|---|---|---|---|---|
| E1 : Module Wi-Fi/Bluetooth | ESP32-WROOM-32 | NRND | saisie nomenclature |  |
| E2 : Microcontrôleur Cortex-M3 | STM32F103C8T6 | ACTIF | saisie nomenclature |  |
| E3 : Condensateur électrolytique 470 µF 25 V 85 °C (alimentation) | EEU-FR1E471 | ACTIF | saisie nomenclature |  |
| E4 : Relais de puissance 16 A (commande chauffage) | G5LE-1 | ACTIF | saisie nomenclature |  |
| E5 : Module GSM/GPRS 2G pour alertes SMS | SIM800L | INCONNU |  |  |
| E6 : Écran LCD segmenté sur mesure | LCD-PPC-01 | INCONNU |  |  |
| E7 : Batterie Li-ion 18650 de secours | INR18650-35E | ACTIF | saisie nomenclature |  |
| E8 : Connecteur d'alimentation propriétaire 4 broches | PWR-4P | INCONNU |  |  |

## Recommandations de conception (criticité ≥ 3)

**E3 : Condensateur électrolytique 470 µF 25 V 85 °C (alimentation)** (criticité max 9)

- A1 : Rendre la pièce d'usure accessible et remplaçable sans outil spécifique (connecteur, support, fixation démontable) ; privilégier une référence standard et surdimensionner (déclassement thermique/électrique, cycles).
- A2 : Réduire le nombre d'étapes d'accès (Disassembly Map) : placer les pièces d'usure en périphérie, fixations démontables.
- A5 : Choisir une référence de durée de vie nominale plus longue ou qualifiée plus chaud, baisser la température de la pièce (placement, dissipation), ou la rendre remplaçable et prévoir son remplacement dans le plan de maintenance.

**E4 : Relais de puissance 16 A (commande chauffage)** (criticité max 9)

- A1 : Rendre la pièce d'usure accessible et remplaçable sans outil spécifique (connecteur, support, fixation démontable) ; privilégier une référence standard et surdimensionner (déclassement thermique/électrique, cycles).
- A2 : Réduire le nombre d'étapes d'accès (Disassembly Map) : placer les pièces d'usure en périphérie, fixations démontables.

**L1 : Système d'exploitation passerelle Debian 11** (criticité max 9)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L3 : Bibliothèque OpenSSL** (criticité max 9)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L8 : Application mobile et service cloud du fabricant** (criticité max 9)

- D4 : Garantir un mode de fonctionnement local et un plan de sortie (API ouverte, firmware alternatif, transfert des clés).
- D5 : Négocier un support étendu, choisir une alternative, ou documenter la sortie de support.

**M1 : Boîtier ABS injecté (moule dédié)** (criticité max 6)

- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.
- B3 : Publier ou conserver les plans (STEP, schémas), sécuriser la propriété des outillages, prévoir une alternative standard ou imprimable.
- B4 : Allonger l'engagement de disponibilité ou ouvrir les fichiers de fabrication.

**M3 : Joint d'étanchéité façade silicone** (criticité max 6)

- A1 : Rendre la pièce d'usure accessible et remplaçable sans outil spécifique (connecteur, support, fixation démontable) ; privilégier une référence standard et surdimensionner (déclassement thermique/électrique, cycles).
- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.
- B4 : Allonger l'engagement de disponibilité ou ouvrir les fichiers de fabrication.
- A2 : Réduire le nombre d'étapes d'accès (Disassembly Map) : placer les pièces d'usure en périphérie, fixations démontables.
- B3 : Publier ou conserver les plans (STEP, schémas), sécuriser la propriété des outillages, prévoir une alternative standard ou imprimable.

**E1 : Module Wi-Fi/Bluetooth** (criticité max 6)

- B1 : Rechercher une référence de remplacement compatible broche à broche, planifier un dernier achat (LTB) ou une refonte ; surveiller les avis J-STD-048.
- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.
- B6 : Qualifier une seconde source dans une autre région, constituer un stock tampon, suivre l'exposition du site (inondation, sécheresse, chaleur, réseau électrique).

**E2 : Microcontrôleur Cortex-M3** (criticité max 6)

- C3 : Prévoir un mode dégradé : réserve d'énergie ou batterie remplaçable, fonctionnement hors ligne, réserve d'eau ou commande manuelle ; viser au moins la durée de coupure de référence (72 h) et redémarrer sans intervention ni perte de réglages.
- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.

**E5 : Module GSM/GPRS 2G pour alertes SMS** (criticité max 6)

- C2 : Passer à une technologie pérenne (LTE-M, NB-IoT, 4G/5G) ou rendre le module radio remplaçable sur connecteur standard (M.2, mini-PCIe).
- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.

**E6 : Écran LCD segmenté sur mesure** (criticité max 6)

- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.
- B6 : Qualifier une seconde source dans une autre région, constituer un stock tampon, suivre l'exposition du site (inondation, sécheresse, chaleur, réseau électrique).
- B3 : Publier ou conserver les plans (STEP, schémas), sécuriser la propriété des outillages, prévoir une alternative standard ou imprimable.

**E7 : Batterie Li-ion 18650 de secours** (criticité max 6)

- B4 : Allonger l'engagement de disponibilité ou ouvrir les fichiers de fabrication.

**E8 : Connecteur d'alimentation propriétaire 4 broches** (criticité max 6)

- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.
- B3 : Publier ou conserver les plans (STEP, schémas), sécuriser la propriété des outillages, prévoir une alternative standard ou imprimable.
- C1 : Utiliser des interfaces normalisées et documentées (USB-C, protocoles ouverts).

**L2 : Interpréteur Python 3.8 (scripts passerelle)** (criticité max 6)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L4 : Serveur web local Node.js** (criticité max 6)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L5 : Client HTTP npm « request »** (criticité max 6)

- D2 : Remplacer la dépendance ; suivre les avis de sécurité via une SBOM (Dependency-Track).
- D3 : Évaluer un fork, une alternative maintenue, ou internaliser la maintenance.
- D6 : Vérifier l'activité du projet ; prévoir une alternative si l'abandon se confirme.

**M4 : Charnière trappe batterie** (criticité max 3)

- B4 : Allonger l'engagement de disponibilité ou ouvrir les fichiers de fabrication.

**L7 : Lecture capteur DHT (bibliothèque Adafruit_Python_DHT)** (criticité max 3)

- D3 : Évaluer un fork, une alternative maintenue, ou internaliser la maintenance.

> Aucune source de cycle de vie des composants n'était configurée : les statuts électroniques proviennent uniquement de la nomenclature (voir le README, « Configurer les sources de composants »).


## Données à compléter

Elles ne baissent pas l'indice, mais un risque peut s'y cacher. Les plus utiles d'abord :

- Dépendance à un service distant : 7 ligne(s)
- Statut de cycle de vie : 3 ligne(s)
- Version : 3 ligne(s)
- temp_max_composant_c : 2 ligne(s)
- Fin de support ou suivi du dépôt : 2 ligne(s)
- Logiciel ou paquet identifié : 1 ligne(s)
## Sources de données

- endoflife.date : https://endoflife.date (fin de vie des logiciels)
- deps.dev (Open Source Insights) : https://deps.dev (dépréciation, avis de sécurité)
- OpenSSF Scorecard : https://scorecard.dev (maintenance des dépôts)
- Mouser Search API : https://www.mouser.com/en/api-search/ (cycle de vie des composants, non configurée pour ce rapport)
- DigiKey Product Information V4 : https://developer.digikey.com/ (cycle de vie des composants, non configurée pour ce rapport)
- Nexar / Octopart : https://nexar.com/api (cycle de vie des composants, non configurée pour ce rapport)
- Open Repair Alliance : https://openrepair.org/open-data/ (pannes observées, si fourni)