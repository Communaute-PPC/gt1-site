# Radar d'obsolescence : Passerelle GW-1 (produit fictif)

Généré le 04/12/2026 par l'outil libre PPC « radar-obsolescence » version 0.6.0.

## Synthèse

- **Indice de pérennité : 94 / 100** (100 = aucun risque détecté)
- **Taux de connaissance de la nomenclature : 24 %** (part des données utiles renseignées ou trouvées ; une donnée manquante ne baisse pas l'indice)
- **Indice provisoire** : moins de la moitié des données utiles sont connues, des risques peuvent rester cachés.
- Lignes de nomenclature analysées : 82
- Lignes **critiques** (criticité ≥ 6) : 3 ; **à surveiller** (3 à 5) : 7
- Mise sur le marché : 04/12/2026 ; durée de vie cible : 10 ans (horizon 04/12/2036)

### Par famille de causes

| Famille | Constats | Criticité max | Critiques |
|---|---:|---:|---:|
| B. Disponibilité / approvisionnement (raréfaction des sources ou DMSMS, fournisseurs, pièces) | 2 | 4 | 0 |
| C. Compatibilité / interopérabilité | 1 | 6 | 1 |
| D. Sécurité et support logiciel (fin de vie, dépendances, cloud) | 8 | 6 | 2 |

### Par domaine

| Domaine | Constats | Criticité max | Critiques |
|---|---:|---:|---:|
| Mécanique | 2 | 4 | 0 |
| Électronique | 1 | 6 | 1 |
| Logiciel | 8 | 6 | 2 |

## Constats classés par criticité

Criticité = exposition (0-3) × gravité de la fonction (1-3).

| Criticité | Niveau | Ligne | Domaine | Constat | Détail | Preuve |
|---:|---|---|---|---|---|---|
| 6 | CRITIQUE | U10 : Modem cellulaire 2G (LGA-16) | E | C2 : Technologie de réseau en cours d'arrêt (2G, 3G...) | Technologie 2G : arrêt des réseaux engagé en Europe. | [source](https://en.arcep.fr/fileadmin/user_upload/38-26-english-version.pdf) |
| 6 | CRITIQUE | L04 : Bibliothèque TLS | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 3.0 déjà en fin de vie depuis le 07/09/2026 (dernier cycle : 4.1). | [source](https://endoflife.date/openssl) |
| 6 | CRITIQUE | L06 : Moteur JavaScript du tableau de bord | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 18 déjà en fin de vie depuis le 30/04/2025 (dernier cycle : 26). | [source](https://endoflife.date/nodejs) |
| 4 | A SURVEILLER | M01 : Boîtier rail DIN polycarbonate injecté | M | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |  |
| 4 | A SURVEILLER | M09 : Plaque de blindage tôle découpée | M | B3 : Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |  |
| 4 | A SURVEILLER | L01 : Système d'exploitation embarqué | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 12 le 30/06/2028, avant l'horizon produit (04/12/2036). | [source](https://endoflife.date/debian) |
| 4 | A SURVEILLER | L02 : Noyau Linux | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 6.1 le 31/12/2027, avant l'horizon produit (04/12/2036). | [source](https://endoflife.date/linux) |
| 4 | A SURVEILLER | L05 : Interpréteur Python | L | D1 : Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 3.11 le 31/10/2027, avant l'horizon produit (04/12/2036). | [source](https://endoflife.date/python) |
| 4 | A SURVEILLER | L08 : Serveur web de configuration | L | D2 : Paquet logiciel déprécié ou avec vulnérabilités connues | 2 avis de sécurité sur la version 4.18.2 (GHSA-qw6h-vgh9-j6wx, GHSA-rv95-896h-c2vc). | [source](https://deps.dev/npm/express) |
| 4 | A SURVEILLER | L11 : Requêtes HTTP vers le cloud | L | D2 : Paquet logiciel déprécié ou avec vulnérabilités connues | 6 avis de sécurité sur la version 2.31.0 (GHSA-9hjg-9r4m-mvj7, GHSA-9wx4-h78v-vm56, GHSA-gc5v-m9x4-r6x2, PYSEC-2026-1872, PYSEC-2026-1873). | [source](https://deps.dev/pypi/requests) |
| 4 | A SURVEILLER | L11 : Requêtes HTTP vers le cloud | L | D3 : Projet open source peu ou pas maintenu | OpenSSF Scorecard « Maintained » = 3/10 (3 commit(s) and 1 issue activity found in the last 90 days -- score normalized to 3) ; score global 7.7/10. | [source](https://scorecard.dev/viewer/?uri=github.com/psf/requests) |

## Statuts de cycle de vie des composants

Statut retenu pour chaque composant électronique, y compris quand il ne pose pas de problème. La source indique d'où vient le statut (distributeur interrogé ou saisie dans la nomenclature).

| Ligne | Référence | Statut | Source | Détail |
|---|---|---|---|---|
| C1-C24 : Condensateur 100 nF 16 V (0402) | GRM155R71C104KA88D | INCONNU |  |  |
| C25-C30 : Condensateur 10 µF 10 V (0603) | CL10A106KP8NNNC | INCONNU |  |  |
| C31-C35 : Condensateur 1 µF 16 V (0603) | GRM188R61C105KA93D | INCONNU |  |  |
| C36-C37 : Condensateur 22 pF 50 V (0402) | GRM1555C1H220JA01D | INCONNU |  |  |
| C38-C39 : Condensateur 22 µF 25 V (0805) | CL21A226MAQNNNE | INCONNU |  |  |
| C40 : Condensateur 1 nF 2 kV (1206) | C1206C102KGRACTU | INCONNU |  |  |
| C41 : Condensateur 4,7 nF 50 V (0402) | GRM155R71H472KA01D | INCONNU |  |  |
| C42 : Condensateur 470 pF 50 V (0402) | GRM1555C1H471JA01D | INCONNU |  |  |
| C43 : Condensateur électrolytique 470 µF 35 V | EEE-FK1V471AQ | INCONNU |  |  |
| C44 : Condensateur Y1 1 nF | DE1E3KX102MA5BA01 | INCONNU |  |  |
| R1-R18 : Résistance 10 kΩ (0402) | RC0402FR-0710KL | INCONNU |  |  |
| R19-R22 : Résistance 47 kΩ (0402) | RC0402FR-0747KL | INCONNU |  |  |
| R23-R27 : Résistance 5,1 kΩ (0402) | RC0402FR-075K1L | INCONNU |  |  |
| R28-R31 : Résistance 1 kΩ (0402) | RC0402FR-071KL | INCONNU |  |  |
| R32-R35 : Résistance 33 Ω (0402) | RC0402FR-0733RL | INCONNU |  |  |
| R36-R39 : Résistance 49,9 Ω (0402) | RC0402FR-0749R9L | INCONNU |  |  |
| R40 : Résistance 12,1 kΩ (0402) | ERJ-2RKF1212X | INCONNU |  |  |
| R41-R42 : Résistance 1 MΩ (1206) | RC1206FR-071ML | INCONNU |  |  |
| R43-R44 : Résistance 120 Ω (0402) | CRCW0402120RFKED | INCONNU |  |  |
| R45-R46 : Résistance 470 Ω (0402) | ERJ-2RKF4700X | INCONNU |  |  |
| D1-D4 : Protection ESD 5 V (SOD-882) | PESD5V0S1BL,315 | INCONNU |  |  |
| D5 : Diode TVS 24 V 600 W (SMB) | SMBJ24A | INCONNU |  |  |
| D6 : Protection ESD 4 voies USB (USON-10) | TPD4E05U06DQAR | INCONNU |  |  |
| D7 : Protection ESD bus CAN (SOT-23) | NUP2105LT1G | INCONNU |  |  |
| D8-D9 : Protection TVS RS-485 (SOT-23) | SM712.TCT | INCONNU |  |  |
| D10-D13 : Diode vert (0603) | 150060VS75000 | INCONNU |  |  |
| F1 : Fusible 1 A (1206) | 0466001.NR | INCONNU |  |  |
| FB1-FB3 : Inductance ou ferrite 220 Ω (0603) | BLM18PG221SN1D | INCONNU |  |  |
| U1 : Microprocesseur Arm Cortex-A7 | STM32MP135FAF7 | INCONNU |  |  |
| U2 : Circuit de gestion d'alimentation (QFN-44) | STPMIC1APQR | INCONNU |  |  |
| U3 : Mémoire DDR3L 4 Gbit (FBGA-96) | MT41K256M16TW-107:P | INCONNU |  |  |
| U4 : Mémoire eMMC 8 Go (FBGA-153) | MTFC8GAKAJCN-4M IT | INCONNU |  |  |
| U5 : Convertisseur abaisseur 3 A (QFN-16) | TPS62130RGTR | INCONNU |  |  |
| U6 : Régulateur linéaire 3,3 V (SOT-23-5) | TLV75533PDBVR | INCONNU |  |  |
| U7 : Convertisseur isolé 5 V 1 W | MEJ1S0505SC | INCONNU |  |  |
| U8 : PHY Ethernet 10/100 (QFN-24) | DP83825IRMQR | INCONNU |  |  |
| U9 : Coprocesseur Wi-Fi et Bluetooth LE | ESP32-C3-MINI-1-N4 | INCONNU |  |  |
| U10 : Modem cellulaire 2G (LGA-16) | SARA-G350-02S | INCONNU |  |  |
| U11 : Transceiver CAN FD (SOIC-8) | MCP2562FD-E/SN | INCONNU |  |  |
| U12-U13 : Circuit intégré Transceiver RS-485 (SOIC-8) | THVD1450DR | INCONNU |  |  |
| U14 : Pont USB vers UART (QFN-28) | CP2102N-A02-GQFN28R | INCONNU |  |  |
| U15 : Horloge temps réel I2C (DFN-10) | PCF85063ATL/1,118 | INCONNU |  |  |
| U16 : Mémoire EEPROM 256 kbit (SOIC-8) | 24LC256T-I/SN | INCONNU |  |  |
| U17 : Capteur de température (WSON-6) | TMP117AIDRVR | INCONNU |  |  |
| K1 : Relais de puissance 10 A | G5LE-1A4 DC12 | INCONNU |  |  |
| BT1 : Pile bouton lithium CR2032 | CR2032 | INCONNU |  |  |
| BH1 : Support de pile CR2032 | BAT-HLD-001 | INCONNU |  |  |
| Y1 : Quartz 24 MHz | ABM8-24.000MHZ-B2-T | INCONNU |  |  |
| Y2 : Quartz 32,768 kHz | ABS07-32.768KHZ-T | INCONNU |  |  |
| J1 : Connecteur USB-C | USB4105-GF-A | INCONNU |  |  |
| J2 : Embase RJ45 avec transformateur | RJMG1BD3B8K1ANR | INCONNU |  |  |
| J3 : Lecteur de carte microSD | DM3AT-SF-PEJM5 | INCONNU |  |  |
| J4-J6 : Bornier débrochable 2 points 5,08 mm | 1757242 | INCONNU |  |  |
| J7 : Connecteur 3 points 2,54 mm | 61300311121 | INCONNU |  |  |
| SW1 : Bouton de réinitialisation | B3U-1000P | INCONNU |  |  |
| SW2 : Interrupteur DIP 2 voies | 219-2MST | INCONNU |  |  |

## Recommandations de conception (criticité ≥ 3)

**U10 : Modem cellulaire 2G (LGA-16)** (criticité max 6)

- C2 : Passer à une technologie pérenne (LTE-M, NB-IoT, 4G/5G) ou rendre le module radio remplaçable sur connecteur standard (M.2, mini-PCIe).

**L04 : Bibliothèque TLS** (criticité max 6)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L06 : Moteur JavaScript du tableau de bord** (criticité max 6)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**M01 : Boîtier rail DIN polycarbonate injecté** (criticité max 4)

- B3 : Publier ou conserver les plans (STEP, schémas), sécuriser la propriété des outillages, prévoir une alternative standard ou imprimable.

**M09 : Plaque de blindage tôle découpée** (criticité max 4)

- B3 : Publier ou conserver les plans (STEP, schémas), sécuriser la propriété des outillages, prévoir une alternative standard ou imprimable.

**L01 : Système d'exploitation embarqué** (criticité max 4)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L02 : Noyau Linux** (criticité max 4)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L05 : Interpréteur Python** (criticité max 4)

- D1 : Choisir une version LTS couvrant la durée de support, prévoir la montée de version et la marge mémoire nécessaire.

**L08 : Serveur web de configuration** (criticité max 4)

- D2 : Remplacer la dépendance ; suivre les avis de sécurité via une SBOM (Dependency-Track).

**L11 : Requêtes HTTP vers le cloud** (criticité max 4)

- D2 : Remplacer la dépendance ; suivre les avis de sécurité via une SBOM (Dependency-Track).
- D3 : Évaluer un fork, une alternative maintenue, ou internaliser la maintenance.

> Aucune source de cycle de vie des composants n'était configurée : les statuts électroniques proviennent uniquement de la nomenclature (voir le README, « Configurer les sources de composants »).


## Données à compléter

Elles ne baissent pas l'indice, mais un risque peut s'y cacher. Les plus utiles d'abord :

- Gravité de la fonction : 82 ligne(s)
- Nombre de sources : 70 ligne(s)
- Pièce d'usure ? : 70 ligne(s)
- Statut de cycle de vie : 56 ligne(s)
- Dépendance à un service distant : 12 ligne(s)
- temp_max_composant_c : 8 ligne(s)
- Pièce spécifique ? : 8 ligne(s)
## Sources de données

- endoflife.date : https://endoflife.date (fin de vie des logiciels)
- deps.dev (Open Source Insights) : https://deps.dev (dépréciation, avis de sécurité)
- OpenSSF Scorecard : https://scorecard.dev (maintenance des dépôts)
- Mouser Search API : https://www.mouser.com/en/api-search/ (cycle de vie des composants, non configurée pour ce rapport)
- DigiKey Product Information V4 : https://developer.digikey.com/ (cycle de vie des composants, non configurée pour ce rapport)
- Nexar / Octopart : https://nexar.com/api (cycle de vie des composants, non configurée pour ce rapport)
- Open Repair Alliance : https://openrepair.org/open-data/ (pannes observées, si fourni)