# Guide PPC : règles d'architecture contre le blocage des produits connectés

Version 0.2, novembre 2026 (sources revérifiées le 6 novembre 2026, voir le [journal de vérification](journal-verification-sources.md)), Association [PPC (Pérennité Programmée Circulaire)](https://www.perennite-programmee-circulaire.org/), document libre (CC BY-SA 4.0)

## Objet

On dit qu'un produit est « bloqué » (*bricked*) lorsqu'il devient inutilisable, ou perd ses fonctions principales, alors que son matériel fonctionne encore. La cause est une décision ou une défaillance hors du produit : un serveur arrêté, une fin de support, une désactivation à distance, un certificat expiré ou un réseau coupé.

Ce guide réunit des **règles d'architecture** que les concepteurs (mécanique, électronique, logiciel) peuvent appliquer dès la conception pour que la durée de vie du produit ne dépende pas de celle de son fabricant ou de ses services. Il complète :

- l'état de l'art PPC sur les causes d'obsolescence ([causes d'obsolescence, état de l'art](causes-obsolescence-etat-de-l-art.md)), familles C, D et I ;
- le radar d'obsolescence PPC ([documentation de l'outil](../outil/README.md)), dont les règles C2, D1 à D6 détectent une partie des risques décrits ici.

## Ce que disent les données

