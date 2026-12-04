# Kit radar d'obsolescence, PPC

Association pour la Pérennité Programmée Circulaire (PPC), conception pérenne : mécanique, électronique et logiciel.
Version 1.2, novembre 2026 (outil radar_obsolescence 0.6.0) ; kit généré le 04/12/2026. Documentation sous licence CC BY-SA 4.0 : citer « Association PPC » et partager les adaptations sous la même licence. Code sous licence MIT.

**Pour commencer, ouvrir `Accueil.html` dans un navigateur.**

## En trois gestes, à partir de ses propres fichiers

1. **Réunir les exports** du produit dans un dossier : nomenclature de CAO mécanique (SolidWorks ou Onshape, `.xlsx` ou `.csv`), nomenclature de CAO électronique (KiCad ou Altium, `.csv`), liste des logiciels en SBOM (CycloneDX ou SPDX, `.json`). Un ou deux fichiers suffisent pour commencer.
2. **Les glisser ensemble** sur `preparer_nomenclature_windows.bat` (ou : `python radar.py fichier1 fichier2 fichier3 -o resultats`). L'outil reconnaît les formats, fusionne, enrichit chaque ligne, interroge les bases ouvertes et les distributeurs si leurs clés sont déclarées, puis lance le radar.
3. **Lire le tableau de bord** qui s'ouvre dans le navigateur (`resultats_preparation/tableau_de_bord.html`) : vue d'ensemble, enrichissement de la nomenclature (avant et après), cycle de vie pour préparer l'ACV, radar d'obsolescence, nomenclature par typologie de données, questions à traiter. Le classeur `nomenclature_preparee.xlsx` du même dossier sert à répondre aux questions, puis on relance.

