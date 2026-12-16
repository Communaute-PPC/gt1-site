# Consignes types pour un assistant IA

Ces consignes aident à préparer le classeur du radar avec un assistant conversationnel (Claude, Le Chat, ChatGPT, modèle local...).
L'IA prépare un brouillon ; un ingénieur valide chaque ligne. Les statuts de cycle de vie et les dates de fin de support proposés par une IA doivent être vérifiés à la source (fiche du fabricant, distributeur, endoflife.date) : ne jamais les saisir sans preuve.
Ne pas transmettre de données confidentielles d'un fabricant à un service en ligne sans son accord ; un modèle local est une option.

## Avant l'IA : la préparation automatique

Commencer par `preparer.py` (ou `preparer_nomenclature_windows.bat`) avec les exports existants : il remplit déjà le classeur, trace chaque valeur et liste les questions utiles. L'IA sert ensuite à répondre aux questions restantes (consigne 5), pas à ressaisir la nomenclature.

## 0. Remplir directement le classeur

> Voici le classeur vierge du radar (xlsx joint), la nomenclature du produit et la liste de ses logiciels. Remplis chaque colonne de chaque onglet en suivant les lignes d'aide du classeur. Pour chaque case remplie, ajoute en commentaire de cellule la source exacte (document joint, page web avec son adresse, ou « estimation IA »). Laisse vide toute case que tu ne peux pas sourcer. Rends le classeur complété.

## 1. Nomenclature vers onglet Nomenclature

> Voici la nomenclature mécanique et électronique du produit (CSV joint) et la liste des logiciels embarqués et services associés. Produis un tableau avec les colonnes : Repère, Désignation, Domaine (M, E ou L), Quantité, Gravité de la fonction (1 à 3), Fabricant, Référence fabricant (MPN), Nombre de sources, Pièce spécifique ?, Plans ouverts ?, Pièce d'usure ?, Remplaçable par l'utilisateur ?, Interface standard ?, Remarques.
> Règles : une ligne par pièce ou composant distinct ; regrouper les pièces identiques avec leur quantité. Gravité 3 si la panne rend le produit inutilisable ou dangereux, 2 si une fonction importante est perdue, 1 pour le confort. Pièce d'usure : condensateurs électrolytiques, relais, batteries, joints, ventilateurs, moteurs, écrans tactiles, connecteurs souvent manipulés. Laisser vide ce qui n'est pas connu plutôt que deviner, et écrire « à vérifier » dans Remarques pour toute estimation.

## 2. Briques logicielles

> Voici la liste des logiciels du produit (système d'exploitation, langages, bibliothèques, application mobile, service cloud). Pour chaque brique, propose une ligne avec : Repère (L1, L2...), Désignation, Domaine L, Gravité, Logiciel (endoflife.date), Version du logiciel, Écosystème de paquets, Paquet, Version du paquet, Dépôt source, Dépend d'un service distant ?, Mode local disponible ?.
> Règles : « Logiciel (endoflife.date) » est l'identifiant de la page https://endoflife.date/<identifiant> (debian, python, nodejs, openssl...) et la version est le cycle (13, 3.13, 24). Pour une bibliothèque, indiquer l'écosystème (npm, pypi, cargo, maven, go, nuget) et le nom exact du paquet. Le dépôt source est l'URL GitHub ou GitLab du projet. Ne remplis jamais une date de fin de support que tu ne peux pas citer.

## 3. Lecture des résultats et pistes de reconception

> Voici le rapport du radar d'obsolescence (rapport_obsolescence.md joint) et la nomenclature analysée. Pour les cinq constats les plus critiques, propose une reconception : principe, lignes de la nomenclature modifiées, effet attendu sur la criticité, coût et difficulté. Appuie-toi sur les recommandations du rapport et sur le guide d'architecture anti-blocage PPC (mode local, interfaces ouvertes, mise à jour possible, pièces standard, secondes sources). Rédige ensuite l'onglet « Nomenclature améliorée » dans le même format de tableau, en marquant les changements dans Remarques.

## 4. Depuis les outils de conception

- Le plus simple : déposer les exports tels quels dans `preparer.py` (KiCad, Altium, SolidWorks, Onshape, SBOM CycloneDX ou SPDX).
- CAO mécanique (FreeCAD, Onshape, SolidWorks...) : exporter la nomenclature en CSV ou Excel avec les propriétés Matériau et Masse si elles existent.
- KiCad : l'export de nomenclature (BOM) fournit Repère, Valeur, Empreinte et, si les champs sont renseignés, Fabricant et MPN ; regrouper par MPN.
- Logiciel : générer une SBOM CycloneDX ou SPDX en JSON avec un outil libre (syft, cdxgen, export des dépendances de GitHub) ; le manifeste du projet (package.json, requirements.txt, Cargo.toml, pom.xml) donne aussi l'écosystème, le paquet et la version.
- Démontage : reprendre `etapes_par_composant.csv` du kit cartographie de démontage avec l'option `--carte` plutôt que de saisir le nombre d'étapes.

## 5. Répondre à l'onglet Questions

> Voici le classeur préparé (xlsx joint) et la documentation du produit (fiches techniques, notices, plans). Pour chaque ligne de l'onglet Questions, en commençant par la priorité 1, propose une réponse avec sa source exacte (document et page, ou adresse web). Ne réponds pas à une question que tu ne peux pas sourcer : écris « à vérifier » et la personne à qui la poser (achats, électronique, mécanique, logiciel).
