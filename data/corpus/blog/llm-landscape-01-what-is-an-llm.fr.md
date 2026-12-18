---
title: "Le paysage des LLM 01 : ce qu’est vraiment un LLM, en mots simples"
summary: Tokens, transformer, pré-entraînement, post-entraînement et les réglages à votre main. Un modèle mental clair de ce qui se passe entre votre prompt et la réponse, avant de faire le tour des modèles eux-mêmes.
date: 2026-10-24
time: 12:00
series: Le paysage des LLM
part: 1
tags: LLM, Fondamentaux, Transformers, Tokens, Entraînement
cover: /blog/llm-landscape-01-what-is-an-llm/cover.fr.jpg
---

> **Le paysage des LLM** est une série en six parties : ce que sont les LLM, qui les fabrique, les types de modèles, l’arabe et le multilingue, comment lire les benchmarks, et comment choisir. Commencez ici, même si vous utilisez des LLM tous les jours.

## Avant la carte, le territoire

De nouveaux modèles arrivent chaque semaine. Les noms changent, les numéros de version s’envolent, et chaque lancement annonce un nouveau record. Facile de s’y perdre.

La bonne nouvelle : sous le bruit, tous les [grands modèles de langage](/fr/glossary/llm) fonctionnent de la même façon. Une fois ce mécanisme compris, chaque lancement devient plus facile à lire. Ouvrons la boîte.

## Il prédit le token suivant. C’est tout. (Et c’est énorme.)

Un LLM fait une seule chose : à partir d’un texte, il prédit la suite, un petit morceau à la fois. Tout le reste (répondre aux questions, écrire du code, appeler des outils) repose sur cette unique compétence.

![De votre texte au token suivant : tokenizer, IDs de tokens, embeddings, transformer, probabilités, choisir un token, l’ajouter et recommencer](/blog/llm-landscape-01-what-is-an-llm/inference.fr.svg)

Suivons le schéma.

**1. Les tokens.** Le modèle ne voit jamais de lettres ni de mots. Un **tokenizer** découpe votre texte en [tokens](/fr/glossary/token) : mots entiers, morceaux de mots, ponctuation. En anglais, un token vaut à peu près trois quarts de mot. « Incroyablement » peut devenir `in`, `croy`, `ablement`. Chaque token reçoit un numéro.

**2. Les embeddings.** Chaque numéro devient une longue liste de nombres, un vecteur. Des sens proches donnent des vecteurs proches. C’est ainsi que des nombres commencent à porter du sens.

**3. Le transformer.** Les vecteurs traversent des dizaines de couches. L’ingrédient clé est l’**attention** : à chaque couche, chaque token regarde les autres et décide lesquels comptent pour lui. Dans « la rive de la banque » ou « le compte en banque », l’attention aide « banque » à regarder le bon voisin. Cette architecture vient de l’article de 2017 *Attention Is All You Need* (Vaswani et al.), et presque tous les LLM l’utilisent encore.

**4. Les probabilités.** À la fin, le modèle donne un score à chaque token de son vocabulaire : « est » 41 %, « était » 22 %, « aide » 9 %, etc.

**5. Choisir, ajouter, recommencer.** Un token est choisi, ajouté au texte, et tout recommence. Une réponse de 500 mots, c’est des centaines de tours de cette boucle. C’est pour ça que les réponses s’affichent mot par mot, et que les réponses longues coûtent plus cher.

### Pourquoi c’est important pour vous

- **Le modèle est un excellent devineur, pas une base de données.** Il produit la suite la plus plausible. Quand le plausible est faux, vous obtenez une [hallucination](/fr/glossary/hallucination). Votre système doit vérifier les faits, pas leur faire confiance.
- **Tout est en tokens.** Prix, limites et vitesse se comptent en tokens. Certaines langues ont besoin de plus de tokens que d’autres pour la même idée (on en reparle dans la partie 4).
- **La [fenêtre de contexte](/fr/glossary/context-window) est tout ce qu’il voit.** Le prompt système, la conversation, les documents, les résultats d’outils et la réponse doivent tenir dans une seule fenêtre, mesurée en tokens. Les grands modèles actuels acceptent de quelques centaines de milliers à environ un million de tokens, mais plus de contexte coûte plus cher et peut noyer la ligne importante.

## Comment un modèle est fabriqué

Si la prédiction est le moteur, l’entraînement est la façon dont il a appris à conduire.

![Comment un modèle est fabriqué : le pré-entraînement sur des milliers de milliards de tokens donne un modèle de base ; le post-entraînement donne un assistant ; puis les réglages d’inférence](/blog/llm-landscape-01-what-is-an-llm/training.fr.svg)

### Étape 1 : le pré-entraînement, d’où vient le savoir

