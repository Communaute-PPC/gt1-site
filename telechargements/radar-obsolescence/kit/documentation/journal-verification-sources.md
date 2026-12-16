# Journal de vérification des sources

Projet PPC : conception pérenne. Vérification faite le 6 novembre 2026 sur l'état de l'art, le guide anti-blocage, le radar d'obsolescence et le dossier PLATE 2027. Document libre (CC BY-SA 4.0).

## Méthode

1. **Liens** : les 88 adresses citées dans les livrables ont été testées. 74 répondaient directement. Les autres étaient bloquées par des protections anti-robots (codes 403, 202 ou 502) ; leur contenu a été lu par un autre moyen.
2. **Contenu** : chaque chiffre, date et obligation juridique cités a été comparé au texte de la source primaire (texte de loi, étude, communiqué officiel), quand elle était accessible.
3. **Statuts** : « confirmé » (la source dit bien ce qui est écrit), « corrigé » (l'affirmation était fausse ou imprécise et a été modifiée), « nuancé » (la formulation allait plus loin que la source), « non vérifiable » (source payante ou inaccessible).

## Corrections apportées

| Source | Affirmation d'origine | Statut | Correction |
|---|---|---|---|
| [Étude pour le Parlement européen, 2026](https://www.europarl.europa.eu/RegData/etudes/STUD/2026/772658/ECTI_STU%282026%29772658_EN.pdf) | « Désactivation délibérée : 13 % » (guide, résumés PLATE) | Corrigé | La catégorie de l'étude est « retrait d'une dépendance technique essentielle entraînant une perte de fonction (bricking) » : 11 cas sur 83. Titre complet et auteurs (Gineikyte-Kanclere, Eggert, Sadauskaite, Visionary Analytics) ajoutés. Lien encodé (les parenthèses cassaient le lien). |
| [Humphries, « You Bought It, They Bricked It »](https://www-cs.stanford.edu/~jhumphri/documents/you-bought-it-they-bricked-it.pdf) | « Des chercheurs de Stanford ont documenté… » (guide) | Nuancé | Un seul auteur. Apport principal : reconstitution du protocole des bornes Apple AirPort avec l'aide de l'IA, et appel à un chemin de fin de vie local. Les exemples Car Thing, Revolv et Wemo cités dans l'état de l'art sont bien dans l'article (confirmé). |
| [Directive 2024/1799](https://eur-lex.europa.eu/eli/dir/2024/1799/oj) | Interdiction générale des obstacles à la réparation | Nuancé | L'article 5(6) ne vaut que pour les biens de l'annexe II. Il prévoit des exceptions (raisons légitimes et objectives, propriété intellectuelle). Application au 31 juillet 2026. |
| Cyber Resilience Act, article 13(8) ([FAQ ORC WG](https://cra.orcwg.org/faq/official/manufacturers/support-period/)) | « 5 ans par défaut » | Corrigé | Le texte dit « au moins 5 ans », sauf si la durée d'utilisation attendue est plus courte. Signalement depuis le 11/09/2026, obligations principales le 11/12/2027 ([Commission](https://digital-strategy.ec.europa.eu/en/policies/cra-summary)). |
| Spotify Car Thing ([TechCrunch](https://techcrunch.com/2024/12/09/spotify-car-thing-units-are-officially-disabled/), [TechRadar](https://www.techradar.com/audio/four-years-after-its-untimely-demise-spotify-car-thing-is-back-for-free-and-with-absolutely-no-help-from-the-streaming-giant-itself)) | « Remis en service avec un firmware libre » | Nuancé | Remise en service par le logiciel communautaire Mira, distribué sur GitHub, sans installation permanente. La licence libre n'est pas établie par la source. Désactivation le 9 décembre 2024. |
| Pebble ([Google](https://opensource.googleblog.com/2025/01/see-code-that-powered-pebble-smartwatches.html), [Core Devices](https://github.com/coredevices)) | « La communauté, puis publication en open source par Core Devices » | Corrigé | Séquence réelle : serveurs de remplacement et RebbleOS (réimplémentation expérimentale) par la communauté ; publication par Google du code de PebbleOS le 27/01/2025, incomplet ; reprise par Core Devices sous Apache 2.0. |
| [ADEME-Arcep, note de synthèse 2022](https://www.arcep.fr/uploads/tx_gspublication/etude-numerique-environnement-ademe-arcep-note-synthese_janv2022.pdf) | Terminaux : « 65 à 92 % » | Corrigé | La synthèse officielle dit 65 à 90 % selon l'indicateur, et 79 % de l'empreinte carbone. Le chiffre de 92 % venait d'une source secondaire. |
| Open Repair Alliance ([téléchargement](https://openrepair.org/open-data/downloads/)) | « Téléchargement après un formulaire » | Nuancé | La page ne montre pas clairement de formulaire obligatoire. Chiffres (416 282 EEE, 203 591 hors EEE, CC BY-SA 4.0) confirmés. |
| IC-Online, octobre 2026 | « La réaffectation des fonderies vers les puces d'IA accélère la fin de vie » | Corrigé | La source ne dit pas cela. Elle parle de fermetures ou conversions de lignes 150 et 200 mm. Elle est aussi signalée comme source commerciale. |
| endoflife.date | Lien vers endoflife.ai | Corrigé | Lien remplacé par [endoflife.date](https://endoflife.date/) (489 produits suivis). |
| Références PLATE (Liu et Zolghadri ; Sierra-Fontalvo et al. ; étude PE) | Titres « to be checked » | Corrigé | Références complètes rédigées (Research in Engineering Design 37, article 9 ; Journal of Cleaner Production 475, 143635). |

## Affirmations confirmées sans changement

| Source | Affirmation confirmée |
|---|---|
| [Règlement 2023/1670](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32023R1670) | Mises à jour du système pendant au moins 5 ans après la fin de mise sur le marché ; application le 20/06/2025 (ajout : pièces de rechange pendant au moins 7 ans) |
| [Règlement 2023/1542](https://eur-lex.europa.eu/eli/reg/2023/1542/oj), article 11 | Batteries portables remplaçables à partir du 18/02/2027, avec exceptions |
| [Arcep, observatoire 2G/3G](https://en.arcep.fr/fileadmin/user_upload/38-26-english-version.pdf) | 4,5 millions de cartes SIM, dont 2,4 millions en M2M ; coupures depuis le 31/03/2026 |
| [Home Assistant, Insteon](https://community.home-assistant.io/t/hey-insteon-users/413461) | Pilotage local après l'arrêt du cloud (avril 2022) |
| [Let's Encrypt](https://letsencrypt.org/docs/dst-root-ca-x3-expiration-september-2021) | Expiration de la racine DST Root CA X3 le 30/09/2021 |
| [Miller et al., ICSE 2025](https://cmustrudel.github.io/papers/icse2025abandonment.pdf) | 15 % de 28 100 paquets abandonnés ; 18 % des projets exposés ont retiré la dépendance, en 13,5 mois en moyenne |
| [OSSeva](https://www.osseva.io/research/open-source-eol-statistics) | 486 produits, 9 234 versions, 79 % en fin de vie, support médian 14,1 mois |
| [Sierra-Fontalvo et al. 2024](https://repositori.uji.es/server/api/core/bitstreams/84d52fae-8a56-481f-ab85-010a5a8b40a1/content) | Tous les scores cités, dont démontabilité 3,35 au maximum |
| [Eionet ETC/WMGE 3/2020](https://www.eionet.europa.eu/etcs/etc-wmge/products/etc-wmge-reports/electronics-and-obsolescence-in-a-circular-economy) | Chiffres smartphones, lave-linge, téléviseurs (les chiffres sur les aspirateurs n'ont pas été revérifiés) |
| [UBA Texte 11/2016](https://www.umweltbundesamt.de/publikationen/einfluss-der-nutzungsdauer-von-produkten-auf-ihre-1) | Pas de cause unique ; baisse de la durée de première utilisation |
| [EE Times, 29/12/2025](https://www.eetimes.com/is-europe-securing-the-wrong-chips/) | Nexperia et exposition de l'automobile européenne aux composants discrets |
| [Z2Data](https://www.z2data.com/insights/understanding-obsolescence-in-the-electronics-industry/) | Refonte entre 20 000 et près de 2 millions de dollars |
| [J-STD-048A](https://www.jedec.org/standards-documents/docs/j-std-048) ; [VDI 2882](https://www.vdi.de/en/home/vdi-standards/details/vdi-2882-obsolescence-management-from-the-perspective-of-users-and-operators) | Décembre 2025, remplace JESD48 ; mai 2018 |
| Code de la consommation L441-2 | Inclut les techniques logicielles |

## Ajouts faits pour l'exhaustivité

| Ajout | Source | Où |
|---|---|---|
| Loi REEN 2021-1485 (libre choix des logiciels après 2 ans, pas de blocage après réparation hors circuit agréé, information sur les mises à jour) | [vie-publique.fr](https://www.vie-publique.fr/loi/278056-loi-15-novembre2021-reen-reduire-empreinte-environnementale-du-numerique) | État de l'art 3.2 et 4 ; guide R5, R11, tableau |
| Article L111-6 (loi AGEC) : information sur la durée des mises à jour | [Assemblée nationale](https://www.assemblee-nationale.fr/dyn/docs/RINFANR5L16B0333.raw) | État de l'art 4 ; guide R5, R14 |
| Directives 2019/770 et 2019/771 (obligation de mise à jour, article 7(3)) | [EUR-Lex](https://eur-lex.europa.eu/eli/dir/2019/771/oj) | État de l'art 4 ; guide R5, tableau |
| Article L111-4 et projet de décret sur les plans d'impression 3D des pièces détachées (15 catégories, modèles mis sur le marché à partir du 1/01/2027) | [Légifrance](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044330854), [notification TRIS](https://technical-regulation-information-system.ec.europa.eu/fr/notification/28004/text/D/FR) | État de l'art 3.4, 4 et 6 |
| Rapport FTC (88,6 % de pages sans durée de support, sur 184 produits) | [FTC](https://www.ftc.gov/news-events/news/press-releases/2024/11/smart-products-surveyed-fail-provide-consumers-information-how-long-companies-will-provide-software) | État de l'art 3.2 ; guide |
| Initiative citoyenne « Stop Destroying Videogames » et réponse de la Commission | [Commission, C(2026) 4110](https://citizens-initiative.europa.eu/document/download/75d642bc-6ff5-4713-b1cf-14f4aaf15869_en?filename=C_2026_4110_EN.pdf) | État de l'art 3.2 ; guide |
| API DigiKey (statut de cycle de vie gratuit avec clé) | [DigiKey](https://developer.digikey.com/products) | État de l'art 5.2 ; guide R8 ; README du radar (piste) |
| Programme de longévité NXP (10 ou 15 ans) | [NXP](https://www.nxp.com/products/nxp-product-information/nxp-product-programs/product-longevity:PRDCT_LONGEVITY_HM) | État de l'art 3.3 et 5.2 ; guide R8 |
| OSV.dev et formats SBOM CycloneDX / SPDX | [OSV.dev](https://osv.dev/) | État de l'art 5.1 ; guide R15 ; README du radar (piste) |
| Norme EN 45554:2020 (réparation, réutilisation, mise à niveau) | [NEN](https://www.nen.nl/en/nen-en-45554-2020-en-270440) | État de l'art 4 |

## Limites restantes

- **Sources payantes non lues** : normes IEC 62402, EN 45552, EN 45554, VDI 2882, J-STD-048A (seules les fiches de présentation ont été lues) ; bases NPRD, Z2Data, SiliconExpert.
- **Connecteur Nexar** : testé le 6 novembre 2026 avec un compte d'évaluation. Deux défauts ont été corrigés : correspondances approchées acceptées à tort, et statut saisi écrasé quand Nexar ne donne pas de statut. Le quota réel de l'application d'évaluation était de 10 pièces, et non de 100 comme l'annonce la page des offres. Voir le README du radar. La version 0.3 du radar ajoute Mouser et DigiKey (gratuits, 1 000 appels par jour), Mouser a été testé seulement avec des réponses simulées d'après sa documentation. **DigiKey a été testé en réel le 6 novembre 2026** (Production App, OAuth 2-legged) : statut « Active » obtenu pour STM32F103C8T6 et EEU-FR1E471, références proches proposées pour ESP32-WROOM-32 et G5LE-1, absence correctement signalée pour les pièces fictives. Les défauts révélés (variables non détectées sans message, recherche exacte sans secours, statuts favorables invisibles, certificats Windows) sont corrigés en version 0.3.4 ; voir le README du radar.
- **Projet de décret impression 3D** : son adoption définitive n'a pas été vérifiée.
- **Programmes de longévité** d'autres fabricants (ST, Microchip, TI) : non vérifiés, donc non cités.
- **Pistes non encore traitées** : rapports de l'US PIRG, bonus réparation français, travaux de Den Hollander (2017), Cooper (2010) et Bakker et al. (2014) lus dans le texte original. Cooper (2010) n'est cité ici que par une source secondaire.
- Les chiffres de l'étude ADEME-Arcep ont été mis à jour depuis (fourchette plus basse selon les travaux récents de l'Arcep) ; la valeur citée reste celle de la synthèse de 2022.
