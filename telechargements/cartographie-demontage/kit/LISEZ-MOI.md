# Kit cartographie de démontage, PPC GT1

Association pour la Pérennité Programmée Circulaire (PPC), groupe de travail GT1 : conception modulaire, réemploi et réparation.
Version 2.1, novembre 2026 ; kit généré le 12/12/2026. Licence CC BY-SA 4.0 : citer « Association PPC, GT1 » et partager les adaptations sous la même licence.

**Pour commencer, ouvrir `Accueil.html` dans un navigateur.** Sous Windows, double-cliquer sur `lancer_exemple_windows.bat` régénère la carte de l'exemple et ouvre le visualiseur.

Pour qui : équipes de conception (mécanique, électronique, industrialisation), enseignants et étudiants, réparateurs qui veulent objectiver l'accès aux pièces.

## Contenu

| Fichier | Rôle |
|---|---|
| `Accueil.html` | Point d'entrée : liens vers chaque élément et mode d'emploi |
| `PPC-GT1_Cartographie-demontage_Guide_v2.1.pptx` | Guide méthodologique et exercice |
| `PPC-GT1_Cartographie-demontage_Classeur_v2.1.xlsx` | Classeur de saisie rempli avec l'exemple : composants, démontage, liaisons critiques, paramètres |
| `PPC-GT1_Cartographie-demontage_Classeur-vierge_v2.1.xlsx` | Le même classeur, vide, pour son produit |
| `carto_demontage.py` | Générateur open source : lit le classeur, trace les cartes, produit le visualiseur |
| `lancer_exemple_windows.bat` | Lanceur Windows : double-clic pour l'exemple, ou glisser son propre classeur dessus |
| `LISEZ-MOI.pdf` | Ce document, à lire ou imprimer ; `LISEZ-MOI.md` en est la version texte modifiable |
| `prompt_IA.md` | Consignes types pour préparer les données avec un assistant IA (texte modifiable) |
| `exemple_lampe/visualiseur.html` | Résultat du générateur sur l'exemple de la lampe de bureau |

## Chaîne outillée

1. Données d'entrée : nomenclature exportée de la CAO (FreeCAD, Onshape, SolidWorks, Catia...) ou relevée sur produit physique.
2. Saisie dans le classeur (Excel ou LibreOffice Calc). Le classeur est la seule source : la carte n'est jamais dessinée à la main.
3. Génération : `python carto_demontage.py classeur.xlsx -o cartes`
4. Consultation : ouvrir `cartes/visualiseur.html` dans un navigateur.

## Le visualiseur

- Chaque carte s'ouvre ajustée à l'écran. Boutons Pleine largeur, plus et moins pour le zoom ; Ctrl + molette aussi.
- Glisser avec la souris pour se déplacer dans une grande carte.
- Cliquer sur un composant cible dans le panneau de gauche pour le situer sur la carte.
- Comparer : les deux premiers scénarios côte à côte.
- Tableaux : étapes par composant avec écarts, séquences de démontage, liens vers les fichiers générés.

## Fichiers générés à côté du visualiseur

- `carte_<scenario>.mmd` : format Mermaid (texte), à coller dans draw.io (menu Organiser, Insérer, Avancé, Mermaid), GitLab, GitHub, Notion ou Obsidian, ou sur mermaid.live ;
- `carte_<scenario>.svg` et `.png` : rendu Graphviz pour un rapport ; le SVG s'adapte à la taille de la fenêtre ;
- `carte_<scenario>.dot` : source Graphviz ;
- `etapes_par_composant.csv` et `.md` : nombre d'étapes pour atteindre chaque composant, scénarios comparés.

## Installation

