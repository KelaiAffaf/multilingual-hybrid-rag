---
title: "Le paysage des LLM 05 : lire les benchmarks sans se faire avoir"
summary: Ce que mesurent vraiment MMLU-Pro, GPQA, Humanity’s Last Exam, ARC-AGI, SWE-bench, τ-bench et LMArena, les cinq pièges qui rendent les scores trompeurs, et quatre questions à poser avant de croire un graphique de lancement.
date: 2026-10-24
time: 11:20
series: Le paysage des LLM
part: 5
tags: LLM, Benchmarks, Évaluation, Classements
cover: /blog/llm-landscape-05-reading-benchmarks/cover.fr.jpg
---

> Partie 5 du **Paysage des LLM**. La [partie 4](/fr/blog/llm-landscape-04-beyond-english) se terminait sur votre propre jeu de test. Regardons maintenant ceux des autres.

## Chaque lancement arrive avec un graphique

Un nouveau modèle sort, et avec lui un graphique en barres où la nouvelle barre est, surprise, la plus haute. Faut-il y croire ?

Les benchmarks sont utiles. Ce sont des indices, pas des verdicts. Chacun mesure une chose, dans une configuration. Aucun ne mesure votre tâche.

![La carte des benchmarks : connaissances, raisonnement difficile, code, agents et outils, préférence humaine, contexte long](/blog/llm-landscape-05-reading-benchmarks/map.fr.svg)

## La carte des benchmarks

### Connaissances

- **MMLU-Pro.** Des questions à choix multiples dans des dizaines de matières, une version plus difficile du MMLU classique, que les meilleurs modèles avaient saturé.
- **GPQA Diamond.** Des questions de biologie, chimie et physique de niveau doctorat, écrites par des experts pour être « introuvables sur Google ».

### Raisonnement difficile

- **Humanity’s Last Exam (HLE).** Des milliers de questions écrites par des experts de nombreux domaines, conçues pour être à la limite de ce que les modèles savent faire.
- **ARC-AGI.** Des énigmes visuelles où la règle doit être déduite de quelques exemples. Chaque nouvelle version est construite pour que la mémorisation n’aide pas.

### Code

- **SWE-bench** (et son sous-ensemble vérifié **Verified**, plus des variantes plus dures). Corriger de vraies issues de vrais dépôts GitHub ; les tests du dépôt tranchent.
- **Terminal-Bench.** Réaliser de vraies tâches dans un terminal : installer, configurer, déboguer.

### Agents et outils

- **τ-bench.** Des tâches de type service client avec outils et règles. Il a popularisé **pass^k** : les k essais réussissent-ils *tous* ? Un agent qui réussit 90 % du temps par essai ne réussit 5 fois de suite qu’environ 59 % du temps.
- **BrowseComp.** Des faits difficiles à trouver qui demandent une navigation web persévérante.

### Préférence humaine

- **LMArena** (anciennement Chatbot Arena). Des personnes votent à l’aveugle entre deux réponses ; les votes donnent un classement de type Elo. Idéal pour le ressenti général, mais les votants récompensent les réponses longues, assurées et bien mises en forme, d’où l’ajout de contrôles de style.

### Contexte long

- **L’aiguille dans une botte de foin.** On cache un fait dans un énorme document et on le demande. La plupart des modèles réussissent, donc le signal est faible.
- **RULER, MRCR et compagnie.** Des tests plus durs où le modèle doit *utiliser* de nombreux éléments dispersés dans le contexte, pas seulement en trouver un.

## Pourquoi un score peut tromper

![Cinq pièges : contamination, saturation, harness maison, meilleur essai, sans prix ; quatre questions ; et votre propre éval](/blog/llm-landscape-05-reading-benchmarks/traps.fr.svg)

**1. La contamination.** Les questions de benchmarks fuitent sur le web et dans les données d’entraînement. Le modèle peut se souvenir des réponses au lieu de résoudre les problèmes. C’est pourquoi les benchmarks récents gardent leurs tests privés ou les renouvellent.

**2. La saturation.** Quand tous les meilleurs modèles dépassent 90 %, deux points d’écart, c’est surtout du bruit.

**3. Le harness du fournisseur.** Les scores d’agents et de code dépendent beaucoup des prompts, outils, nouveaux essais et limites de temps autour du modèle. Un harness maison peut ajouter beaucoup de points. Le vôtre est différent.

**4. Le meilleur essai.** Un seul essai chanceux, ou le meilleur de plusieurs, présenté comme « le score ». Cherchez le nombre d’essais et la dispersion.

**5. Sans prix.** Un score sans coût ni latence, c’est la moitié de l’histoire. Un modèle meilleur de 2 points pour 10 fois le prix est rarement le bon choix.

## Quatre questions avant de croire un graphique

1. **Qui l’a lancé ?** Le fournisseur, ou un groupe indépendant ?
2. **Quel harness ?** Les mêmes prompts et outils pour chaque modèle ?
3. **Combien d’essais ?** Un seul, ou une moyenne avec marges d’erreur ?
4. **À quel coût ?** Prix et latence par tâche.

Les évaluateurs indépendants (groupes académiques, Artificial Analysis, Epoch AI, et les classements des mainteneurs de benchmarks) donnent un deuxième avis utile.

## Puis faites confiance à votre propre éval

Le meilleur benchmark est celui construit à partir de votre produit :

- **20 à 50 vraies tâches** avec des résultats attendus clairs.
- **Plusieurs essais par tâche**, parce que les modèles ne sont pas déterministes.
- **Coût et latence** notés à côté de la qualité.
- **Relancer à chaque changement :** nouveau modèle, nouveau prompt, nouvel outil.

Il faut un après-midi pour démarrer, et chaque future question « faut-il passer au nouveau modèle ? » devient l’affaire de 30 minutes au lieu d’une semaine de débat.

## Les erreurs fréquentes

- **Prendre le n° 1 du classement.** Il peut être lent, cher, ou faible dans votre langue.
- **Comparer des chiffres issus de configurations différentes.** Même harness, sinon ce n’est pas une comparaison.
- **Ignorer la variance.** Un seul essai ne prouve rien.
- **Ne jamais retester.** Les fournisseurs mettent à jour les modèles sous le même nom. Votre jeu d’éval le détecte.

## Votre fiche récap

![Fiche récap : lire les benchmarks, savoir, code, agents, arena, pièges, votre propre éval](/blog/llm-landscape-05-reading-benchmarks/recap.fr.jpg)

### Ce que vous avez appris

- Chaque benchmark mesure une chose : savoir, raisonnement, code, agents, préférence, contexte long.
- La contamination et la saturation gonflent ou écrasent les scores.
- Les scores d’agents et de code dépendent du harness autour du modèle.
- Demandez : qui, quel harness, combien d’essais, à quel coût ?
- Votre jeu de 20 à 50 vraies tâches vaut mieux que n’importe quel classement pour décider.

### Exercice

Prenez le dernier graphique de lancement que vous avez vu. Répondez aux quatre questions pour un des benchmarks. Si vous ne pouvez pas répondre à au moins trois, traitez le graphique comme du marketing, puis lancez votre propre jeu de test.

## Pour aller plus loin

Je détaille l’évaluation des agents dans [Patterns agentiques 06 : évaluer le chemin, puis livrer](/fr/blog/agentic-patterns-06-evaluate-and-ship), et vous construisez une suite d’évals complète dans mon cours [Agents IA : construire et évaluer](/fr/courses/ai-agents-build-and-evaluate).

**Dans la suite de la série, la dernière partie :** choisir le bon modèle pour votre projet, en quatre questions.