Essai immédiat : glisser les trois fichiers du dossier `exemple_preparation_GW-1/` sur `preparer_nomenclature_windows.bat`. Sans installation, le même traitement existe sur GitHub (dépôt de l'association, dossier `deposer/`), avec les clés des distributeurs déjà déclarées.

## Contenu

| Fichier | Rôle |
|---|---|
| `Accueil.html` | Point d'entrée : liens vers chaque élément et mode d'emploi |
| `PPC_Radar-obsolescence_Guide_v1.2.pptx` | Guide méthodologique et exercice du thermostat |
| `PPC_Radar-obsolescence_Classeur_v1.2.xlsx` | Classeur rempli avec l'exemple : Produit, Nomenclature (actuel), Nomenclature améliorée, Colonnes, Référentiel |
| `PPC_Radar-obsolescence_Classeur-vierge_v1.2.xlsx` | Le même classeur, vide, pour son produit |
| `radar.py` | Lanceur de l'outil open source (dossier `outil/`) |
| `preparer.py`, `preparer_nomenclature_windows.bat` | Préparation automatique de la nomenclature à partir des exports existants (CAO, SBOM) |
| `exemple_preparation_GW-1/` | Trois exports d'un produit fictif (KiCad, SolidWorks, SBOM CycloneDX) et le classeur préparé qui en résulte |
| `installer_windows.bat`, `lancer_exemple_windows.bat`, `lancer_radar_windows.bat` | Installation et lancement par double-clic sous Windows |
| `configurer_cles_windows.bat`, `verifier_sources_windows.bat` | Clés Mouser ou DigiKey (facultatif) et test de connexion |
| `LISEZ-MOI.pdf` | Ce document, à lire ou imprimer ; `LISEZ-MOI.md` en est la version texte modifiable |
| `prompt_IA.md` | Consignes types pour préparer la nomenclature avec un assistant IA (texte modifiable) |
| `exemple_thermostat/` | Résultats de l'exemple : `actuel/` et `ameliore/` (visualiseur, rapport, constats) et la carte de démontage illustrative |
| `documentation/` | État de l'art des causes d'obsolescence, guide d'architecture anti-blocage, journal de vérification des sources (PDF à lire, `.md` modifiables) |
| `outil/` | Code source, tests, exemples CSV, base communautaire mécanique, documentation technique (`outil/README.pdf`, version modifiable `outil/README.md`) |

## Chaîne outillée

1. Données d'entrée : les exports que l'on a déjà. Nomenclature de CAO électronique (KiCad, Altium), tableau de nomenclature de CAO mécanique (SolidWorks, Onshape), SBOM logicielle (CycloneDX ou SPDX en JSON), ou tout tableau CSV ou Excel.
2. Préparation : `python preparer.py fichier1 fichier2 ...` (ou glisser les fichiers sur `preparer_nomenclature_windows.bat`) produit le classeur du kit rempli, puis répondre à l'onglet Questions. On peut aussi saisir directement le classeur vierge.
3. Facultatif : nombre d'étapes de démontage repris de la cartographie de démontage (kit GT1, fichier `etapes_par_composant.csv`).
4. Génération : `python radar.py MonClasseur.xlsx -o resultats` (ou glisser le classeur sur `lancer_radar_windows.bat`).
5. Consultation : ouvrir `resultats/visualiseur.html` dans un navigateur, sans connexion internet.
6. Reconception : copier l'onglet Nomenclature, modifier la conception, relancer avec `--onglet "Nom de l'onglet"` et comparer les indices.

## Installation

- Python 3.9 ou plus récent ([python.org](https://www.python.org/downloads/)). Sous Windows, cocher « Add python.exe to PATH ».
- Puis `installer_windows.bat`, ou `pip install openpyxl truststore` (openpyxl lit et écrit les classeurs ; truststore utilise les certificats de Windows pour les appels aux bases en ligne).
- Vérifier avec `lancer_exemple_windows.bat`, ou :
  `python radar.py PPC_Radar-obsolescence_Classeur_v1.2.xlsx --carte exemple_thermostat/etapes_par_composant.csv --scenario Actuel -o exemple_thermostat/actuel`

## Le visualiseur

- Synthèse : indice de pérennité, matrice famille de causes × domaine (cliquer une case filtre les constats), criticité par ligne.
- Radar : criticité maximale par famille de causes (A défaillance, B approvisionnement, C compatibilité, D support logiciel) et par domaine.
- Frise : échéances (fins de vie logicielles, fins de support, disponibilité des pièces, dernière commande) comparées à l'horizon du produit.
- Constats : filtres par niveau, domaine, famille, ligne et texte ; recommandation de conception et preuve pour chaque constat.
- Composants : cycle de vie des composants et avertissements ; Fichiers : rapport et tableaux exportés.

## Fichiers générés à côté du visualiseur

- `rapport_obsolescence.md` : synthèse, constats par niveau, recommandations par pièce, sources ;
- `constats.csv` (séparateur `;`) et `constats.xlsx` : constats filtrables pour un suivi dans un tableur.

## Préparer la nomenclature sans tout ressaisir

- **Trois colonnes suffisent pour commencer** : repère (ou numéro de pièce), quantité, désignation. Tout le reste est facultatif.
- **Formats reconnus** : export de nomenclature KiCad et Altium ; tableau de nomenclature SolidWorks et export Onshape (matière et masse reprises quand elles sont renseignées dans la CAO) ; SBOM CycloneDX et SPDX en JSON, produites par des outils libres comme syft ou cdxgen ; nomenclature commune PPC ; tout tableau dont les colonnes portent des noms usuels. Un préfixe `M=`, `E=` ou `L=` impose le domaine d'un tableau non reconnu.
- **Enrichissement tracé** : catégorie et composition pour l'inventaire du cycle de vie, masse estimée par boîtier pour l'électronique, catégorie de matière pour la mécanique, produit et cycle endoflife.date pour le logiciel ; avec `--en-ligne`, fabricant et statut lus chez les distributeurs configurés. Chaque valeur ajoutée porte sa source et sa confiance (survol de la case, onglet Sources des valeurs).
- **Trois teintes** dans l'onglet Nomenclature : crème, repris du fichier ; sarcelle clair, trouvé dans une source ou déduit ; ambre clair, estimé par défaut et à vérifier.
- **Questions classées par impact** : l'onglet Questions ne demande que ce qui change le résultat (dates du produit, pièces d'usure probables, références manquantes des composants importants, gravité des fonctions), avec un lien vers la case à remplir.
- **Une source, trois usages** : les onglets Vue radar, Vue cycle de vie et Vue cartographie relisent l'onglet Nomenclature, sans copie. L'inventaire du cycle de vie et le radar lisent le même classeur.
- En une seule commande : `python radar.py kicad.csv solidworks.xlsx sbom.cdx.json -o resultats` prépare, puis analyse ; le classeur préparé est rangé dans `resultats/`.

## Indice de pérennité et taux de connaissance

- **L'indice de pérennité** (100 = aucun risque détecté) ne compte que les risques établis. Une donnée manquante ne le baisse plus.
- **Le taux de connaissance** indique la part des données utiles au radar qui sont renseignées ou trouvées. Une nomenclature partielle est une étape normale : un indice élevé avec un taux de connaissance faible signifie « peu de risques connus, car peu de choses connues ».
- Les données à compléter sont listées dans le rapport et dans l'onglet Composants du visualiseur, par ordre d'utilité.

## Règles de saisie

- Une ligne par pièce, composant ou brique logicielle. Seuls Repère, Désignation et Domaine (M, E ou L) sont obligatoires ; une cellule vide signifie « non renseigné ».
- Gravité de la fonction : 1 confort, 2 importante (valeur par défaut), 3 essentielle. Criticité = exposition (0 à 3) × gravité.
- Logiciel : l'identifiant attendu est celui d'[endoflife.date](https://endoflife.date) (debian, python, nodejs, openssl...) avec le numéro de cycle (13, 3.13, 24...).
- Montée de version prévue : « oui » seulement si une mise à jour est réellement organisée (mise à jour à distance, marge mémoire, procédure documentée).
- L'onglet Colonnes détaille chaque colonne ; l'onglet Référentiel liste les règles et leurs recommandations.

## Sources de composants (facultatif)

Sans clé, le statut de cycle de vie des composants électroniques vient de la nomenclature. Avec une clé gratuite Mouser ([mouser.com/api-search](https://www.mouser.com/en/api-search/)) ou DigiKey ([developer.digikey.com](https://developer.digikey.com/)), le radar lit le statut réel chez le distributeur. Déclarer les clés avec `configurer_cles_windows.bat` (variables d'environnement de Windows, jamais dans le kit ni dans un classeur), puis tester avec `verifier_sources_windows.bat`.

## Limites

L'indice suit les progrès d'une même conception ; il ne compare pas des produits différents. Le changement climatique est coté par cinq règles : marge thermique face à la canicule attendue à l'horizon (A4), durée de vie thermique des pièces à durée nominale (A5), source unique sur un site exposé aux aléas climatiques (B6), fonction dépendante d'une infrastructure (électricité, eau, réseau) sans autonomie suffisante face aux coupures liées aux tempêtes, inondations et submersions (C3), fluide ou matériau visé par une réglementation climatique (E1) ; les paramètres climatiques se règlent dans l'onglet Produit. Les familles F à I de l'état de l'art (technologique, économique, psychologique, intentionnelle) ne sont pas encore cotées automatiquement : les traiter en revue de conception, avec le guide d'architecture anti-blocage. Les données des distributeurs et des bases ouvertes peuvent être incomplètes : chaque constat porte sa source, à vérifier avant une décision.

## Références

- Association PPC, état de l'art des causes d'obsolescence (`documentation/causes-obsolescence-etat-de-l-art.pdf`).
- De Fazio F., Bakker C., Flipsen B., Balkenende R. (2021). The Disassembly Map: A new method to enhance design for product repairability. Journal of Cleaner Production, 320, 128552. https://doi.org/10.1016/j.jclepro.2021.128552
- IEC 62402:2019, Obsolescence management.

## Lexique : abréviations et termes techniques

| Terme | Signification | Définition |
|---|---|---|
| **ACV** | Analyse du cycle de vie | Méthode normalisée qui évalue les impacts environnementaux d'un produit sur toutes ses phases, des matières premières à la fin de vie (normes ISO 14040 et 14044). [https://www.iso.org/standard/37456.html](https://www.iso.org/standard/37456.html) |
| **AMDEC** | Analyse des modes de défaillance, de leurs effets et de leur criticité | Méthode qui recense les défaillances possibles d'un produit et les hiérarchise. En anglais : FMEA ou DFMEA pour la conception. |
| **Anonymisation** |  | Traitement irréversible qui rend impossible en pratique l'identification d'une personne : on ne peut ni l'isoler, ni relier ses enregistrements, ni déduire une information sur elle. Les données anonymes sortent du champ du RGPD. [https://cnil.fr/fr/identifier-les-donnees-personnelles](https://cnil.fr/fr/identifier-les-donnees-personnelles) |
| **API** | Application programming interface | Interface qui permet à un programme d'interroger un service. Une clé d'API identifie l'utilisateur auprès de Mouser ou DigiKey. |
| **benchmarking fonctionnel** |  | Comparaison des solutions qui rendent la même fonction dans d'autres usages, par exemple les couteaux d'air de séchage pour dépoussiérer. |
| **Cache** |  | Copie locale des réponses des bases en ligne, valable 7 jours ; elle permet de relancer le radar sans réseau (option --hors-ligne). |
| **CAO** | Conception assistée par ordinateur | Logiciel de modélisation 3D d'un produit (FreeCAD, SolidWorks, Catia, Onshape...). La nomenclature et la vue éclatée en sont extraites. |
| **CC BY-SA 4.0** | Creative Commons Attribution - Partage dans les mêmes conditions | Licence de la documentation : réutilisation et adaptation libres, y compris commerciales, en citant l'auteur et en partageant les adaptations sous la même licence. [https://creativecommons.org/licenses/by-sa/4.0/deed.fr](https://creativecommons.org/licenses/by-sa/4.0/deed.fr) |
| **Classe de trajet** |  | Proposition du GT1 : regroupement de courses par distance et dénivelé, utilisé à la place des paires de stations horodatées pour comparer les équipements sans reconstituer de trajets. |
| **Classeur** |  | Fichier Excel ou LibreOffice Calc fourni dans le kit, qui est la seule source des données d'un produit. Il existe en version d'exemple et en version vierge. |
| **Clé d'usage** |  | Proposition du GT1 : grandeur mesurée (unité de service, unité d'usage, temps calendaire, exposition) qui relie promesse, exigences, preuves, maintenance et coûts. Chaque clé a une définition, un moyen de comptage, une résolution et un responsable. |
| **Constat** |  | Risque d'obsolescence repéré par une règle du radar sur une ligne de nomenclature, avec sa preuve et une recommandation de conception. |
| **Convention d'usage à engagements réciproques** |  | Contrat entre l'opérateur du service et l'usager : performance attendue, conditions d'utilisation, maintenance, remontée des informations, restitution et réaffectation. [https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf](https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf) |
| **Convention de maintien en condition** |  | Proposition du GT1 : contrat entre l'opérateur du service et ses fournisseurs partenaires sur les pièces, la documentation, le diagnostic, les mises à jour et les délais pendant la durée du service. Terme absent du Référentiel PPC v1.0. |
| **coût de non-qualité** |  | Ensemble des coûts causés par les produits non conformes : rebuts, reprises, retours, temps perdu. Il dépasse souvent le coût de l'équipement qui devait l'éviter. |
| **Criticité** |  | Note d'un constat de 0 à 9 : exposition (0 à 3) multipliée par la gravité de la fonction touchée (1 à 3). Critique à partir de 6. |
| **CSV** | Comma-separated values | Fichier texte tabulaire, lisible par un tableur. Les fichiers du kit utilisent le point-virgule comme séparateur pour s'ouvrir directement dans Excel. |
| **Cycle en V** |  | Démarche d'ingénierie qui relie chaque besoin et chaque exigence, à la descente, à l'essai qui le vérifie ou le valide, à la remontée. Dans le référentiel PPC, elle couvre les moments M1 Concevoir et M2 Valider. |
| **deps.dev** | Open Source Insights | Service ouvert de Google qui signale les paquets dépréciés, les avis de sécurité et la date de dernière publication. [https://deps.dev/](https://deps.dev/) |
| **dialogue social et environnemental** |  | Négociation entre direction et représentants du personnel qui intègre les enjeux écologiques (adaptation, emplois, compétences, conditions de travail) et aboutit à un agenda partagé. [https://www.carenews.com/carenews-info/news/dialogue-social-et-environnemental](https://www.carenews.com/carenews-info/news/dialogue-social-et-environnemental) |
| **dialyse verte** |  | Démarche qui réduit l'impact environnemental de la dialyse (eau, énergie, déchets, transports) sans dégrader la sécurité ni la qualité du soin ; portée en France par le groupe Néphrologie verte de la SFNDT. [https://www.utc.fr/wp-content/uploads/sites/28/2022/03/interactionspresse-17-mars-2022-tuto.pdf](https://www.utc.fr/wp-content/uploads/sites/28/2022/03/interactionspresse-17-mars-2022-tuto.pdf) |
| **DMSMS** | Diminishing manufacturing sources and material shortages | Raréfaction des sources de fabrication et pénurie de composants : un fournisseur arrête une référence ou disparaît. |
| **DVT** | Design Validation Test | Essais sur une définition représentative de la série (matériaux, composants) : sécurité, endurance, respect des exigences. Repère de langage industriel : jalon J3 du référentiel PPC. |
| **EFC** | Économie de la fonctionnalité et de la coopération | Modèle économique qui vend une performance d'usage plutôt qu'un bien, en s'appuyant sur la coopération entre acteurs et des engagements réciproques (Christian du Tertre, ATEMIS). [https://journals.openedition.org/sds/2105](https://journals.openedition.org/sds/2105) |
| **électrodialyse** |  | Procédé qui sépare les sels d'une eau à l'aide de membranes et d'un champ électrique ; étudié pour réutiliser l'eau rejetée par l'osmoseur d'un centre de dialyse. |
| **endoflife.date** |  | Base ouverte et gratuite des dates de fin de vie des systèmes, langages et bibliothèques, interrogée par le radar. [https://endoflife.date/](https://endoflife.date/) |
| **EOL** | End of life (fin de vie) | Date à partir de laquelle un logiciel n'est plus maintenu, ou un composant n'est plus fabriqué. [https://endoflife.date/](https://endoflife.date/) |
| **Étape de démontage** |  | Opération qui se termine par le retrait d'une pièce ou d'un sous-ensemble, ou par un changement d'outil. Saisir ou poser un outil n'est pas une étape. |
| **État limite** |  | État à partir duquel un produit ou un composant ne remplit plus sa fonction dans les conditions définies, et qui marque la fin de sa durabilité. [https://standards.iteh.ai/catalog/standards/sist/0701dc5f-3540-4023-abb8-02aad5c842ac/sist-en-45552-2020](https://standards.iteh.ai/catalog/standards/sist/0701dc5f-3540-4023-abb8-02aad5c842ac/sist-en-45552-2020) |
| **EVT** | Engineering Validation Test | Essais de prototypes intégrés qui vérifient que la conception fonctionne. Repère de langage industriel, sans valeur normative : jalon J2 du référentiel PPC. |
| **Famille de causes** |  | Classement des causes d'obsolescence de l'état de l'art PPC, de A (défaillance physique) à I (intentionnelle). Le radar cote les familles A à D. |
| **Fenêtre de rapprochement** |  | Proposition du GT1 : période limitée (la course et quelques jours après la remise) pendant laquelle une course peut être reliée à un usager, pour une finalité précise et sous accès contrôlé. Au delà, la correspondance est détruite. [https://cnil.fr/fr/identifier-les-donnees-personnelles](https://cnil.fr/fr/identifier-les-donnees-personnelles) |
| **financement en royalties** |  | Financement accordé contre un pourcentage du chiffre d'affaires futur, versé pendant une durée fixée ; le dirigeant ne cède ni capital ni pouvoir de décision. [https://www.wedogood.co/](https://www.wedogood.co/) |
| **GT1** | Groupe de travail 1 de l'association PPC | Groupe consacré aux méthodes de conception modulaire, au réemploi et à la réparation. |
| **Hard skills** | Compétences techniques et opérationnelles | Savoir-faire attachés à une activité, avec un niveau requis (découvre, pratique, maîtrise, transmet) et une redondance à garantir. Voir la page Compétences des processus. |
| **Horizon du produit** |  | Date de fin de la durée de vie visée : mise sur le marché plus durée de vie cible. Toute échéance est comparée à cet horizon. |
| **HTML** | HyperText Markup Language | Format des pages web. Les pages du kit s'ouvrent dans n'importe quel navigateur. |
| **IA** | Intelligence artificielle | Ici, un assistant conversationnel ou un modèle local qui prépare des données ou propose des reconceptions. Ses propositions sont toujours vérifiées par un ingénieur. |
| **IEC 62402** | Norme internationale de gestion de l'obsolescence | Norme IEC 62402:2019 qui décrit l'organisation de la gestion de l'obsolescence sur le cycle de vie d'un produit. [https://webstore.iec.ch/en/publication/59531](https://webstore.iec.ch/en/publication/59531) |
| **Indice de pérennité** |  | Note de 0 à 100 calculée par le radar (100 = aucun risque détecté). Elle suit les progrès d'une même conception ; elle ne compare pas des produits différents. |
| **Indice de santé** |  | Part des dernières unités de service d'un équipement marquées d'un drapeau, pondérée par la criticité des indicateurs. Il s'affiche avec la liste des drapeaux qui le composent. |
| **Lean 4R** | Réinventer, Réduire, Rallonger, Recycler | Démarche d'industrialisation de la circularité exposée dans le livre Façonner une industrie circulaire robuste (Fercoq, Bruère, Denu, 2026). [https://editions-ems.fr/boutique/faconner-une-industrie-circulaire-robuste/](https://editions-ems.fr/boutique/faconner-une-industrie-circulaire-robuste/) |
| **LTB** | Last time buy (dernière commande) | Dernière date à laquelle un composant peut être commandé avant l'arrêt de sa fabrication. |
| **Maintenance corrective** |  | Maintenance exécutée après la détection d'une panne, pour remettre le bien en état d'accomplir sa fonction. « Curative » est un terme d'usage, non normalisé. [https://www.inrs.fr/risques/maintenance/definitions.html](https://www.inrs.fr/risques/maintenance/definitions.html) |
| **Maintenance préventive** |  | Maintenance destinée à réduire la probabilité de défaillance. Systématique quand elle suit un nombre défini d'unités d'usage ou un intervalle de temps ; conditionnelle quand elle suit l'état mesuré ; prévisionnelle quand elle s'appuie sur une prévision. [https://www.inrs.fr/risques/maintenance/definitions.html](https://www.inrs.fr/risques/maintenance/definitions.html) |
| **Matrice de santé** |  | Proposition du GT1 : ensemble d'indicateurs calculés à chaque unité de service, corrigés de ce qui est mesuré, comparés à des seuils et rattachés aux identifiants de tous les équipements concernés. |
| **Matrice de traçabilité** |  | Tableau qui relie chaque promesse à ses exigences, chaque exigence à son parent, à sa clé d'usage, à sa preuve, à son diagnostic, à sa maintenance et à sa requalification. |
| **MIT** | Licence du Massachusetts Institute of Technology | Licence libre très permissive appliquée au code des outils : utilisation, modification et redistribution libres, en conservant la mention de licence. [https://opensource.org/license/mit](https://opensource.org/license/mit) |
| **Mode local** |  | Fonctionnement d'un produit connecté sans le service distant du fabricant ; il garantit l'usage après l'arrêt du service. |
| **Modification substantielle** |  | Modification d'un produit qui change ses fonctions prévues, sa conformité aux exigences de sécurité ou son profil de risque, y compris par une mise à jour logicielle. Celui qui la réalise hors du contrôle du fabricant devient fabricant du produit modifié. [https://eur-lex.europa.eu/eli/dir/2024/2853/oj?locale=fr](https://eur-lex.europa.eu/eli/dir/2024/2853/oj?locale=fr) |
| **Montée de version** |  | Mise à jour organisée d'un logiciel embarqué vers une version maintenue, prévue dès la conception (mise à jour à distance, marge mémoire). |
| **Montée en cadence** |  | Augmentation progressive du débit de production ou de remise en état jusqu'au rythme visé, sans perte de qualité ni de service. Jalon J5 du référentiel PPC. |
| **MPN** | Manufacturer part number | Référence du composant chez son fabricant ; elle permet d'interroger les distributeurs sur son cycle de vie. |
| **MPP** | Matière Première Pérenne | Proposition de l'association PPC : reconnaître en comptabilité la matière, stratégique et pérenne, séparément de sa mise en forme, sans l'amortir. [https://institut-rousseau.fr/publications/la-perennite-programmee-circulaire-ppc-une-demarche-systemique-servicielle-pour-une-reindustrialisation-souveraine-competitive-financable-et-creatrice-d-emplois](https://institut-rousseau.fr/publications/la-perennite-programmee-circulaire-ppc-une-demarche-systemique-servicielle-pour-une-reindustrialisation-souveraine-competitive-financable-et-creatrice-d-emplois) |
| **MTBF** | Mean time between failures (temps moyen entre défaillances) | Indicateur de fiabilité : durée moyenne de fonctionnement entre deux pannes. |
| **Nomenclature** | Bill of materials (BOM) | Liste structurée des pièces, composants et logiciels d'un produit, avec leurs quantités. Point de départ des deux outils. |
| **NRND** | Not recommended for new designs | Statut d'un composant encore fabriqué mais déconseillé pour une nouvelle conception : sa fin de vie approche. |
| **Obsolescence** |  | Perte d'usage d'un produit avant la fin de sa durée de vie possible : panne, pièce introuvable, incompatibilité, fin de support logiciel... |
| **Open Repair Alliance** | Open Repair Data Standard | Données ouvertes de réparation collectées par des ateliers de réparation : pannes fréquentes par catégorie de produit. [https://openrepair.org/open-data/](https://openrepair.org/open-data/) |
| **OpenSSF Scorecard** |  | Évaluation ouverte de la maintenance et des pratiques de sécurité des projets open source. [https://scorecard.dev/](https://scorecard.dev/) |
| **Opérateur de production** |  | Personne qui réalise les opérations de fabrication ou de remise en état sur un poste. À distinguer de l'opérateur du service. |
| **Opérateur du service** |  | Acteur qui conserve la propriété de l'actif, vend son usage et s'engage sur la performance auprès de l'usager. À distinguer de l'opérateur de production. [https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf](https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf) |
| **PPC** | Pérennité Programmée Circulaire | Association qui promeut des produits conçus pour durer : conception démontable, vente à l'usage, organisation industrielle circulaire, gestion par composants. [https://www.perennite-programmee-circulaire.org/](https://www.perennite-programmee-circulaire.org/) |
| **Produit reconditionné** |  | Produit d'occasion remis en vente après des tests de toutes ses fonctionnalités et l'effacement des données du précédent utilisateur (Code de la consommation, R122-4). [https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000045185223](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000045185223) |
| **Profil d'usage** |  | Description chiffrée des conditions d'usage sur toute la vie du produit, y compris stockage, transports et interventions, sous forme de distributions plutôt que de pires cas cumulés. En électronique : mission profile. |
| **Pseudonymisation** |  | Remplacement des données directement identifiantes par un alias ou un numéro. Réversible avec des informations supplémentaires : les données restent personnelles et le RGPD s'applique. [https://cnil.fr/fr/identifier-les-donnees-personnelles](https://cnil.fr/fr/identifier-les-donnees-personnelles) |
| **PVT** | Production Validation Test | Validation du procédé de production avec ses moyens réels, avant la montée en cadence. Repère de langage industriel : jalon J4 du référentiel PPC. |
| **Python** |  | Langage de programmation libre dans lequel sont écrits les outils. À installer une fois depuis python.org. [https://www.python.org/downloads/](https://www.python.org/downloads/) |
| **Qualifié comme neuf** |  | Pièce réemployée dont la durée de vie restante couvre la durée prévue du produit et qui passe les mêmes contrôles que le neuf, pour une application précise. [https://webstore.iec.ch/en/publication/75392](https://webstore.iec.ch/en/publication/75392) |
| **Reconception** |  | Modification de la conception pour lever un risque : pièce standard, seconde source, module enfichable, version logicielle maintenue... |
| **Réemploi** |  | Nouvelle utilisation d'un produit ou d'un composant pour le même usage, sans transformation lourde. |
| **Requalification** |  | Contrôles et essais refaits après une intervention ou un changement (pièce, logiciel, procédé), proportionnés à ce qui a changé, avant de remettre le produit en service. |
| **Robustesse** |  | Capacité d'un système à rester stable et viable malgré les fluctuations, grâce à des marges, de la redondance et de la diversité, au prix d'une performance moindre (Olivier Hamant). À distinguer de la fiabilité. [https://www.ens-lyon.fr/actualite/savoirs/antidote-au-culte-de-la-performance-la-robustesse-du-vivant](https://www.ens-lyon.fr/actualite/savoirs/antidote-au-culte-de-la-performance-la-robustesse-du-vivant) |
| **SAV** | Service après-vente | Service qui traite les réclamations, réparations et remplacements. Ses retours renseignent sur les pièces qui cassent le plus souvent. |
| **SBOM** | Software bill of materials | Nomenclature logicielle : liste des systèmes, bibliothèques et versions embarqués dans un produit. |
| **SCIC** | Société coopérative d'intérêt collectif | Coopérative qui associe à son capital plusieurs catégories de parties prenantes (salariés, clients, partenaires, collectivités) ; une part des bénéfices va à des réserves impartageables et le capital ne peut pas être racheté de l'extérieur. [https://www.les-scop.coop/](https://www.les-scop.coop/) |
| **Soft skills** | Compétences comportementales, transversales et humaines | Postures attachées à la situation : moment du cycle de vie, source de pression, mode nominal ou crise. Recherchées dans l'équipe par complémentarité, jamais notées. |
| **Source unique** |  | Pièce ou composant qu'un seul fournisseur peut livrer : son arrêt bloque la production et la réparation. |
| **sourcing fonctionnel** |  | Recherche de fournisseurs d'une fonction (« éliminer la poussière d'une surface polymère ») plutôt que d'un objet (« une machine à laver les lentilles »), y compris dans d'autres industries. [https://www.linkedin.com/pulse/que-suffit-il-4-exemples-une-machine-%C3%A0-laver-63-olaf-de-hemmer-gudme-lw2zf](https://www.linkedin.com/pulse/que-suffit-il-4-exemples-une-machine-%C3%A0-laver-63-olaf-de-hemmer-gudme-lw2zf) |
| **TMA** | Tierce maintenance applicative | Maintenance d'un logiciel confiée à un tiers autre que son éditeur. Possible seulement si la licence et l'accès aux sources, aux outils et aux environnements le permettent. |
| **Unité d'usage** |  | Ce qui consomme la vie d'un composant donné : cycle de charge, insertion, ouverture, heure de fonctionnement. Sert à exprimer exigences, essais, compteurs et intervalles de maintenance. [https://www.inrs.fr/risques/maintenance/definitions.html](https://www.inrs.fr/risques/maintenance/definitions.html) |
| **Unité de service** |  | Ce que l'usager reçoit et ce que l'opérateur du service promet et facture : trajet, kilomètre, heure de disponibilité, cycle de lavage. |
| **Vente à l'usage** |  | Modèle où l'opérateur du service conserve la propriété du produit et vend son usage, avec des engagements réciproques avec l'usager. Une simple location ne suffit pas à en faire une vente à l'usage. [https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf](https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf) |
| **Visualiseur** |  | Page HTML autonome produite par l'outil, à ouvrir dans un navigateur sans connexion internet : cartes, synthèses, filtres et tableaux. |
| **Zone de génie** |  | Ce qui donne de l'énergie à une personne, par opposition à ce qu'elle sait faire mais qui lui en coûte. Déclarée par la personne seule ; sert à proposer la bonne place et un binôme, jamais à classer. |