- Python 3.9 ou plus récent (https://www.python.org/downloads/ ; sous Windows, cocher « Add python.exe to PATH »), puis `pip install openpyxl`. Le lanceur Windows signale clairement si Python manque.
- Conseillé : Graphviz (https://graphviz.org/download/) pour des cartes nettes et un visualiseur utilisable hors ligne. Sans Graphviz, le visualiseur dessine les cartes avec Mermaid et demande une connexion internet.

## Règles de saisie

Les règles font foi dans le classeur lui-même, en tête de chaque onglet ; `prompt_IA.md` les reprend pour un assistant IA. Les branches indépendantes de la carte peuvent se faire dans n'importe quel ordre : E1, E2 sont des repères, pas un ordre imposé.

## Référence

De Fazio F., Bakker C., Flipsen B., Balkenende R. (2021). The Disassembly Map: A new method to enhance design for product repairability. Journal of Cleaner Production, 320, 128552. https://doi.org/10.1016/j.jclepro.2021.128552

Méthode voisine, centrée sur le procédé plutôt que sur le produit : le laboratoire G-SCOP (Université Grenoble Alpes) modélise les activités de démontage, les évalue selon des critères opérationnels et de durabilité et les croise dans une matrice de corrélation. Elle sert à organiser un poste ou une ligne de démontage ; la cartographie sert à concevoir le produit. Ojeda E., Denu M., David P. (2024). A Method to Analyze Disassembly Processes to Meet Sustainable Goals. SOHOMA 2024, Springer. https://doi.org/10.1007/978-3-031-85316-6_18

## Lexique : abréviations et termes techniques

| Terme | Signification | Définition |
|---|---|---|
| **ACV** | Analyse du cycle de vie | Méthode normalisée qui évalue les impacts environnementaux d'un produit sur toutes ses phases, des matières premières à la fin de vie (normes ISO 14040 et 14044). [https://www.iso.org/standard/37456.html](https://www.iso.org/standard/37456.html) |
| **AMDEC** | Analyse des modes de défaillance, de leurs effets et de leur criticité | Méthode qui recense les défaillances possibles d'un produit et les hiérarchise. En anglais : FMEA ou DFMEA pour la conception. |
| **Anonymisation** |  | Traitement irréversible qui rend impossible en pratique l'identification d'une personne : on ne peut ni l'isoler, ni relier ses enregistrements, ni déduire une information sur elle. Les données anonymes sortent du champ du RGPD. [https://cnil.fr/fr/identifier-les-donnees-personnelles](https://cnil.fr/fr/identifier-les-donnees-personnelles) |
| **benchmarking fonctionnel** |  | Comparaison des solutions qui rendent la même fonction dans d'autres usages, par exemple les couteaux d'air de séchage pour dépoussiérer. |
| **CAO** | Conception assistée par ordinateur | Logiciel de modélisation 3D d'un produit (FreeCAD, SolidWorks, Catia, Onshape...). La nomenclature et la vue éclatée en sont extraites. |
| **CC BY-SA 4.0** | Creative Commons Attribution - Partage dans les mêmes conditions | Licence de la documentation : réutilisation et adaptation libres, y compris commerciales, en citant l'auteur et en partageant les adaptations sous la même licence. [https://creativecommons.org/licenses/by-sa/4.0/deed.fr](https://creativecommons.org/licenses/by-sa/4.0/deed.fr) |
| **Classe de trajet** |  | Proposition du GT1 : regroupement de courses par distance et dénivelé, utilisé à la place des paires de stations horodatées pour comparer les équipements sans reconstituer de trajets. |
| **Classeur** |  | Fichier Excel ou LibreOffice Calc fourni dans le kit, qui est la seule source des données d'un produit. Il existe en version d'exemple et en version vierge. |
| **Clé d'usage** |  | Proposition du GT1 : grandeur mesurée (unité de service, unité d'usage, temps calendaire, exposition) qui relie promesse, exigences, preuves, maintenance et coûts. Chaque clé a une définition, un moyen de comptage, une résolution et un responsable. |
| **Composant cible** |  | Composant prioritaire pour la réparation, le recyclage ou la récupération : forte valeur économique, fort impact environnemental ou défaillance fréquente. Traduit les target components de De Fazio ; on parle aussi de composant critique. |
| **Convention d'usage à engagements réciproques** |  | Contrat entre l'opérateur du service et l'usager : performance attendue, conditions d'utilisation, maintenance, remontée des informations, restitution et réaffectation. [https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf](https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf) |
| **Convention de maintien en condition** |  | Proposition du GT1 : contrat entre l'opérateur du service et ses fournisseurs partenaires sur les pièces, la documentation, le diagnostic, les mises à jour et les délais pendant la durée du service. Terme absent du Référentiel PPC v1.0. |
| **coût de non-qualité** |  | Ensemble des coûts causés par les produits non conformes : rebuts, reprises, retours, temps perdu. Il dépasse souvent le coût de l'équipement qui devait l'éviter. |
| **CSV** | Comma-separated values | Fichier texte tabulaire, lisible par un tableur. Les fichiers du kit utilisent le point-virgule comme séparateur pour s'ouvrir directement dans Excel. |
| **Cycle en V** |  | Démarche d'ingénierie qui relie chaque besoin et chaque exigence, à la descente, à l'essai qui le vérifie ou le valide, à la remontée. Dans le référentiel PPC, elle couvre les moments M1 Concevoir et M2 Valider. |
| **dialogue social et environnemental** |  | Négociation entre direction et représentants du personnel qui intègre les enjeux écologiques (adaptation, emplois, compétences, conditions de travail) et aboutit à un agenda partagé. [https://www.carenews.com/carenews-info/news/dialogue-social-et-environnemental](https://www.carenews.com/carenews-info/news/dialogue-social-et-environnemental) |
| **dialyse verte** |  | Démarche qui réduit l'impact environnemental de la dialyse (eau, énergie, déchets, transports) sans dégrader la sécurité ni la qualité du soin ; portée en France par le groupe Néphrologie verte de la SFNDT. [https://www.utc.fr/wp-content/uploads/sites/28/2022/03/interactionspresse-17-mars-2022-tuto.pdf](https://www.utc.fr/wp-content/uploads/sites/28/2022/03/interactionspresse-17-mars-2022-tuto.pdf) |
| **Disassembly Map** | Cartographie de démontage | Méthode de l'université de technologie de Delft (De Fazio et al., 2021) qui représente le démontage d'un produit et les chemins menant aux composants prioritaires. [https://doi.org/10.1016/j.jclepro.2021.128552](https://doi.org/10.1016/j.jclepro.2021.128552) |
| **draw.io** |  | Logiciel libre de diagrammes, en ligne ou sur ordinateur, qui importe les cartes au format Mermaid pour les retoucher. [https://app.diagrams.net/](https://app.diagrams.net/) |
| **DVT** | Design Validation Test | Essais sur une définition représentative de la série (matériaux, composants) : sécurité, endurance, respect des exigences. Repère de langage industriel : jalon J3 du référentiel PPC. |
| **EFC** | Économie de la fonctionnalité et de la coopération | Modèle économique qui vend une performance d'usage plutôt qu'un bien, en s'appuyant sur la coopération entre acteurs et des engagements réciproques (Christian du Tertre, ATEMIS). [https://journals.openedition.org/sds/2105](https://journals.openedition.org/sds/2105) |
| **électrodialyse** |  | Procédé qui sépare les sels d'une eau à l'aide de membranes et d'un champ électrique ; étudié pour réutiliser l'eau rejetée par l'osmoseur d'un centre de dialyse. |
| **Étape de démontage** |  | Opération qui se termine par le retrait d'une pièce ou d'un sous-ensemble, ou par un changement d'outil. Saisir ou poser un outil n'est pas une étape. |
| **État limite** |  | État à partir duquel un produit ou un composant ne remplit plus sa fonction dans les conditions définies, et qui marque la fin de sa durabilité. [https://standards.iteh.ai/catalog/standards/sist/0701dc5f-3540-4023-abb8-02aad5c842ac/sist-en-45552-2020](https://standards.iteh.ai/catalog/standards/sist/0701dc5f-3540-4023-abb8-02aad5c842ac/sist-en-45552-2020) |
| **EVT** | Engineering Validation Test | Essais de prototypes intégrés qui vérifient que la conception fonctionne. Repère de langage industriel, sans valeur normative : jalon J2 du référentiel PPC. |
| **Fenêtre de rapprochement** |  | Proposition du GT1 : période limitée (la course et quelques jours après la remise) pendant laquelle une course peut être reliée à un usager, pour une finalité précise et sous accès contrôlé. Au delà, la correspondance est détruite. [https://cnil.fr/fr/identifier-les-donnees-personnelles](https://cnil.fr/fr/identifier-les-donnees-personnelles) |
| **financement en royalties** |  | Financement accordé contre un pourcentage du chiffre d'affaires futur, versé pendant une durée fixée ; le dirigeant ne cède ni capital ni pouvoir de décision. [https://www.wedogood.co/](https://www.wedogood.co/) |
| **Graphviz** |  | Logiciel libre de mise en page automatique de graphes, utilisé pour tracer les cartes en SVG et PNG. [https://graphviz.org/](https://graphviz.org/) |
| **GT1** | Groupe de travail 1 de l'association PPC | Groupe consacré aux méthodes de conception modulaire, au réemploi et à la réparation. |
| **Hard skills** | Compétences techniques et opérationnelles | Savoir-faire attachés à une activité, avec un niveau requis (découvre, pratique, maîtrise, transmet) et une redondance à garantir. Voir la page Compétences des processus. |
| **HTML** | HyperText Markup Language | Format des pages web. Les pages du kit s'ouvrent dans n'importe quel navigateur. |
| **IA** | Intelligence artificielle | Ici, un assistant conversationnel ou un modèle local qui prépare des données ou propose des reconceptions. Ses propositions sont toujours vérifiées par un ingénieur. |
| **Indice de santé** |  | Part des dernières unités de service d'un équipement marquées d'un drapeau, pondérée par la criticité des indicateurs. Il s'affiche avec la liste des drapeaux qui le composent. |
| **Lean 4R** | Réinventer, Réduire, Rallonger, Recycler | Démarche d'industrialisation de la circularité exposée dans le livre Façonner une industrie circulaire robuste (Fercoq, Bruère, Denu, 2026). [https://editions-ems.fr/boutique/faconner-une-industrie-circulaire-robuste/](https://editions-ems.fr/boutique/faconner-une-industrie-circulaire-robuste/) |
| **Liaison critique** |  | Liaison entre deux composants qui freine le démontage ou le réemploi (colle, soudure, surmoulage, pièce abîmée au démontage...). |
| **Maintenance corrective** |  | Maintenance exécutée après la détection d'une panne, pour remettre le bien en état d'accomplir sa fonction. « Curative » est un terme d'usage, non normalisé. [https://www.inrs.fr/risques/maintenance/definitions.html](https://www.inrs.fr/risques/maintenance/definitions.html) |
| **Maintenance préventive** |  | Maintenance destinée à réduire la probabilité de défaillance. Systématique quand elle suit un nombre défini d'unités d'usage ou un intervalle de temps ; conditionnelle quand elle suit l'état mesuré ; prévisionnelle quand elle s'appuie sur une prévision. [https://www.inrs.fr/risques/maintenance/definitions.html](https://www.inrs.fr/risques/maintenance/definitions.html) |
| **Matrice de santé** |  | Proposition du GT1 : ensemble d'indicateurs calculés à chaque unité de service, corrigés de ce qui est mesuré, comparés à des seuils et rattachés aux identifiants de tous les équipements concernés. |
| **Matrice de traçabilité** |  | Tableau qui relie chaque promesse à ses exigences, chaque exigence à son parent, à sa clé d'usage, à sa preuve, à son diagnostic, à sa maintenance et à sa requalification. |
| **Mermaid** |  | Format texte libre pour décrire des diagrammes, lu par draw.io, GitLab, GitHub, Notion ou Obsidian. Facile à écrire et à relire par un assistant IA. [https://mermaid.js.org/](https://mermaid.js.org/) |
| **MIT** | Licence du Massachusetts Institute of Technology | Licence libre très permissive appliquée au code des outils : utilisation, modification et redistribution libres, en conservant la mention de licence. [https://opensource.org/license/mit](https://opensource.org/license/mit) |
| **Modification substantielle** |  | Modification d'un produit qui change ses fonctions prévues, sa conformité aux exigences de sécurité ou son profil de risque, y compris par une mise à jour logicielle. Celui qui la réalise hors du contrôle du fabricant devient fabricant du produit modifié. [https://eur-lex.europa.eu/eli/dir/2024/2853/oj?locale=fr](https://eur-lex.europa.eu/eli/dir/2024/2853/oj?locale=fr) |
| **Montée en cadence** |  | Augmentation progressive du débit de production ou de remise en état jusqu'au rythme visé, sans perte de qualité ni de service. Jalon J5 du référentiel PPC. |
| **MPP** | Matière Première Pérenne | Proposition de l'association PPC : reconnaître en comptabilité la matière, stratégique et pérenne, séparément de sa mise en forme, sans l'amortir. [https://institut-rousseau.fr/publications/la-perennite-programmee-circulaire-ppc-une-demarche-systemique-servicielle-pour-une-reindustrialisation-souveraine-competitive-financable-et-creatrice-d-emplois](https://institut-rousseau.fr/publications/la-perennite-programmee-circulaire-ppc-une-demarche-systemique-servicielle-pour-une-reindustrialisation-souveraine-competitive-financable-et-creatrice-d-emplois) |
| **MTBF** | Mean time between failures (temps moyen entre défaillances) | Indicateur de fiabilité : durée moyenne de fonctionnement entre deux pannes. |
| **Nomenclature** | Bill of materials (BOM) | Liste structurée des pièces, composants et logiciels d'un produit, avec leurs quantités. Point de départ des deux outils. |
| **Opérateur de production** |  | Personne qui réalise les opérations de fabrication ou de remise en état sur un poste. À distinguer de l'opérateur du service. |
| **Opérateur du service** |  | Acteur qui conserve la propriété de l'actif, vend son usage et s'engage sur la performance auprès de l'usager. À distinguer de l'opérateur de production. [https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf](https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf) |
| **Pénalité** |  | Difficulté notée sur une étape : manipulation du produit, visibilité réduite, outil spécifique, fixation non réutilisable. |
| **PPC** | Pérennité Programmée Circulaire | Association qui promeut des produits conçus pour durer : conception démontable, vente à l'usage, organisation industrielle circulaire, gestion par composants. [https://www.perennite-programmee-circulaire.org/](https://www.perennite-programmee-circulaire.org/) |
| **Prérequis** |  | Étape qui doit être faite avant une autre parce qu'elle en bloque physiquement l'accès. Plusieurs prérequis forment une relation ET. |
| **Produit reconditionné** |  | Produit d'occasion remis en vente après des tests de toutes ses fonctionnalités et l'effacement des données du précédent utilisateur (Code de la consommation, R122-4). [https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000045185223](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000045185223) |
| **Profil d'usage** |  | Description chiffrée des conditions d'usage sur toute la vie du produit, y compris stockage, transports et interventions, sous forme de distributions plutôt que de pires cas cumulés. En électronique : mission profile. |
| **Pseudonymisation** |  | Remplacement des données directement identifiantes par un alias ou un numéro. Réversible avec des informations supplémentaires : les données restent personnelles et le RGPD s'applique. [https://cnil.fr/fr/identifier-les-donnees-personnelles](https://cnil.fr/fr/identifier-les-donnees-personnelles) |
| **PVT** | Production Validation Test | Validation du procédé de production avec ses moyens réels, avant la montée en cadence. Repère de langage industriel : jalon J4 du référentiel PPC. |
| **Python** |  | Langage de programmation libre dans lequel sont écrits les outils. À installer une fois depuis python.org. [https://www.python.org/downloads/](https://www.python.org/downloads/) |
| **Qualifié comme neuf** |  | Pièce réemployée dont la durée de vie restante couvre la durée prévue du produit et qui passe les mêmes contrôles que le neuf, pour une application précise. [https://webstore.iec.ch/en/publication/75392](https://webstore.iec.ch/en/publication/75392) |
| **Reconception** |  | Modification de la conception pour lever un risque : pièce standard, seconde source, module enfichable, version logicielle maintenue... |
| **Réemploi** |  | Nouvelle utilisation d'un produit ou d'un composant pour le même usage, sans transformation lourde. |
| **Relation ET** |  | Sur la carte, symbole & : l'étape suivante n'est possible qu'après toutes les branches qui y arrivent. |
| **Requalification** |  | Contrôles et essais refaits après une intervention ou un changement (pièce, logiciel, procédé), proportionnés à ce qui a changé, avant de remettre le produit en service. |
| **Robustesse** |  | Capacité d'un système à rester stable et viable malgré les fluctuations, grâce à des marges, de la redondance et de la diversité, au prix d'une performance moindre (Olivier Hamant). À distinguer de la fiabilité. [https://www.ens-lyon.fr/actualite/savoirs/antidote-au-culte-de-la-performance-la-robustesse-du-vivant](https://www.ens-lyon.fr/actualite/savoirs/antidote-au-culte-de-la-performance-la-robustesse-du-vivant) |
| **SAV** | Service après-vente | Service qui traite les réclamations, réparations et remplacements. Ses retours renseignent sur les pièces qui cassent le plus souvent. |
| **Scénario** |  | Variante de conception saisie dans l'onglet Démontage (Actuel, Amélioré...) ; le générateur trace une carte par scénario et compare leurs étapes. |
| **SCIC** | Société coopérative d'intérêt collectif | Coopérative qui associe à son capital plusieurs catégories de parties prenantes (salariés, clients, partenaires, collectivités) ; une part des bénéfices va à des réserves impartageables et le capital ne peut pas être racheté de l'extérieur. [https://www.les-scop.coop/](https://www.les-scop.coop/) |
| **Soft skills** | Compétences comportementales, transversales et humaines | Postures attachées à la situation : moment du cycle de vie, source de pression, mode nominal ou crise. Recherchées dans l'équipe par complémentarité, jamais notées. |
| **sourcing fonctionnel** |  | Recherche de fournisseurs d'une fonction (« éliminer la poussière d'une surface polymère ») plutôt que d'un objet (« une machine à laver les lentilles »), y compris dans d'autres industries. [https://www.linkedin.com/pulse/que-suffit-il-4-exemples-une-machine-%C3%A0-laver-63-olaf-de-hemmer-gudme-lw2zf](https://www.linkedin.com/pulse/que-suffit-il-4-exemples-une-machine-%C3%A0-laver-63-olaf-de-hemmer-gudme-lw2zf) |
| **SVG** | Scalable Vector Graphics | Format d'image vectorielle, net à toutes les échelles et retouchable dans Inkscape, draw.io ou Penpot. |
| **TMA** | Tierce maintenance applicative | Maintenance d'un logiciel confiée à un tiers autre que son éditeur. Possible seulement si la licence et l'accès aux sources, aux outils et aux environnements le permettent. |
| **Unité d'usage** |  | Ce qui consomme la vie d'un composant donné : cycle de charge, insertion, ouverture, heure de fonctionnement. Sert à exprimer exigences, essais, compteurs et intervalles de maintenance. [https://www.inrs.fr/risques/maintenance/definitions.html](https://www.inrs.fr/risques/maintenance/definitions.html) |
| **Unité de service** |  | Ce que l'usager reçoit et ce que l'opérateur du service promet et facture : trajet, kilomètre, heure de disponibilité, cycle de lavage. |
| **Vente à l'usage** |  | Modèle où l'opérateur du service conserve la propriété du produit et vend son usage, avec des engagements réciproques avec l'usager. Une simple location ne suffit pas à en faire une vente à l'usage. [https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf](https://www.perennite-programmee-circulaire.org/documents/referentiels/referentiel-ppc/2026-09-29_Referentiel-PPC_v1.0.pdf) |
| **Visualiseur** |  | Page HTML autonome produite par l'outil, à ouvrir dans un navigateur sans connexion internet : cartes, synthèses, filtres et tableaux. |
| **Zone de génie** |  | Ce qui donne de l'énergie à une personne, par opposition à ce qu'elle sait faire mais qui lui en coûte. Déclarée par la personne seule ; sert à proposer la bonne place et un binôme, jamais à classer. |
