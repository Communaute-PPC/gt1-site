# Radar d'obsolescence : Thermostat connecté, exemple PPC

Généré le 04/12/2026 par l'outil libre PPC « radar-obsolescence » version 0.6.0.

## Synthèse

- **Indice de pérennité : 79 / 100** (100 = aucun risque détecté)
- **Taux de connaissance de la nomenclature : 79 %** (part des données utiles renseignées ou trouvées ; une donnée manquante ne baisse pas l'indice)
- Lignes de nomenclature analysées : 20
- Lignes **critiques** (criticité ≥ 6) : 2 ; **à surveiller** (3 à 5) : 4
- Mise sur le marché : 15/01/2026 ; durée de vie cible : 15 ans (horizon 15/01/2041) ; support annoncé jusqu'au 15/01/2033

### Par famille de causes

| Famille | Constats | Criticité max | Critiques |
|---|---:|---:|---:|
| A. Défaillance physique (usure, casse, panne, maturité) | 1 | 2 | 0 |
| B. Disponibilité / approvisionnement (raréfaction des sources ou DMSMS, fournisseurs, pièces) | 8 | 6 | 2 |
| D. Sécurité et support logiciel (fin de vie, dépendances, cloud) | 7 | 9 | 1 |

### Par domaine

| Domaine | Constats | Criticité max | Critiques |
|---|---:|---:|---:|
| Mécanique | 4 | 2 | 0 |
| Électronique | 5 | 6 | 2 |
| Logiciel | 7 | 9 | 1 |

## Constats classés par criticité

Criticité = exposition (0-3) × gravité de la fonction (1-3).

| Criticité | Niveau | Ligne | Domaine | Constat | Détail | Preuve |
|---:|---|---|---|---|---|---|
| 9 | CRITIQUE | L8 : Application mobile et service cloud du fabricant | L | D5 : Date de fin de support déclarée avant l'horizon du produit | Fin de support déclarée le 31/12/2031 (horizon produit 15/01/2041). | saisie nomenclature |
| 6 | CRITIQUE | E1 : Module Wi-Fi/Bluetooth | E | B2 : Source unique ou nombre de sources insuffisant | Source unique. |  |
| 6 | CRITIQUE | E1 : Module Wi-Fi/Bluetooth | E | B6 : Source unique ou double sur un site exposé aux aléas climatiques | Site de fabrication à exposition climatique moyenne ; source unique. | saisie nomenclature |
| 3 | A SURVEILLER | E2 : Microcontrôleur Cortex-M3 | E | B2 : Source unique ou nombre de sources insuffisant | Deux sources seulement. |  |
| 3 | A SURVEILLER | L1 : Système d'exploitation passerelle Debian 13 | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 13 le 30/06/2030, avant l'horizon produit (15/01/2041) ; montée de version prévue. | [source](https://endoflife.date/debian) |
| 3 | A SURVEILLER | L3 : Bibliothèque OpenSSL | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 3.5 le 08/04/2030, avant l'horizon produit (15/01/2041) ; montée de version prévue. | [source](https://endoflife.date/openssl) |
| 3 | A SURVEILLER | L7 : Lecture capteur DHT (bibliothèque adafruit-circuitpython-dht) | L | D3 : Projet open source peu ou pas maintenu | OpenSSF Scorecard « Maintained » = 0/10 (0 commit(s) and 0 issue activity found in the last 90 days -- score normalized to 0) ; score global 2.8/10. | [source](https://scorecard.dev/viewer/?uri=github.com/adafruit/Adafruit_CircuitPython_DHT) |
| 3 | A SURVEILLER | L8 : Application mobile et service cloud du fabricant | L | D4 : Fonction dépendante d'un service distant (cloud) | Dépend d'un service distant ; un mode local existe. |  |
| 2 | FAIBLE | M1 : Boîtier ABS injecté (moule dédié) | M | B2 : Source unique ou nombre de sources insuffisant | Deux sources seulement. |  |
| 2 | FAIBLE | M1 : Boîtier ABS injecté (moule dédié) | M | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique (plans ouverts disponibles). |  |
| 2 | FAIBLE | E5 : Module LTE-M/NB-IoT sur connecteur M.2 (alertes SMS) | E | B2 : Source unique ou nombre de sources insuffisant | Deux sources seulement. |  |
| 2 | FAIBLE | E7 : Batterie Li-ion 18650 de secours | E | A4 : Marge thermique insuffisante face au climat de l'horizon du produit | Température maximale 45 °C pour 45 °C attendus lors d'une canicule à l'horizon (ambiance 40 °C + échauffement interne 5 °C) : marge 0 °C ; pièce remplaçable. | fiche produit et saisie nomenclature |
| 2 | FAIBLE | L2 : Interpréteur Python 3.13 (scripts passerelle) | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 3.13 le 31/10/2029, avant l'horizon produit (15/01/2041) ; montée de version prévue. | [source](https://endoflife.date/python) |
| 2 | FAIBLE | L4 : Serveur web local Node.js | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 24 le 30/04/2028, avant l'horizon produit (15/01/2041) ; montée de version prévue. | [source](https://endoflife.date/nodejs) |
| 1 | FAIBLE | M4 : Charnière trappe batterie | M | B2 : Source unique ou nombre de sources insuffisant | Deux sources seulement. |  |
| 1 | FAIBLE | M4 : Charnière trappe batterie | M | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique (plans ouverts disponibles). |  |

## Statuts de cycle de vie des composants

Statut retenu pour chaque composant électronique, y compris quand il ne pose pas de problème. La source indique d'où vient le statut (distributeur interrogé ou saisie dans la nomenclature).

| Ligne | Référence | Statut | Source | Détail |
|---|---|---|---|---|
| E1 : Module Wi-Fi/Bluetooth | ESP32-WROOM-32E-N4 | ACTIF | saisie nomenclature |  |
| E2 : Microcontrôleur Cortex-M3 | STM32F103C8T6 | ACTIF | saisie nomenclature |  |
| E3 : Condensateur électrolytique 470 µF 25 V 105 °C (module alimentation enfichable) | EEU-FC1E471 | ACTIF | saisie nomenclature |  |
| E4 : Relais de puissance 16 A sur support (commande chauffage) | G5LE-1 DC5 | ACTIF | saisie nomenclature |  |
| E5 : Module LTE-M/NB-IoT sur connecteur M.2 (alertes SMS) | BG95-M3 | INCONNU |  |  |
| E7 : Batterie Li-ion 18650 de secours | INR18650-35E | ACTIF | saisie nomenclature |  |

## Recommandations de conception (criticité ≥ 3)

**L8 : Application mobile et service cloud du fabricant** (criticité max 9)

- D5 : Négocier un support étendu, choisir une alternative, ou documenter la sortie de support.
- D4 : Garantir un mode de fonctionnement local et un plan de sortie (API ouverte, firmware alternatif, transfert des clés).

**E1 : Module Wi-Fi/Bluetooth** (criticité max 6)

- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.
- B6 : Qualifier une seconde source dans une autre région, constituer un stock tampon, suivre l'exposition du site (inondation, sécheresse, chaleur, réseau électrique).

**E2 : Microcontrôleur Cortex-M3** (criticité max 3)

- B2 : Qualifier une seconde source ; concevoir l'empreinte pour accepter plusieurs références.

**L1 : Système d'exploitation passerelle Debian 13** (criticité max 3)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L3 : Bibliothèque OpenSSL** (criticité max 3)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L7 : Lecture capteur DHT (bibliothèque adafruit-circuitpython-dht)** (criticité max 3)

- D3 : Évaluer un fork, une alternative maintenue, ou internaliser la maintenance.

> Aucune source de cycle de vie des composants n'était configurée : les statuts électroniques proviennent uniquement de la nomenclature (voir le README, « Configurer les sources de composants »).


## Données à compléter

Elles ne baissent pas l'indice, mais un risque peut s'y cacher. Les plus utiles d'abord :

- Dépendance à un service distant : 7 ligne(s)
- Version : 4 ligne(s)
- temp_max_composant_c : 3 ligne(s)
- Statut de cycle de vie : 3 ligne(s)
- Référence fabricant (MPN) : 2 ligne(s)
- Logiciel ou paquet identifié : 2 ligne(s)
- Fin de support ou suivi du dépôt : 2 ligne(s)
## Sources de données

- endoflife.date : https://endoflife.date (fin de vie des logiciels)
- deps.dev (Open Source Insights) : https://deps.dev (dépréciation, avis de sécurité)
- OpenSSF Scorecard : https://scorecard.dev (maintenance des dépôts)
- Mouser Search API : https://www.mouser.com/en/api-search/ (cycle de vie des composants, non configurée pour ce rapport)
- DigiKey Product Information V4 : https://developer.digikey.com/ (cycle de vie des composants, non configurée pour ce rapport)
- Nexar / Octopart : https://nexar.com/api (cycle de vie des composants, non configurée pour ce rapport)
- Open Repair Alliance : https://openrepair.org/open-data/ (pannes observées, si fourni)