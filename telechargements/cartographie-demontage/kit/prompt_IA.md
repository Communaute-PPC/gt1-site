# Consignes types pour un assistant IA

Ces consignes aident à préparer les onglets du classeur avec un assistant conversationnel (Claude, Le Chat, ChatGPT, modèle local...).
L'IA prépare un brouillon ; un ingénieur valide chaque ligne, idéalement sur le produit réel.
Ne pas transmettre de données confidentielles d'un fabricant à un service en ligne sans son accord ; un modèle local est une option.
Les règles de saisie font foi dans le classeur (lignes d'aide en tête de chaque onglet) ; les consignes ci-dessous les reprennent pour l'assistant. Joindre le classeur vierge et lui demander de le remplir directement, en vidant les lignes d'exemple.

## 0. Réunir les données

Avant toute consigne : nomenclature avec matériaux, maquette CAO ou photos du produit démonté, gamme d'assemblage, retours SAV ou AMDEC s'il y en a. Sans données de défaillance, l'IA estime : elle doit le dire.

## 1. Nomenclature vers onglet Composants

> Voici la nomenclature exportée de la CAO (CSV joint). Produis un tableau avec les colonnes : Réf., Désignation, Matériau principal, Valeur économique (1 à 3), Impact environnemental (1 à 3), Défaillance (1 à 3), Source de la note.
> Règles : 1 faible, 3 élevé. Impact environnemental 3 pour l'électronique, les multimatériaux, les matériaux rares ou énergivores. Défaillance 3 pour les pièces d'usure ou citées dans les retours SAV joints. Indique « estimation IA » dans Source quand la note n'est pas étayée par une donnée fournie. Regroupe les vis identiques sur une ligne avec leur quantité.
> Réserve la note 3 aux cas nets. Le classeur désigne une pièce comme cible dès qu'un critère vaut 3 ou que la somme atteint 6 : vise au plus 20 % de pièces cibles. Si tu en trouves davantage, revois les notes à la baisse et justifie chaque note 3 en une phrase.

## 2. Gamme de démontage vers onglet Démontage

> À partir de la nomenclature, des photos de démontage et de la gamme d'assemblage jointes, propose la séquence de démontage avec les colonnes : Scénario, N° étape (E1, E2...), Action, Composants libérés (réf.), Étapes prérequises (n°), Mode de démontage (Main, Outil simple, Outil multi-mouvements), Outil, Effort (Faible, Modéré, Élevé), Type de fixation, Nb de fixations, pénalités (manipulation, visibilité réduite, outil spécifique, fixation non réutilisable : Oui ou vide).
> Une étape se termine par le retrait d'une pièce, d'un sous-ensemble ou par un changement d'outil. Saisir ou poser un outil ne constitue pas une étape. Les vis d'une même pièce, ôtées avec le même outil, forment une seule étape : leur nombre va dans Nb de fixations. Indique les prérequis minimaux : seulement ce qui empêche physiquement l'étape. Signale les points incertains dans une colonne Remarque.

## 3. Pistes d'amélioration

> Voici l'onglet Démontage (scénario Actuel), la liste des composants cibles et l'analyse des liaisons critiques. Propose trois reconceptions qui réduisent le nombre d'étapes vers les composants cibles ou suppriment les liaisons de criticité Élevée. Pour chacune : principe, étapes modifiées ou supprimées, effets attendus (coût pièce, temps de production, réparation, environnement), difficulté de reconception. Puis rédige le scénario Amélioré dans le même format de tableau.

## 4. Depuis la CAO

- FreeCAD (atelier Assembly) : l'outil Nomenclature produit un tableau exportable ; une macro Python peut aussi lire l'arbre d'assemblage et écrire directement l'onglet Composants.
- Logiciels commerciaux : exporter la nomenclature en CSV ou Excel, puis appliquer la consigne 1.
- La vue éclatée et l'ordre de l'arbre d'assemblage donnent un premier jet des prérequis, à vérifier : l'arbre reflète la logique de conception, pas toujours l'accessibilité réelle.
- Méthode simple et précoce : ouvrir l'assemblage complet, masquer les pièces une à une dans l'ordre où on les retirerait, et noter chaque geste en parallèle dans l'onglet Démontage. Plus c'est fait tôt dans la conception, plus il est facile de corriger.