Le modèle lit une énorme masse de texte (pages web, livres, code, articles), mesurée en **milliers de milliards de tokens**, et pratique un seul exercice : prédire le token suivant, vérifier le vrai, ajuster légèrement ses poids. On recommence, pendant des mois, sur des milliers de GPU.

Le résultat est un **modèle de base**. Il sait beaucoup de choses sur la langue, les faits et le code, mais il ne suit pas les instructions. Demandez-lui « Quelle est la capitale de l’Algérie ? » et il peut continuer par « Quelle est la capitale de la Tunisie ? », parce qu’une liste de questions de quiz est une suite plausible.

### Étape 2 : le post-entraînement, d’où viennent les manières

Le post-entraînement transforme le modèle de base en assistant. Beaucoup moins de données, mais choisies avec soin :

- **Instruction tuning (SFT).** Des milliers d’exemples de bonnes réponses à des instructions. Le modèle apprend le format : une question entre, une réponse utile sort.
- **Alignement sur les préférences (RLHF, DPO).** Des personnes (ou des modèles) comparent deux réponses et choisissent la meilleure. Le modèle apprend à préférer les réponses utiles, honnêtes et sûres.
- **Apprentissage par renforcement sur des tâches vérifiables.** En maths et en code, une réponse se vérifie automatiquement. Récompenser les bonnes réponses apprend au modèle à avancer étape par étape. C’est de là que viennent les **modèles de raisonnement** actuels ; la partie 3 en parle.

Cette séparation explique beaucoup de choses. Le **savoir** vient surtout du pré-entraînement, donc un modèle ne connaît pas les événements postérieurs à la collecte de ses données, sa *date de coupure*. Le **comportement** vient du post-entraînement, c’est pourquoi deux modèles construits sur des données proches peuvent sembler très différents à l’usage.

### Étape 3 : l’inférence, les réglages à votre main

Quand vous appelez un modèle, vous ne changez pas ses poids. Vous réglez :

- **La [température](/fr/glossary/temperature).** Basse : précise et reproductible ; haute : plus variée. Basse pour l’extraction et la classification, plus haute pour le brainstorming.
- **Les tokens max.** Une limite de longueur, et donc de coût.
- **Le prompt système.** Le rôle, les règles, le format.
- **Les outils.** Des fonctions que le modèle peut demander à votre code d’exécuter.

Vous voulez changer le comportement plus en profondeur ? Vous pouvez faire du [fine-tuning](/fr/glossary/fine-tuning) sur vos propres exemples, mais essayez d’abord un meilleur prompt et le [RAG](/fr/glossary/rag). C’est moins cher et plus facile à mettre à jour.

## Les idées reçues

- **« Il va chercher l’information. »** Pas par défaut. Il prédit à partir de ce qu’il a appris. La recherche et le RAG, c’est votre système qui les ajoute.
- **« Il se souvient de notre dernière discussion. »** Le modèle n’a aucune mémoire entre deux appels. Les applications ajoutent de la mémoire en remettant les infos passées dans le contexte.
- **« Un grand contexte, il lit tout attentivement. »** Un long contexte aide, mais le modèle peut rater un détail au milieu. Envoyez l’utile, pas tout.
- **« Température 0, il a raison. »** Il est plus reproductible. Reproductiblement faux, c’est toujours faux.

## Votre fiche récap

![Fiche récap : c’est quoi un LLM, tokens, attention, pré-entraînement, post-entraînement, inférence](/blog/llm-landscape-01-what-is-an-llm/recap.fr.jpg)

### Ce que vous avez appris

- Un LLM prédit le token suivant, puis recommence, un token à la fois.
- Le texte devient des tokens, les tokens des vecteurs, et l’attention mêle le contexte à travers les couches.
- Le pré-entraînement sur des milliers de milliards de tokens donne le savoir ; le post-entraînement donne les manières et le raisonnement.
- Vous contrôlez la sortie avec la température, les tokens max, le prompt système et les outils.
- C’est un excellent devineur, pas une base de données : votre système vérifie.

### Exercice

Ouvrez un outil de visualisation de tokenizer (la plupart des fournisseurs en proposent un) et collez la même phrase en anglais, en français et en arabe. Comptez les tokens pour chacune. Gardez les chiffres : vous en aurez besoin dans la partie 4.

## Dans la suite de la série

**Partie 2 : les acteurs.** Qui fabrique ces modèles, ce que « poids ouverts » veut vraiment dire, et pourquoi chaque labo sort trois tailles. Envie de construire tout de suite avec des LLM ? Mon cours [Créer des applications LLM avec le RAG](/fr/courses/llm-apps-with-rag) part exactement de ce modèle mental.
