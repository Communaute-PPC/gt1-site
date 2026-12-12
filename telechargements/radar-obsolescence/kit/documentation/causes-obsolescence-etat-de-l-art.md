# Causes d'obsolescence : état de l'art, études et outils de détection

Projet PPC : conception pérenne (mécanique, électronique, logiciel)
Version 1.1, novembre 2026 (sources revérifiées le 6 novembre 2026, voir le [journal de vérification](journal-verification-sources.md))

---

## Synthèse

- **La littérature académique converge vers une distinction en deux axes** : l'obsolescence par perte de **disponibilité** (on ne peut plus obtenir le produit, la pièce, le service) et par perte d'**adéquation** (le produit fonctionne mais ne répond plus au besoin). La revue de 188 articles (1993-2023) de [Liu & Zolghadri, Research in Engineering Design, 2026](http://link.springer.com/article/10.1007/s00163-026-00470-8) structure le domaine autour de ces deux notions.
- **Les taxonomies classiques** (Packard 1960, Cooper 2010, rapport européen [Eionet ETC/WMGE 3/2020](https://www.eionet.europa.eu/etcs/etc-wmge/products/etc-wmge-reports/electronics-and-obsolescence-in-a-circular-economy)) distinguent obsolescence **absolue** (le produit ne fonctionne plus : usure, panne, incompatibilité) et **relative** (le produit fonctionne mais est remplacé : psychologique, économique, technologique).
- **Les trois domaines sont très inégalement outillés** :
  - **Électronique** : très mature (normes IEC 62402, J-STD-048, bases commerciales de cycle de vie des composants, prévision DMSMS).
  - **Logiciel** : en forte progression (endoflife.date, SBOM, OpenSSF Scorecard, Cyber Resilience Act), mais la dépendance au cloud reste peu outillée.
  - **Mécanique** : la plus pauvre en outils dédiés à l'obsolescence. Elle s'appuie sur la fiabilité (NPRD, NSWC, Weibull), les tests de durabilité (JRC, EN 45552) et les données de réparation (Open Repair Alliance).
- **Opportunité pour PPC** : il n'existe pas, à notre connaissance, d'outil libre qui croise une nomenclature mécanique + électronique + logicielle avec des signaux d'obsolescence. C'est un prolongement naturel de l'outil Disassembly Map.

---

## 1. Cadre conceptuel : les taxonomies existantes

### 1.1 Taxonomies de référence

| Auteur / source | Catégories | Intérêt pour PPC |
|---|---|---|
| Packard (1960), repris par [Sierra-Fontalvo et al., Heliyon 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10665736/) | Fonction (remplacé par mieux), qualité (conçu pour casser), désirabilité (style) | Base historique |
| Cooper (2010), repris dans [Heliyon 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10665736/) | Absolue (usure, panne, absence de pièces) / relative (psychologique, économique, technologique) | Distinction la plus utilisée |
| [Eionet ETC/WMGE 2020](https://www.eionet.europa.eu/etcs/etc-wmge/products/etc-wmge-reports/electronics-and-obsolescence-in-a-circular-economy/@@download/file/ETC-WMGE_Electronics%20and%20obsolescence%20in%20CE_final.pdf) | Absolue (mécanique, incompatibilité), relative (psychologique, économique, technologique), prématurée / programmée | Compare durée réelle, durée conçue et durée souhaitée |
| Amoah, Proske (cités dans [Heliyon 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10665736/)) | Involontaire / volontaire / attendue / inattendue ; acceptée (pression coût/délai) / obligatoire (réglementaire) | Utile pour qualifier l'intention et la prévisibilité |
| Industrie électronique (DMSMS) | Diminishing Manufacturing Sources and Material Shortages : disparition des sources et des matières | Approche « supply chain », très outillée |
| [Liu & Zolghadri 2026](http://link.springer.com/article/10.1007/s00163-026-00470-8) | Disponibilité / adéquation ; 7 thèmes de gestion : management général, mise à niveau et remplacement, atténuation, surveillance, prévision, refonte de conception, impacts | Cadre le plus récent et le plus complet |

### 1.2 Une étude clé qui relie conception et types d'obsolescence

[Sierra-Fontalvo, Ruiz-Pastor, Gonzalez-Quiroga & Mesa, Journal of Cleaner Production 475, 2024](https://repositori.uji.es/server/api/core/bitstreams/84d52fae-8a56-481f-ab85-010a5a8b40a1/content) ont fait évaluer par 26 experts environ 21 attributs de conception, selon leur influence sur six types d'obsolescence. Quelques résultats notables (note sur 5) :

- **Possibilité de mise à jour logicielle** : 4,85 sur l'obsolescence technologique, 4,73 sur la fonctionnelle et sur la programmée. C'est l'attribut le plus influent.
- **Compatibilité** : 4,69 sur l'obsolescence fonctionnelle, 4,15 sur la DMSMS.
- **Choix des matériaux** (4,31) et **diversification de la chaîne d'approvisionnement** (4,19) : les attributs les plus liés à la DMSMS.
- **Esthétique** (4,88) et **désirabilité sociale** (4,65) : les attributs les plus liés à l'obsolescence psychologique.
- **Démontabilité** : 3,35 au maximum. Les experts lui donnent moins de poids qu'à la réparabilité ou à la fiabilité, ce qui est intéressant à mettre en regard des travaux PPC sur la Disassembly Map.

> Cette matrice « attributs de conception × types d'obsolescence » peut servir de base directe à une grille d'évaluation PPC.

---

## 2. Proposition : vos causes réorganisées en familles

Les causes que vous avez listées se regroupent en 9 familles. Chaque famille est rattachée à un ou plusieurs domaines (M = mécanique, E = électronique, L = logiciel) et associée à ses signaux précoces et à des outils de détection.

| Famille | Vos causes | Domaine | Signaux précoces | Outils / sources de détection |
|---|---|---|---|---|
| **A. Défaillance physique** (absolue) | Casse, panne, usure, produit jeune et non mature | M, E | Taux de retour, garanties, données de réparation, modes de défaillance (AMDEC) | Données Open Repair / RepairMonitor, FIDES, NPRD/NSWC, essais JRC / EN 45552 |
| **B. Disponibilité / approvisionnement** (DMSMS) | Rupture d'approvisionnement, évolution des technologies de gravure, monopole, consolidation du marché, faillite, fragilité financière | E surtout, M (pièces détachées), L (fournisseur) | Avis d'arrêt de produit (PCN/PDN), nombre de sources, statut de cycle de vie, santé financière des fournisseurs | J-STD-048, Z2Data, SiliconExpert, Nexar/Octopart, IEC 62402 |
| **C. Compatibilité / interopérabilité** | Incompatibilité, connectivité, évolution des standards | E, L, M (interfaces, consommables) | Fin de vie de protocoles, d'OS ou d'API, abandon de formats | endoflife.date, veille sur les normes, analyse des dépendances |
| **D. Sécurité et support logiciel** | Cybersécurité, fin des mises à jour, dépendance au cloud | L, E | Date de fin de support, CVE non corrigées, dépendances abandonnées, architecture « cloud only » | SBOM + Dependency-Track, OpenSSF Scorecard, endoflife.date, CRA |
| **E. Réglementaire** | Changement réglementaire | M, E, L | Substances SVHC candidates (REACH), révision de RoHS, actes délégués d'écoconception | Veille ECHA / RoHS, ESPR, Z2Data (conformité) |
| **F. Technologique / performance** | Évolution technologique, innovation de rupture, miniaturisation, consommation électrique, énergie | E, L, M | Feuilles de route technologiques, écart de performance ou de consommation avec l'état de l'art | Veille technologique, brevets, étiquette énergie |
| **G. Économique** | Prix, coût de réparation, coût énergétique | M, E, L | Ratio coût de réparation / prix neuf, prix des pièces | Indice de durabilité / réparabilité, ADEME |
| **H. Psychologique / sociale** | Mode, influence, évolution d'usage, conflit d'usage | Transverse | Cycle de renouvellement des gammes, marketing | Enquêtes consommateurs (UBA, Eionet, ADEME) |
| **I. Intentionnelle** (programmée) | Transverse aux familles A à H | Transverse | Verrouillage logiciel, appairage des pièces, pièces non standard | Code de la consommation L441-2, enquêtes HOP |

**Famille J, ajoutée le 4 décembre 2026 : la matière.** Les neuf familles parlent de ce qui rend le produit inutilisable avant l'heure ; la famille J lit ce qui rend sa matière inutilisable après : J1 perte à l'usage, J2 mélange irréversible, J3 transformation sans retour, J4 retour plus lent que l'usage, J5 matière critique non accessible (règlement (UE) 2024/1252). Elle se lit à partir de la nomenclature, quand chaque ligne porte sa matière et sa nuance ; elle n'est pas encore détectée automatiquement. Un indice de pérennité élevé ne dit pas que la matière revient : un thermodurcissable dure, et résiste aussi à ce qui permettrait de le défaire. D'où un second repère à lire à côté de l'indice : la part réversée estimée du produit (page « Estimer la part réversée » du site du GT1). Proposition issue de la réversibilité de la matière (rev.rsible.org).

Deux remarques :

- **Le « produit jeune et non mature »** relève à la fois de la famille A (défauts de jeunesse) et de la famille B (fragilité de la start-up ou de la technologie). L'étude du Parlement européen (section 3.2) montre que 41 % des produits numériques arrêtés le sont dans leurs cinq premières années.
- **La consolidation du marché, le monopole et la faillite** sont documentés dans les cas d'arrêt de services numériques (acquisitions, pivots stratégiques, insolvabilité). Ils sont aussi bien connus en électronique, où une acquisition entraîne souvent une rationalisation du catalogue et l'arrêt de références.

---

## 3. Études par domaine

### 3.1 Études transverses (consommateurs, cycle de vie)

- **Rapport [Eionet ETC/WMGE 3/2020](https://www.eionet.europa.eu/etcs/etc-wmge/products/etc-wmge-reports/electronics-and-obsolescence-in-a-circular-economy/@@download/file/ETC-WMGE_Electronics%20and%20obsolescence%20in%20CE_final.pdf)**, « Electronic products and obsolescence in a circular economy ». Données chiffrées par produit :
  - **Smartphones** : 47 % sont remplacés par envie du dernier modèle et 40 % parce qu'ils ne fonctionnent plus. Les problèmes de batterie (42 %) et de système d'exploitation (14 %) dominent.
  - **Lave-linge** : 84 % sont remplacés après une panne. Les principales défaillances touchent l'électronique (14 %) et les amortisseurs et roulements (13,8 %). En France, la durée de première utilisation est passée de 10 à 7 ans entre 2010 et 2018.
  - **Téléviseurs** : plus de 60 % des téléviseurs plats remplacés en Allemagne en 2012 fonctionnaient encore.
- **[UBA / Öko-Institut (Prakash et al.), Texte 11/2016](https://www.umweltbundesamt.de/publikationen/einfluss-der-nutzungsdauer-von-produkten-auf-ihre-1)**. C'est l'étude allemande de référence. Elle distingue les obsolescences matérielle, fonctionnelle, psychologique et économique, et conclut qu'il n'existe pas de cause principale unique mais un phénomène complexe. Elle confirme aussi la baisse de la durée de première utilisation pour la plupart des groupes de produits.
- **[ADEME, Étude sur la durée de vie des EEE (2012)](https://librairie.ademe.fr/economie-circulaire-et-dechets/3516-etude-sur-la-duree-de-vie-des-equipements-electriques-et-electroniques.html)** et ses [évaluations de l'allongement de la durée d'usage](https://librairie.ademe.fr/economie-circulaire-et-dechets/125-126-evaluation-environnementale-et-economique-de-l-allongement-de-la-duree-d-usage-de-biens-d-equipements.html).
- **[EEB, Coolproducts don't cost the Earth (2019)](https://eeb.org/en/library/coolproducts-report/)** : impact climatique de la courte durée de vie des smartphones, ordinateurs portables, lave-linge et aspirateurs.
- **HOP (Halte à l'Obsolescence Programmée)** : rapports d'enquête sectoriels, par exemple sur les [imprimantes](https://www.halteobsolescence.org/wp-content/uploads/2017/09/Rapport-HOP.pdf). Le [rapport d'activité 2025](https://www.halteobsolescence.org/wp-content/uploads/2026/04/Rapport-dactivite-2025_HOP.pdf) défend l'idée que l'obsolescence résulte de choix de conception, de marketing et d'organisation des marchés.
- **Communauté académique PLATE** (Product Lifetimes And The Environment) : conférence biennale de référence (actes [Delft 2017](https://ebooks.iospress.nl/pdf/doi/10.3233/978-1-61499-820-4-5)). La prochaine édition se tiendra [à Lund, du 28 juin au 1er juillet 2027](https://www.iiiee.lu.se/article/iiiee-host-2027-plate-conference-product-lifetimes-and-sustainability). C'est un lieu pertinent pour présenter les travaux PPC.

### 3.2 Logiciel et services numériques

- **[Gineikyte-Kanclere, Eggert & Sadauskaite (Visionary Analytics), « The Discontinuation of Digital Products and Services : Issues at Stake and Possible Solutions », étude pour le Parlement européen, septembre 2026](https://www.europarl.europa.eu/RegData/etudes/STUD/2026/772658/ECTI_STU%282026%29772658_EN.pdf)**. Étude très récente qui analyse 83 cas d'arrêt :
  - **Scénarios d'arrêt** : arrêt de l'infrastructure serveur (51 %), fin de support ou incompatibilité (24 %), retrait d'une dépendance technique essentielle entraînant une perte de fonction, ou « bricking » (13 %), dépréciation d'une couche pour développeurs (7 %), retrait d'une licence ou d'une activation (5 %).
  - **Causes** : échec commercial, pivot stratégique, acquisition, insolvabilité, décision réglementaire ou judiciaire, incident de sécurité.
  - **Âge à l'arrêt** : 8 ans en médiane, et 41 % des produits arrêtés dans les cinq premières années (18 % entre 0 et 2 ans, 24 % entre 3 et 5 ans).
  - **Recommandation** : préavis minimal de six mois, « sortie technique ordonnée » et déclaration de fin de vie standardisée avant l'achat (durée de support, préavis, fonctions hors ligne, données, export, remboursement).
- **[Humphries, Stanford, « You Bought It, They Bricked It »](https://www-cs.stanford.edu/~jhumphri/documents/you-bought-it-they-bricked-it.pdf)**. L'article montre que l'arrêt du support et l'impossibilité d'utiliser l'appareil sont deux décisions distinctes. Exemples : Spotify Car Thing, Revolv (Nest), Belkin Wemo, bornes Apple AirPort. Remèdes proposés : préserver le fonctionnement local, publier une interface stable, transférer la confiance à un contrôleur choisi par le propriétaire. Ce sont de très bonnes pratiques d'architecture pour PPC.
- **Information sur la durée de support** : la [FTC (États-Unis, novembre 2024)](https://www.ftc.gov/news-events/news/press-releases/2024/11/smart-products-surveyed-fail-provide-consumers-information-how-long-companies-will-provide-software) a examiné 184 produits connectés ; 88,6 % des pages produits n'indiquaient pas la durée des mises à jour logicielles.
- **Débat européen sur les services arrêtés** : l'initiative citoyenne « Stop Destroying Videogames » a recueilli 1 294 188 signatures valides. Dans sa [réponse du 16 juin 2026 (C(2026) 4110)](https://citizens-initiative.europa.eu/document/download/75d642bc-6ff5-4713-b1cf-14f4aaf15869_en?filename=C_2026_4110_EN.pdf), la Commission ne propose pas de loi mais envisage un code de conduite volontaire d'ici fin 2026.
- **[Miller et al., ICSE 2025](https://cmustrudel.github.io/papers/icse2025abandonment.pdf)**, abandon de dépendances npm :
  - 15 % des 28 100 paquets npm très utilisés étudiés ont été abandonnés entre 2015 et 2020.
  - Seuls 18 % des projets exposés ont retiré la dépendance abandonnée, avec un délai moyen de 13,5 mois.
  - L'article détaille des signaux de détection automatisables : dépôt archivé, badge « no maintenance intended », mots-clés dans le README, deux ans sans activité après une période active.
- **Statistiques endoflife.date** ([OSSEVA, octobre 2026](https://www.osseva.io/research/open-source-eol-statistics)) : 9 234 versions de 486 produits sont suivies et 79 % sont déjà en fin de vie. La médiane entre la sortie d'une version et sa fin de vie est de 14,1 mois.
- **France** :
  - [Étude ADEME-Arcep (2022), note de synthèse](https://www.arcep.fr/uploads/tx_gspublication/etude-numerique-environnement-ademe-arcep-note-synthese_janv2022.pdf) : les terminaux représentent 65 à 90 % de l'impact environnemental du numérique selon l'indicateur, et 79 % de son empreinte carbone, d'où l'enjeu de l'obsolescence logicielle.
  - [Loi REEN n° 2021-1485](https://www.vie-publique.fr/loi/278056-loi-15-novembre2021-reen-reduire-empreinte-environnementale-du-numerique) : interdit de restreindre, au-delà de 2 ans, l'installation des logiciels ou systèmes d'exploitation de son choix, interdit les techniques qui empêchent de restaurer les fonctions d'un appareil réparé ou reconditionné hors circuit agréé, et impose une information sur chaque mise à jour.
  - [Référentiel général d'écoconception de services numériques (critère 2.2)](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/2.2/) : vérifier que le service reste utilisable sur d'anciens terminaux.
  - [Rapport Arcep « Pour un numérique soutenable »](https://www.arcep.fr/uploads/tx_gspublication/rapport-pour-un-numerique-soutenable_dec2020.pdf) : l'open source y est présenté comme une piste prioritaire contre l'obsolescence logicielle.

### 3.3 Électronique (composants, DMSMS)

- **Peter Sandborn / CALCE (Université du Maryland)** : référence académique sur la prévision et le coût de l'obsolescence des composants. Son outil **MOCA** ([article](http://escml.umd.edu/Papers/DSP%20Journal%20Article.pdf)) optimise les dates de refonte de conception à partir de la nomenclature, des dates d'obsolescence prévues et du calendrier de production. CALCE propose aussi une [formation dédiée](https://calce.umd.edu/electronic-part-obsolescence-forecasting-mitigation-and-management).
- **Méthodes de prévision** recensées par [Liu & Zolghadri 2026](http://link.springer.com/article/10.1007/s00163-026-00470-8) :
  - modèles de courbe de cycle de vie gaussienne, chaînes de Markov, Weibull, régression ;
  - apprentissage automatique (forêts aléatoires, réseaux de neurones, SVM) à partir des dates de dernière commande et de dernière livraison.
  - Limite majeure : la qualité et la disponibilité des données.
- **Tension sur les nœuds de gravure matures** : l'affaire Nexperia illustre l'exposition de l'automobile européenne aux composants discrets et aux nœuds matures ([EE Times](https://www.eetimes.com/is-europe-securing-the-wrong-chips/)). Une note d'achat de la plateforme commerciale IC-Online signale la fermeture ou la conversion de lignes 150 et 200 mm, qui réduit la capacité pour la logique standard et les composants discrets ([IC-Online, octobre 2026](https://www.ic-online.com/fr/blog/post/october-2026-semiconductor-allocation-notes-for-oem-buyers-allocation-sensitive-lines-and-rfq-priori)) ; source commerciale, à confirmer par une source indépendante.
- **Programmes de longévité des fabricants** : certains fabricants publient des engagements de disponibilité. Par exemple, NXP garantit 10 ou 15 ans à partir du lancement pour les références de sa [liste publique](https://www.nxp.com/products/nxp-product-information/nxp-product-programs/product-longevity:PRDCT_LONGEVITY_HM). Choisir ces références est une bonne pratique de conception pérenne. Les programmes équivalents d'autres fabricants n'ont pas été vérifiés ici.
- **Réglementation comme cause** : RoHS, REACH et TSCA rendent obsolètes certains composants ([CNX Technical](https://cnxtechnical.com/wp-content/uploads/2025/04/Step-5_Legislation_Rev-1e.pdf)). D'après [Z2Data](https://www.z2data.com/insights/understanding-obsolescence-in-the-electronics-industry/), une refonte de conception déclenchée par l'obsolescence d'une pièce coûte entre 20 000 et 2 millions de dollars (estimation d'un éditeur commercial).

### 3.4 Mécanique

L'obsolescence mécanique est surtout documentée sous l'angle de la **fiabilité et de la durabilité**, et rarement sous celui de l'obsolescence en tant que telle.

- **Études du JRC (Commission européenne)** : méthodes d'évaluation de la durabilité appliquées aux [lave-linge](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC114329/jrc114329_task_3_durability_final_v3.0.pdf) et aux [aspirateurs](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC96942/lb-na-27512-en-n_.pdf). Elles identifient les composants critiques (roulements, amortisseurs, charbons, moteurs, flexibles) et proposent des essais d'endurance, comme les 500 heures moteur pour un aspirateur.
- **Données de défaillance** compilées par [Eionet](https://www.eionet.europa.eu/etcs/etc-wmge/products/etc-wmge-reports/electronics-and-obsolescence-in-a-circular-economy/@@download/file/ETC-WMGE_Electronics%20and%20obsolescence%20in%20CE_final.pdf) :
  - lave-linge : amortisseurs et roulements (13,8 %), portes, charbons ;
  - aspirateurs : flexibles fendus (7 à 15 % des pannes), courroies, câbles.
- **Bases de fiabilité mécanique** : **NPRD** (Nonelectronic Parts Reliability Data, Quanterion) et **NSWC Handbook** (prédiction de fiabilité des équipements mécaniques), décrits par [Quanterion](https://www.quanterion.com/making-sense-out-of-the-reliability-prediction-business-mil-hdbk-217-bellcore-rdf-2000-prism/) et le [Reliability Space handbook](https://handbook.reliability.space/en/latest/mechanical/handbook/reliability_prediction/data_sources_methods.html).
- **Pièces détachées et impression 3D (France)** : l'[article L111-4 du code de la consommation](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044330854) impose d'informer sur la disponibilité des pièces détachées et de les livrer en 15 jours ouvrables. Il prévoit aussi que, pour certaines catégories fixées par décret, le fabricant fournisse le plan d'impression 3D d'une pièce devenue indisponible, sous réserve de la propriété intellectuelle. Un [projet de décret notifié à la Commission européenne](https://technical-regulation-information-system.ec.europa.eu/fr/notification/28004/text/D/FR) vise 15 catégories (électroménager, luminaires, ameublement, outils, vélos à assistance électrique, voitures, téléphones, ordinateurs portables, consoles…). Il s'appliquerait aux modèles mis sur le marché à partir du 1er janvier 2027 ; son adoption définitive reste à vérifier.
- **Ce qui manque** : aucune base publique ne recense l'arrêt de pièces mécaniques (roulements, joints, engrenages, pièces plastiques moulées spécifiques). La disparition d'un moule ou d'un fournisseur de pièce spécifique est pourtant une cause majeure d'obsolescence par absence de pièces détachées.

---

## 4. Normes et réglementation

| Texte | Objet | Domaine |
|---|---|---|
| [IEC 62402:2019](https://webstore.iec.ch/en/publication/59531) (EN IEC 62402, [DIN 2025](https://www.dinmedia.de/en/standard/din-en-iec-62402/384067841)) | Exigences et lignes directrices de gestion de l'obsolescence sur tout le cycle de vie | Transverse |
| [VDI 2882 (2018)](https://www.vdi.de/en/home/vdi-standards/details/vdi-2882-obsolescence-management-from-the-perspective-of-users-and-operators) | Gestion de l'obsolescence du point de vue des utilisateurs et des exploitants | Transverse / industriel |
| [J-STD-048A (JEDEC/IPC/ECIA, décembre 2025)](https://www.jedec.org/standards-documents/docs/j-std-048) | Notification d'arrêt de produit (remplace JESD48) | E |
| [EN 45552:2020](https://www.nen.nl/en/nen-en-45552-2020-en-269283) (série EN 4555x) | Méthode générale d'évaluation de la durabilité et de la fiabilité des produits liés à l'énergie | M, E |
| [EN 45554:2020](https://www.nen.nl/en/nen-en-45554-2020-en-270440) | Méthodes générales d'évaluation de la capacité à être réparé, réutilisé et mis à niveau ; base des indices de réparabilité européens | M, E |
| [Guide FIDES 2022](https://www.fides-reliability.org/) (IMDR, France) | Prédiction de fiabilité électronique fondée sur la physique des défaillances | E |
| [Règlement ESPR 2024/1781 et passeport numérique de produit](https://single-market-economy.ec.europa.eu/single-market/digital-product-passport_en) | Exigences d'écoconception, informations de réparation et de composition | Transverse |
| [Écoconception smartphones et tablettes](https://energy-efficient-products.ec.europa.eu/product-list/smartphones-and-tablets_en) (depuis le 20 juin 2025) | Pièces détachées, mises à jour du système d'exploitation, interdiction des mises à jour qui dégradent le produit | M, E, L |
| [Directive « droit à la réparation » 2024/1799](https://eur-lex.europa.eu/eli/dir/2024/1799/oj) | Obligation de réparer pour les fabricants des biens de l'annexe II (électroménager, écrans, téléphones, tablettes, serveurs, batteries de moyens de transport légers…) ; interdiction, pour ces biens, des obstacles contractuels, matériels et logiciels à la réparation (article 5(6)) ; application au 31 juillet 2026 | M, E, L |
| [Directives 2019/770 et 2019/771](https://eur-lex.europa.eu/eli/dir/2019/771/oj) (transposées en France par l'ordonnance 2021-1247) | Obligation de fournir les mises à jour nécessaires à la conformité pendant la durée raisonnablement attendue | L |
| [Cyber Resilience Act](https://www.bsi.bund.de/EN/Themen/Unternehmen-und-Organisationen/Informationen-und-Empfehlungen/Cyber_Resilience_Act/cyber_resilience_act_node.html) (application complète [le 11 décembre 2027](https://www.lewissilkin.com/insights/2026/07/31/eu-cyber-resilience-act-guidance-now-out-heres-what-you-need-to-know-102nfex)) | Gestion des vulnérabilités pendant une période de support d'au moins 5 ans, sauf durée d'usage attendue plus courte (article 13(8)) ; date de fin indiquée à l'achat ; signalement des vulnérabilités exploitées depuis le 11 septembre 2026 | L, E |
| [Indice de durabilité (France)](https://www.economie.gouv.fr/particuliers/mes-droits-conso/bien-consommer/tout-savoir-sur-lindice-de-durabilite) | Fiabilité, robustesse, réparabilité ; téléviseurs et lave-linge depuis 2025 | M, E |
| [Loi REEN 2021-1485](https://www.vie-publique.fr/loi/278056-loi-15-novembre2021-reen-reduire-empreinte-environnementale-du-numerique) | Libre installation de logiciels après 2 ans ; pas de blocage des appareils réparés hors circuit agréé ; information sur les mises à jour | L |
| Code de la consommation, L111-6 (loi AGEC) | Information sur la durée de fourniture des mises à jour | L |
| [Code de la consommation, L111-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044330854) | Information et délai de fourniture des pièces détachées ; plans d'impression 3D (décret en projet) | M, E |
| [Code de la consommation, L441-2](https://www.defense-des-consommateurs.fr/pratiques-commerciales-trompeuses/obsolescence-programmee-delit-et-recours) | Délit d'obsolescence programmée, y compris par des techniques logicielles | Transverse |

Association professionnelle : l'**IIOM** (International Institute of Obsolescence Management, issu du Component Obsolescence Group britannique) publie des bonnes pratiques ; voir son [Members' Handbook](https://www.theiiom.org/common/Uploaded%20files/Handbooks%20and%20member%20docs/Members%20Handbook%20v8.01.pdf).

---

## 5. Bases de données et outils de détection

### 5.1 Logiciel

| Outil / base | Type | Ce qu'il détecte |
|---|---|---|
| [endoflife.date](https://endoflife.date/) | Base ouverte avec API (489 produits suivis début novembre 2026) | Dates de fin de vie des OS, langages, frameworks et bases de données |
| [OSV.dev](https://osv.dev/) | Base ouverte de vulnérabilités avec API, agrège GitHub Advisories, PyPA, RustSec, distributions Linux… | Vulnérabilités connues par paquet et version ; son scanner lit les SBOM CycloneDX et SPDX |
| [OWASP Dependency-Track](https://owasp.org/projects/dependency-track) | Libre, analyse de composition logicielle à partir d'une SBOM | Composants vulnérables, obsolètes ou non maintenus |
| [OpenSSF Scorecard](https://ar5iv.labs.arxiv.org/html/2208.03412) (contrôle « Maintained ») | Libre | Santé et maintenance des dépôts open source |
| Signaux d'abandon de [Miller et al. 2025](https://cmustrudel.github.io/papers/icse2025abandonment.pdf) | Méthode reproductible | Abandon explicite ou par inactivité |

### 5.2 Électronique

| Outil / base | Type | Ce qu'il détecte |
|---|---|---|
| [Nexar / Octopart API](https://as.nexar.com/api) | API GraphQL, accès développeur | Statut de cycle de vie, stock, nombre de distributeurs |
| [API DigiKey Product Information](https://developer.digikey.com/products) | API gratuite avec clé développeur | Statut (Active, Obsolete, Last Time Buy, Not For New Designs…) et date de dernière commande ; pas de prévision ([forum DigiKey](https://forum.digikey.com/t/how-to-know-if-a-part-will-be-obsolete-in-the-future-from-the-digikey-api/45339)) |
| [Programme de longévité NXP](https://www.nxp.com/products/nxp-product-information/nxp-product-programs/product-longevity:PRDCT_LONGEVITY_HM) | Liste publique du fabricant | Références garanties 10 ou 15 ans |
| [Z2Data](https://www.z2data.com/products/lifecycle-management/) (intègre AMSYS LCM Client) | Commercial | Prévision de fin de vie, équivalences, DMSMS, conformité |
| [SiliconExpert](https://www.siliconexpert.com/solutions/by-industry/aerospace-defense/) | Commercial | Prévisions DMSMS, alertes GIDEP, contrefaçons |
| Avis J-STD-048 (PCN/PDN) | Flux fabricants | Annonces d'arrêt et dates de dernière commande |
| [MOCA (CALCE)](http://escml.umd.edu/Papers/DSP%20Journal%20Article.pdf) | Académique | Optimisation des dates de refonte de conception |
| [FIDES](https://www.fides-reliability.org/) | Méthode et guide | Prédiction de fiabilité (défaillances) |

### 5.3 Mécanique et données de terrain

| Outil / base | Type | Ce qu'il détecte |
|---|---|---|
| [Open Repair Alliance](https://openrepair.org/open-data/downloads/) (standard [ORDS](https://openrepair.org/open-data/open-standard/)) | Ouvert, CC BY-SA 4.0 | 416 282 tentatives de réparation d'équipements électriques et électroniques, et 203 591 hors EEE |
| [RepairMonitor (Repair Café)](https://dashboard.repairmonitor.org/) | Ouvert, tableau de bord | Produits, marques, pannes, taux de réparation |
| NPRD / NSWC ([Quanterion](https://www.quanterion.com/making-sense-out-of-the-reliability-prediction-business-mil-hdbk-217-bellcore-rdf-2000-prism/)) | Commercial / public | Taux de défaillance des pièces mécaniques |
| [Protocoles JRC](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC114329/jrc114329_task_3_durability_final_v3.0.pdf) | Public | Essais de durabilité et composants critiques |

---

## 6. Lacunes et pistes pour PPC

1. **Grille de diagnostic précoce** : combiner la taxonomie de la section 2 avec la matrice d'attributs de [Sierra-Fontalvo et al. 2024](https://repositori.uji.es/server/api/core/bitstreams/84d52fae-8a56-481f-ab85-010a5a8b40a1/content) pour noter un produit dès la conception, par famille de cause et par domaine (M/E/L).
2. **Outil libre « BOM → risque d'obsolescence »** dans la lignée de l'outil Disassembly Map. Il croiserait trois sources :
   - la nomenclature électronique avec Nexar/Octopart (statut de cycle de vie, nombre de sources) ;
   - la SBOM logicielle avec endoflife.date, OpenSSF Scorecard et les signaux d'abandon ;
   - la nomenclature mécanique avec un repérage des pièces spécifiques ou à source unique et les données ORDS de pannes fréquentes par catégorie.
3. **Liste de bonnes pratiques d'architecture contre l'obsolescence numérique** issues des cas documentés par le [Parlement européen](https://www.europarl.europa.eu/RegData/etudes/STUD/2026/772658/ECTI_STU%282026%29772658_EN.pdf) et [Stanford](https://www-cs.stanford.edu/~jhumphri/documents/you-bought-it-they-bricked-it.pdf) :
   - fonctionnement local sans cloud ;
   - interface ouverte et stable ;
   - clés et firmware transférables en fin de support ;
   - période de support déclarée (exigée par le CRA à partir de décembre 2027, et déjà en France par l'article L111-6).
4. **Base communautaire de l'obsolescence mécanique** : c'est le principal manque identifié. Elle pourrait recenser les pièces standardisées et les pièces spécifiques, les moules, les fournisseurs uniques et les solutions de contournement (impression 3D, pièces équivalentes). Le futur décret français sur les plans d'impression 3D (section 3.4) pourrait l'alimenter.
5. **Visibilité** : présenter ces travaux à [PLATE 2027 (Lund)](https://www.iiiee.lu.se/article/iiiee-host-2027-plate-conference-product-lifetimes-and-sustainability) et se rapprocher de l'IIOM et de l'IMDR (FIDES).