- Une étude réalisée pour le Parlement européen par Visionary Analytics, [« The Discontinuation of Digital Products and Services : Issues at Stake and Possible Solutions » (septembre 2026)](https://www.europarl.europa.eu/RegData/etudes/STUD/2026/772658/ECTI_STU%282026%29772658_EN.pdf), a analysé 83 cas d'arrêt de produits numériques. Elle les classe par cause :
  - arrêt de l'infrastructure serveur : 42 cas (51 %) ;
  - fin de support ou incompatibilité : 20 cas (24 %) ;
  - retrait d'une dépendance technique essentielle qui entraîne une perte de fonction (blocage) : 11 cas (13 %) ;
  - retrait d'une couche pour les développeurs (API, SDK) : 6 cas (7 %) ;
  - retrait d'une licence, d'un droit ou d'une activation : 4 cas (5 %).
- La même étude donne un âge médian de 8 ans à l'arrêt, et 41 % des produits arrêtés avaient moins de 5 ans (18 % entre 0 et 2 ans, 24 % entre 3 et 5 ans). Elle recommande notamment un préavis d'au moins 6 mois et une déclaration de fin de vie standardisée remise avant l'achat (durée de support, préavis, fonctions locales, données, export, remboursement).
- Dans [« You Bought It, They Bricked It: A Call for Reclaiming Local Control »](https://www-cs.stanford.edu/~jhumphri/documents/you-bought-it-they-bricked-it.pdf), Jack Tigar Humphries (Stanford) a reconstitué avec l'aide de l'IA le protocole d'administration des bornes Apple AirPort abandonnées (6 modèles, environ 184 opérations). Il en conclut que les fabricants devraient prévoir le fonctionnement local et publier, en fin de support, les informations nécessaires pour continuer à utiliser le produit.
- Aux États-Unis, la [FTC a examiné 184 produits connectés en 2024](https://www.ftc.gov/news-events/news/press-releases/2024/11/smart-products-surveyed-fail-provide-consumers-information-how-long-companies-will-provide-software) : 88,6 % des pages produits n'indiquaient pas combien de temps le logiciel serait mis à jour.
- En France, fin mars 2026, il restait 4,5 millions de cartes SIM « 2G » ou « 3G/2G », dont 2,4 millions en machine à machine (alarmes, ascenseurs, téléassistance, compteurs), selon l'[observatoire de l'Arcep](https://en.arcep.fr/fileadmin/user_upload/38-26-english-version.pdf). Des coupures locales ont commencé le 31 mars 2026.

Conclusion pour la conception : la première cause de blocage n'est pas technique, c'est la **dépendance d'une fonction à un service que le fabricant peut arrêter**. Les règles ci-dessous visent d'abord à supprimer cette dépendance, puis à préparer la sortie si elle est inévitable.

## Cinq modes de blocage et leurs parades

| Mode de blocage | Exemple documenté | Parade principale (règles) |
|---|---|---|
| Arrêt du serveur ou du cloud | Arrêt du cloud Insteon en 2022 ; les utilisateurs ont pu garder leurs équipements grâce à un pilotage local par [Home Assistant](https://community.home-assistant.io/t/hey-insteon-users/413461) | R1, R2, R3, R12 |
| Fin de support, incompatibilité | Appareils anciens qui n'ont plus fait confiance aux certificats Let's Encrypt après l'[expiration de la racine DST Root CA X3 en septembre 2021](https://letsencrypt.org/docs/dst-root-ca-x3-expiration-september-2021) ([retour d'expérience](https://scotthelme.co.uk/lets-encrypt-root-expiration-post-mortem/)) | R6, R7, R9 |
| Retrait d'une dépendance essentielle (blocage) | Spotify Car Thing : production arrêtée en 2022, appareils désactivés le 9 décembre 2024 ([TechCrunch](https://techcrunch.com/2024/12/09/spotify-car-thing-units-are-officially-disabled/)), puis remis en service par le logiciel communautaire Mira ([TechRadar](https://www.techradar.com/audio/four-years-after-its-untimely-demise-spotify-car-thing-is-back-for-free-and-with-absolutely-no-help-from-the-streaming-giant-itself)) | R5, R11, R12 |
| Retrait de la couche développeur ou de la licence | Applications ou intégrations tierces coupées lors de la fermeture d'une API | R2, R10, R12 |
| Arrêt du réseau | Modules 2G/3G ([Arcep](https://en.arcep.fr/fileadmin/user_upload/38-26-english-version.pdf)) | R8 |

À l'inverse, le cas Pebble montre ce que permet l'ouverture, même tardive. Après l'arrêt des serveurs, la communauté Rebble a maintenu les montres en service avec des serveurs de remplacement, et a lancé une réimplémentation expérimentale du système ([RebbleOS](https://github.com/pebble-dev/RebbleOS)). En janvier 2025, Google a publié le code source de PebbleOS ([blog open source de Google](https://opensource.googleblog.com/2025/01/see-code-that-powered-pebble-smartwatches.html)). Ce code était partiel : il manquait notamment la pile Bluetooth et des pilotes de composants. Il est désormais repris par Core Devices, la société du fondateur de Pebble, sous licence Apache 2.0 ([Core Devices](https://github.com/coredevices)). La leçon : publier tôt et complètement coûte moins cher que reconstituer après coup.

## Règles d'architecture

Chaque règle comprend : l'exigence, sa justification, la manière de la mettre en œuvre et la manière de la vérifier. Le niveau indique la priorité : **essentiel** pour tout produit connecté, **recommandé** pour les autres cas.

### Fonctionnement autonome

**R1 : Fonctions essentielles en local (essentiel).**
Les fonctions qui justifient l'achat (chauffer, éclairer, mesurer, ouvrir, enregistrer) doivent fonctionner sans Internet et sans compte. Le cloud ne doit apporter que des services en plus : accès à distance, historique long, mises à jour.

- Mise en œuvre : logique de commande embarquée dans l'appareil ; réglages accessibles par boutons, interface web locale ou application en réseau local.
- Vérification : couper l'accès Internet pendant 30 jours, puis faire une réinitialisation d'usine sans Internet. Toutes les fonctions essentielles doivent rester disponibles.
- Radar : règle D4 (dépendance cloud sans mode local, exposition 3).

**R2 : Interfaces locales ouvertes et documentées (essentiel).**
L'appareil doit exposer une interface locale stable et documentée publiquement. Exemples : [Matter](https://developers.home.google.com/matter/overview), un standard ouvert pilotable localement, notamment par [Home Assistant](https://www.home-assistant.io/integrations/matter/), ou encore MQTT, HTTP/REST, Modbus.

- Mise en œuvre : préférer un standard d'interopérabilité à un protocole propriétaire ; publier la spécification si le protocole est propre au produit.
- Vérification : un tiers doit pouvoir piloter l'appareil à partir de la seule documentation publique.
- Radar : règle C1 (interface non standard).

**R3 : Dégradation progressive (essentiel).**
Si un service distant manque, le produit doit perdre seulement la fonction concernée, et le signaler. Il ne doit jamais se mettre en défaut global, ni redémarrer en boucle, ni se verrouiller.

- Mise en œuvre : délais d'attente, mode dégradé explicite, aucune « vérification de licence » bloquante au démarrage.
- Vérification : test de panne du serveur, du DNS et du certificat.

**R4 : Appairage et première mise en service sans le cloud (recommandé).**
Un appareil réinitialisé ou revendu doit pouvoir être remis en service sans le serveur du fabricant. Sinon, l'arrêt du service bloque tout le marché de l'occasion.

- Mise en œuvre : appairage local (code QR, Bluetooth, point d'accès temporaire) ; pas d'activation obligatoire en ligne.

### Mises à jour et contrôle

**R5 : Aucune désactivation à distance des fonctions achetées (essentiel).**
Le fabricant ne doit pas pouvoir retirer une fonction déjà vendue par une mise à jour ou une commande à distance. La seule exception est une faille de sécurité, et elle doit être expliquée.

- Contexte réglementaire : en droit européen, le vendeur doit fournir les mises à jour nécessaires pour que le bien reste conforme pendant la durée que le consommateur peut raisonnablement attendre ([directive 2019/771, article 7(3)](https://eur-lex.europa.eu/eli/dir/2019/771/oj)). En France, le code de la consommation impose aussi d'informer sur la durée de fourniture des mises à jour (article L111-6, issu de la loi AGEC) et sur chaque mise à jour ([loi REEN 2021-1485](https://www.vie-publique.fr/loi/278056-loi-15-novembre2021-reen-reduire-empreinte-environnementale-du-numerique)).
- Mise en œuvre : séparer la mise à jour de sécurité de l'évolution fonctionnelle ; l'utilisateur peut refuser une mise à jour qui ne concerne pas la sécurité.
- Vérification : revue de code des commandes distantes ; liste publique des fonctions garanties.

**R6 : Mises à jour robustes, signées et réversibles (essentiel).**
Une mise à jour ratée ne doit pas transformer l'appareil en brique.

- Mise en œuvre : deux partitions A/B, chargeur d'amorçage minimal non modifiable, image signée, retour automatique à la version précédente si le démarrage échoue ([exemple de mise en œuvre](https://www.siliconlogix.it/en/article/secure-ota-firmware-updates-with-rollback-for-embedded-devices)).
- Mise en œuvre complémentaire : mise à jour possible aussi en local (USB, carte SD, réseau local), pas seulement depuis le serveur du fabricant.
- Vérification : couper l'alimentation pendant une mise à jour, puis injecter une image corrompue. L'appareil doit redémarrer sur l'image saine.

**R7 : Durée de support supérieure à la durée de vie visée, et annoncée (essentiel).**
Les briques logicielles (système d'exploitation, langage, bibliothèque cryptographique, pile réseau) doivent être choisies pour que leur fin de vie arrive après la fin de support annoncée du produit.

- Mise en œuvre : versions à support long (LTS) ; nomenclature logicielle (SBOM) tenue à jour ; revue annuelle.
- Contexte réglementaire : selon l'article 13(8) du Cyber Resilience Act, la période de support doit refléter la durée d'utilisation attendue du produit et durer **au moins 5 ans**, sauf si cette durée d'utilisation est plus courte. Elle doit être plus longue si le produit est censé servir plus longtemps. La date de fin (au moins le mois et l'année) doit être indiquée au moment de l'achat (article 13(19)) ([FAQ ORC WG](https://cra.orcwg.org/faq/official/manufacturers/support-period/), [guide de la Commission](https://www.cyberresilienceact.eu/commission-guidance.html)). Les 5 ans sont donc un plancher, pas un objectif. Les obligations de signalement s'appliquent depuis le 11 septembre 2026, les obligations principales à partir du 11 décembre 2027 ([Commission européenne](https://digital-strategy.ec.europa.eu/en/policies/cra-summary)). Pour les smartphones, le [règlement 2023/1670](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32023R1670) impose des mises à jour du système pendant au moins 5 ans après la fin de mise sur le marché, et des pièces de rechange pendant au moins 7 ans.
- Repère : sur les produits suivis par endoflife.date, la durée de support médiane est de 14,1 mois ([OSSeva](https://www.osseva.io/research/open-source-eol-statistics)). Choisir une version LTS est donc décisif.
- Radar : règles D1, D2, D3, D5, D6.

### Connectivité et électronique

**R8 : Connectivité radio remplaçable et pérenne (essentiel pour la connectivité cellulaire).**
Ne pas concevoir de produit neuf en 2G ou 3G. Prévoir que la technologie cellulaire changera pendant la vie du produit.

- Mise en œuvre : module radio sur connecteur, ou carte fille au format standard (M.2, mPCIe) ; pilote isolé derrière une couche d'abstraction ; repli possible par Wi-Fi, Ethernet ou liaison filaire pour les fonctions de sécurité.
- Vérification : changer le module par un module d'une autre génération sans retouche de la carte principale.
- Radar : règle C2 (exposition 3) et règle B1 sur le statut de cycle de vie du module.
- Choix des composants : préférer les références couvertes par un programme de longévité publié par le fabricant. Par exemple, NXP garantit 10 ou 15 ans de disponibilité à partir du lancement pour les produits de sa [liste publique](https://www.nxp.com/products/nxp-product-information/nxp-product-programs/product-longevity:PRDCT_LONGEVITY_HM). Vérifier aussi le statut de cycle de vie chez un distributeur (par exemple le champ « ProductStatus » de l'[API DigiKey](https://developer.digikey.com/products)).

### Sécurité qui ne bloque pas

**R9 : Confiance cryptographique renouvelable (essentiel).**
Le magasin de certificats racines, les clés et les noms de serveurs doivent pouvoir être mis à jour. L'appareil doit aussi rester utilisable localement si la chaîne de confiance expire.

- Mise en œuvre : plusieurs racines de confiance ; mise à jour du magasin de certificats séparée du firmware ; pas d'adresse de serveur figée dans le code ; horloge resynchronisable (une horloge fausse invalide les certificats).
- Leçon : l'[expiration de la racine utilisée par Let's Encrypt en 2021](https://scotthelme.co.uk/lets-encrypt-root-expiration-post-mortem/) a coupé des appareils anciens qui ne pouvaient plus mettre à jour leurs racines.
- Vérification : simuler l'expiration de la racine principale et le déplacement du serveur.

**R10 : Propriété de l'appareil et des données à l'utilisateur (recommandé).**
L'utilisateur doit pouvoir exporter ses données et ses réglages dans un format ouvert. Il doit aussi pouvoir utiliser l'appareil sans compte, ou avec un compte local.

### Plan de fin de vie

**R11 : Déverrouillage en fin de support (essentiel).**
À la fin du support, le propriétaire doit pouvoir installer un autre logiciel.

- Mise en œuvre : déverrouillage du chargeur d'amorçage par l'utilisateur, prévu dès la conception (procédure documentée, sans effacer les clés de sécurité des autres utilisateurs) ; publication des clés ou d'un outil de déverrouillage à la fin du support.
- Contexte réglementaire : en France, la [loi REEN](https://www.vie-publique.fr/loi/278056-loi-15-novembre2021-reen-reduire-empreinte-environnementale-du-numerique) interdit déjà de restreindre, au-delà de 2 ans après l'achat, l'installation des logiciels ou systèmes d'exploitation de son choix. Elle interdit aussi les techniques qui empêchent de restaurer toutes les fonctions d'un appareil réparé ou reconditionné hors des circuits agréés. R11 prolonge ces règles par la conception.
- Exemple : la remise en service du Car Thing a été possible parce que le matériel acceptait un autre logiciel, chargé sans modification permanente ([TechRadar](https://www.techradar.com/audio/four-years-after-its-untimely-demise-spotify-car-thing-is-back-for-free-and-with-absolutely-no-help-from-the-streaming-giant-itself)).

**R12 : Plan de sortie publié et sous séquestre (essentiel).**
Le fabricant doit rédiger dès le lancement un plan qui s'applique si le service s'arrête, que ce soit par décision ou par faillite.

- Contenu du plan :
  - préavis d'au moins 6 mois, comme le recommande l'[étude du Parlement européen](https://www.europarl.europa.eu/RegData/etudes/STUD/2026/772658/ECTI_STU%282026%29772658_EN.pdf) ;
  - publication de la documentation des protocoles et des API ;
  - code du serveur, ou au moins un serveur de remplacement auto-hébergeable ;
  - mise à jour finale qui bascule l'appareil en mode local.
- Mise en œuvre : déposer le code et les clés chez un tiers de séquestre (*escrow*), avec une libération automatique en cas de faillite ; choisir une licence libre pour cette publication.
- Exemples : les serveurs de remplacement et RebbleOS de la communauté Rebble ([GitHub](https://github.com/pebble-dev/RebbleOS)), la publication du code de PebbleOS par Google en 2025 ([Google](https://opensource.googleblog.com/2025/01/see-code-that-powered-pebble-smartwatches.html)), puis sa reprise par [Core Devices](https://github.com/coredevices).

### Réparabilité et information

**R13 : Pas d'appairage logiciel des pièces (essentiel).**
Une pièce de rechange d'origine ou compatible (écran, batterie, capteur, module) ne doit pas être refusée ni bridée par logiciel. On parle d'appairage de pièces, ou *parts pairing* ([synthèse](https://en.wikipedia.org/wiki/Right_to_repair)).

- Mise en œuvre : l'authentification d'une pièce, si elle est nécessaire à la sécurité, ne doit pas conditionner son fonctionnement ; le calibrage doit être faisable par l'utilisateur ou par un réparateur indépendant.
- Contexte : l'article 5(6) de la [directive 2024/1799 sur le droit à la réparation](https://eur-lex.europa.eu/eli/dir/2024/1799/oj) interdit les clauses contractuelles et les techniques matérielles ou logicielles qui entravent la réparation. Cette interdiction vaut **seulement pour les biens listés à l'annexe II** : lave-linge, lave-vaisselle, réfrigérateurs, écrans, aspirateurs, serveurs, téléphones et tablettes, sèche-linge, batteries de moyens de transport légers, matériel de soudage. Elle prévoit des exceptions pour des raisons légitimes et objectives, dont la propriété intellectuelle. Elle protège aussi l'usage de pièces d'occasion, compatibles ou imprimées en 3D par les réparateurs indépendants. Les États doivent l'appliquer au 31 juillet 2026. En France, l'article L441-2 du code de la consommation interdit déjà les techniques, y compris logicielles, qui empêchent la réparation. Enfin, le [règlement batteries 2023/1542](https://eur-lex.europa.eu/eli/reg/2023/1542/oj) (article 11) impose des batteries portables amovibles et remplaçables par l'utilisateur à partir du 18 février 2027, avec des exceptions (appareils utilisés en milieu humide, imagerie médicale, alimentation continue).

**R14 : Information claire à l'achat (recommandé).**
Indiquer sur l'emballage et sur la fiche produit :

- la date de fin de support ;
- la liste des fonctions qui marchent sans Internet ;
- ce qui se passe à l'arrêt du service.

Le Cyber Resilience Act imposera la date de fin de support à l'achat à partir du 11 décembre 2027 ([Commission européenne](https://digital-strategy.ec.europa.eu/en/policies/cra-summary)). En France, l'information sur la durée de fourniture des mises à jour est déjà obligatoire (article L111-6 du code de la consommation). Le constat de la [FTC](https://www.ftc.gov/news-events/news/press-releases/2024/11/smart-products-surveyed-fail-provide-consumers-information-how-long-companies-will-provide-software) montre que, sans obligation, cette information manque presque toujours.

### Dépendances logicielles

**R15 : Dépendances surveillées et remplaçables (recommandé).**
Une partie notable des paquets open source finit par être abandonnée. Selon une [étude ICSE 2025](https://cmustrudel.github.io/papers/icse2025abandonment.pdf), 15 % des 28 100 paquets npm très utilisés étudiés ont été abandonnés entre 2015 et 2020, et seuls 18 % des projets exposés ont retiré la dépendance (en 13,5 mois en moyenne). Les [statistiques d'OSSeva](https://www.osseva.io/research/open-source-eol-statistics) portent sur 486 produits et 9 234 versions suivis par endoflife.date : 79 % des versions sont déjà en fin de vie, et la durée de support médiane est de 14,1 mois, bien moins que la vie d'un produit physique.

- Mise en œuvre : limiter les dépendances ; isoler chaque dépendance derrière une interface ; faire tourner le radar d'obsolescence à chaque version ; garder une copie locale des sources de toutes les dépendances ; croiser la nomenclature logicielle (formats CycloneDX ou SPDX) avec une base de vulnérabilités ouverte comme [OSV.dev](https://osv.dev/).

## Grille de vérification

| # | Question | Oui / Non | Règle |
|---|---|---|---|
| 1 | Toutes les fonctions essentielles marchent-elles 30 jours sans Internet ? | | R1 |
| 2 | L'appareil se remet-il en service après une réinitialisation, sans Internet ni compte ? | | R1, R4 |
| 3 | Une interface locale standard ou documentée est-elle disponible ? | | R2 |
| 4 | La perte du serveur ne coupe-t-elle que les fonctions distantes ? | | R3 |
| 5 | Aucune fonction achetée ne peut-elle être retirée à distance ? | | R5 |
| 6 | Mise à jour A/B signée, avec retour arrière, possible aussi en local ? | | R6 |
| 7 | Fin de vie de chaque brique logicielle après la fin de support annoncée ? | | R7 |
| 8 | Aucun module 2G/3G, et module radio remplaçable ? | | R8 |
| 9 | Racines de confiance et adresses de serveur modifiables ? | | R9 |
| 10 | Données et réglages exportables, compte facultatif ? | | R10 |
| 11 | Chargeur d'amorçage déverrouillable par le propriétaire ? | | R11 |
| 12 | Plan de sortie rédigé, code et clés sous séquestre ? | | R12 |
| 13 | Aucun appairage logiciel bloquant des pièces ? | | R13 |
| 14 | Date de fin de support et fonctionnement hors ligne indiqués à l'achat ? | | R14 |
| 15 | Dépendances listées (SBOM) et analysées par le radar ? | | R15 |

Lecture proposée : toute réponse « non » à une question liée à une règle **essentielle** compte comme un risque de blocage. Le produit ne devrait pas être déclaré « pérenne » au sens PPC tant que ce risque n'est pas levé ou justifié.

## Correspondance avec la réglementation européenne

| Texte | Exigence utile contre le blocage | Règles |
|---|---|---|
| [Cyber Resilience Act](https://digital-strategy.ec.europa.eu/en/policies/cra-summary) | Période de support d'au moins 5 ans (sauf durée d'usage plus courte) et date de fin indiquée à l'achat ; signalement depuis le 11/09/2026, obligations principales le 11/12/2027 | R6, R7, R9, R14 |
| [Directive vente de biens 2019/771](https://eur-lex.europa.eu/eli/dir/2019/771/oj) | Mises à jour nécessaires à la conformité pendant la durée raisonnablement attendue (article 7(3)) | R5, R7 |
| [Règlement smartphones et tablettes 2023/1670](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32023R1670) | Mises à jour du système pendant au moins 5 ans après la fin de mise sur le marché ; pièces de rechange pendant au moins 7 ans ; application le 20/06/2025 | R7, R13 |
| [Règlement batteries 2023/1542](https://eur-lex.europa.eu/eli/reg/2023/1542/oj) | Batteries portables remplaçables par l'utilisateur à partir du 18/02/2027 | R13 |
| [Directive droit à la réparation 2024/1799](https://eur-lex.europa.eu/eli/dir/2024/1799/oj) | Interdiction des obstacles contractuels, matériels et logiciels à la réparation, pour les biens de l'annexe II ; application au 31/07/2026 | R13 |
| [Loi REEN 2021-1485 (France)](https://www.vie-publique.fr/loi/278056-loi-15-novembre2021-reen-reduire-empreinte-environnementale-du-numerique) | Libre choix des logiciels et du système après 2 ans ; pas de blocage des appareils réparés hors circuit agréé ; information sur les mises à jour | R5, R11, R13 |
| Code de la consommation, articles L111-6 et L441-2 (France) | Information sur la durée des mises à jour ; interdiction des techniques, y compris logicielles, qui empêchent la réparation | R13, R14 |

Aucun texte n'oblige encore à maintenir un produit utilisable après l'arrêt de ses services distants. L'[initiative citoyenne européenne « Stop Destroying Videogames »](https://citizens-initiative.europa.eu/document/download/75d642bc-6ff5-4713-b1cf-14f4aaf15869_en?filename=C_2026_4110_EN.pdf) a recueilli 1 294 188 signatures valides sur ce sujet pour les jeux vidéo. Dans sa réponse du 16 juin 2026, la Commission n'a pas proposé de loi : elle envisage un code de conduite volontaire d'ici fin 2026. Les règles R1 à R4, R11 et R12 vont donc au-delà des obligations actuelles : ce sont des engagements volontaires de conception pérenne.

## Coût et arbitrages

- Le fonctionnement local (R1, R2) coûte surtout en conception logicielle. Il peut aussi réduire le coût d'exploitation des serveurs.
- Le double stockage A/B (R6) demande environ deux fois plus de mémoire flash pour le firmware.
- Un module radio remplaçable (R8) prend de la place et ajoute un connecteur. En échange, le produit ne devient pas un déchet à l'arrêt d'un réseau.
- Le déverrouillage et le séquestre (R11, R12) coûtent surtout en organisation et en droit, peu en matériel.

## Pour aller plus loin

- État de l'art PPC : [causes d'obsolescence, état de l'art](causes-obsolescence-etat-de-l-art.md)
- Radar d'obsolescence PPC : [documentation de l'outil](../outil/README.md)
- Taxonomie qui relie attributs de conception et types d'obsolescence : [Sierra-Fontalvo et al., 2024](https://repositori.uji.es/server/api/core/bitstreams/84d52fae-8a56-481f-ab85-010a5a8b40a1/content)

Ce guide est une première version à enrichir par la communauté : retours d'expérience, cas de blocage documentés, nouvelles règles, coûts réels de mise en œuvre.
