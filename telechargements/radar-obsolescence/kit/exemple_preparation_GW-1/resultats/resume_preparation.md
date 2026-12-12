# Nomenclature préparée : Passerelle GW-1 (produit fictif)

## Fichiers lus

| Fichier | Format reconnu | Lignes |
|---|---|---|
| GW-1_kicad_nomenclature.csv | KiCad (export de nomenclature) | 59 |
| GW-1_solidworks_nomenclature.xlsx | SolidWorks (tableau de nomenclature) | 14 |
| GW-1_sbom.cdx.json | CycloneDX 1.5 | 12 |

## Enrichissement de la BOM

Données utiles par domaine : ce que donnaient les fichiers, ce que l'outil a trouvé ou déduit, ce qu'il a estimé, ce qui manque.

| Domaine | Fourni par le fichier | Trouvé ou déduit | Estimé, à vérifier | Manquant |
|---|---|---|---|---|
| Électronique (ECAD) | 23 % | 23 % | 15 % | 39 % |
| Mécanique (MCAD) | 32 % | 27 % | 0 % | 41 % |
| Logiciel (SBOM) | 19 % | 34 % | 0 % | 46 % |

| Donnée ajoutée | Origine | Source | Lignes |
|---|---|---|---|
| Catégorie (cycle de vie) | trouvée | profil de composant | 59 |
| Catégorie d'inventaire | trouvée | profil de composant | 59 |
| Composition principale | estimée | profil de composant | 59 |
| Désignation | trouvée | valeur et empreinte | 59 |
| Masse unitaire (g) | estimée | masse par boîtier | 40 |
| Catégorie (cycle de vie) | trouvée | domaine mécanique | 14 |
| Masse unitaire (g) | trouvée | CAO mécanique | 13 |
| Catégorie d'inventaire | trouvée | matière | 12 |
| Masse unitaire (g) | estimée | table PPC, masse usuelle par type de com | 12 |
| Paquet | trouvée | identifiant de paquet (purl) | 10 |
| Version du paquet | trouvée | identifiant de paquet (purl) | 10 |
| Logiciel (endoflife.date) | trouvée | endoflife.date | 5 |
| Version du logiciel | trouvée | SBOM | 5 |
| Écosystème de paquets | trouvée | identifiant de paquet (purl) | 5 |
| Interface standard ? | estimée | pièce normalisée | 4 |

## Préparation de l'ACV

Masse totale estimée du produit : **274 g**, dont **85 %** avec une source (fichier, CAO) et le reste estimé. 2 ligne(s) sans masse.

| Catégorie | Masse (g) | dont estimée | Lignes |
|---|---|---|---|
| Mécanique et boîtier | 233.0 | 0.0 | 13 |
| Connectique et interrupteurs | 20.6 | 20.6 | 8 |
| Électromécanique | 10.0 | 10.0 | 1 |
| Pile | 3.0 | 3.0 | 1 |
| Condensateurs | 2.6 | 2.6 | 10 |
| Modules | 2.0 | 2.0 | 2 |
| Semi-conducteurs et CI | 1.6 | 1.6 | 14 |
| Étiquetage | 1.0 | 0.0 | 1 |
| Protections et LED | 0.2 | 0.2 | 7 |
| Résistances | 0.1 | 0.1 | 10 |
| Quartz | 0.1 | 0.1 | 2 |
| Inductances et ferrites | 0.0 | 0.0 | 1 |

## Radar d'obsolescence

Indice de pérennité **94/100**, taux de connaissance **24 %**, 3 ligne(s) critique(s), 7 à surveiller.

Statuts de cycle de vie des composants électroniques : INCONNU 56

| Criticité | Ligne | Constat | Détail |
|---|---|---|---|
| 6 | U10 : Modem cellulaire 2G (LGA-16) | Technologie de réseau en cours d'arrêt (2G, 3G...) | Technologie 2G : arrêt des réseaux engagé en Europe. |
| 6 | L04 : Bibliothèque TLS | Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 3.0 déjà en fin de vie depuis le 07/09/2026 (dernier cycle : 4.1). |
| 6 | L06 : Moteur JavaScript du tableau de bord | Logiciel dont la fin de vie survient avant l'horizon du produit | Cycle 18 déjà en fin de vie depuis le 30/04/2025 (dernier cycle : 26). |
| 4 | M01 : Boîtier rail DIN polycarbonate injecté | Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |
| 4 | M09 : Plaque de blindage tôle découpée | Pièce spécifique (outillage, moule, composant sur mesure) | Pièce spécifique sans plans ouverts ni alternative standard. |
| 4 | L01 : Système d'exploitation embarqué | Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 12 le 30/06/2028, avant l'horizon produit (12/12/2036). |
| 4 | L02 : Noyau Linux | Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 6.1 le 31/12/2027, avant l'horizon produit (12/12/2036). |
| 4 | L05 : Interpréteur Python | Logiciel dont la fin de vie survient avant l'horizon du produit | Fin de vie du cycle 3.11 le 31/10/2027, avant l'horizon produit (12/12/2036). |
| 4 | L08 : Serveur web de configuration | Paquet logiciel déprécié ou avec vulnérabilités connues | 2 avis de sécurité sur la version 4.18.2 (GHSA-qw6h-vgh9-j6wx, GHSA-rv95-896h-c2vc). |
| 4 | L11 : Requêtes HTTP vers le cloud | Paquet logiciel déprécié ou avec vulnérabilités connues | 6 avis de sécurité sur la version 2.31.0 (GHSA-9hjg-9r4m-mvj7, GHSA-9wx4-h78v-vm56, GHSA-gc5v-m9x4-r6x2, PYSEC-2026-1872, PYSEC-2026-1873). |
| 4 | L11 : Requêtes HTTP vers le cloud | Projet open source peu ou pas maintenu | OpenSSF Scorecard « Maintained » = 3/10 (3 commit(s) and 1 issue activity found in the last 90 days -- score normalized to 3) ; score global 7.7/10. |

## Questions prioritaires

- Date de mise sur le marché, réelle ou prévue ?
- Durée de vie visée pour le produit, en années ?
- C43 : Pièce d'usure ? (« électrolytique » reconnu dans la désignation). Si oui : remplaçable par l'utilisateur, et en combien d'étapes de démontage ?
- F1 : Pièce d'usure ? (« fusible » reconnu dans la désignation). Si oui : remplaçable par l'utilisateur, et en combien d'étapes de démontage ?
- K1 : Pièce d'usure ? (« relais » reconnu dans la désignation). Si oui : remplaçable par l'utilisateur, et en combien d'étapes de démontage ?
- BT1 : Pièce d'usure ? (« pile » reconnu dans la désignation). Si oui : remplaçable par l'utilisateur, et en combien d'étapes de démontage ?
- M08 : Pièce d'usure ? (« ventilateur » reconnu dans la désignation). Si oui : remplaçable par l'utilisateur, et en combien d'étapes de démontage ?

Détail : télécharger l'artefact de cette exécution et ouvrir `tableau_de_bord.html`.
