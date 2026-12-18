---
title: "Le paysage des LLM 03 : les types de modèles, du raisonnement aux embeddings"
summary: Modèles de raisonnement, petits modèles locaux, multimodal, embeddings, rerankers, modèles de code et de voix, et l’astuce mixture of experts derrière les géants actuels. Choisissez le type de modèle avant la marque.
date: 2026-10-24
time: 11:40
series: Le paysage des LLM
part: 3
tags: LLM, Modèles de raisonnement, Embeddings, Multimodal, Mixture of Experts
cover: /blog/llm-landscape-03-kinds-of-models/cover.fr.jpg
---

> Partie 3 du **Paysage des LLM**. La [partie 2](/fr/blog/llm-landscape-02-the-players) a présenté qui fabrique les modèles. Maintenant : quels types de modèles ils fabriquent.

## Une boîte à outils, pas un seul marteau

Quand on dit « un LLM », on imagine souvent un chatbot. Dans un vrai système, vous combinez plusieurs types de modèles, chacun avec son métier. Une bonne application RAG, par exemple, peut utiliser un modèle d’embeddings pour chercher, un reranker pour trier et un modèle de chat pour répondre.

![Huit types de modèles : raisonnement, petit et local, multimodal, embedding, code, voix, reranker et génération d’images](/blog/llm-landscape-03-kinds-of-models/kinds.fr.svg)

## 1. Les modèles de raisonnement

**Ce qu’ils font.** Ils « réfléchissent » avant de répondre : ils génèrent une chaîne d’étapes intermédiaires (planifier, essayer, vérifier), puis seulement la réponse finale. o1 d’OpenAI (2024) a popularisé l’idée, et DeepSeek-R1 (début 2025) a montré qu’on pouvait l’entraîner par renforcement sur des tâches vérifiables et la publier ouvertement. Aujourd’hui, la plupart des familles frontière proposent un mode réflexion ou un budget de réflexion.

**Quand les utiliser.** Maths, code complexe, planification en plusieurs étapes, analyses difficiles.

**Le piège.** Les tokens de réflexion sont des tokens : vous les payez, et vous les attendez. N’envoyez pas un modèle de raisonnement trier des mails.

## 2. Les petits modèles et modèles locaux

**Ce qu’ils font.** Des modèles d’environ un à quelques dizaines de milliards de paramètres. Ils tournent sur un portable, un téléphone ou un seul GPU. Des outils comme Ollama et llama.cpp permettent de les lancer en local en une ligne de commande.

**Quand les utiliser.** Données privées qui ne doivent pas quitter l’appareil, applis hors ligne, tâches simples à gros volume (classer, extraire, router) et faible latence.

**Le piège.** Moins de savoir et un raisonnement plus faible. Donnez-leur des tâches ciblées et un bon contexte.

## 3. Les modèles multimodaux

**Ce qu’ils font.** Ils acceptent des images, de l’audio, des PDF ou de la vidéo en plus du texte. La plupart des modèles frontière sont désormais multimodaux par défaut.

**Quand les utiliser.** Lire des documents scannés, des graphiques, des captures d’écran, des factures ; décrire des images ; interfaces vocales.

**Le piège.** Images et audio deviennent aussi des tokens, et ça monte vite. Testez la précision sur *vos* documents : un PDF propre et la photo d’un formulaire tamponné, ce n’est pas la même tâche.

## 4. Les modèles d’embeddings

**Ce qu’ils font.** Ils transforment du texte (ou des images) en vecteur, une liste de nombres qui capture le sens. Les sens proches atterrissent près les uns des autres. Voir [embeddings](/fr/glossary/embedding) dans le glossaire.

**Quand les utiliser.** Recherche sémantique, RAG, regroupement, dédoublonnage, recommandations. Stockez les vecteurs dans une [base vectorielle](/fr/glossary/vector-database).

**Le piège.** Choisissez-en un qui est bon dans vos langues, et recalculez tout si vous changez de modèle : les vecteurs de deux modèles d’embeddings ne se mélangent pas.

## 5. Les rerankers

**Ce qu’ils font.** Pour une question et 50 passages candidats, un reranker note chaque paire et place les meilleurs en haut. Plus lent que les embeddings, mais plus précis.

**Quand les utiliser.** Entre la recherche et la génération dans un RAG. C’est souvent le gain de qualité le moins cher.

## 6. Les modèles de code

**Ce qu’ils font.** Des modèles entraînés sur du code pour écrire, expliquer et corriger des programmes. Les agents de code ajoutent des outils : lancer les tests, lire l’erreur, recommencer.

**Quand les utiliser.** Assistants de code, revue de code, migrations. Mesurez-les sur de vrais dépôts, pas sur des fonctions jouets (plus de détails dans la partie 5).

## 7. Les modèles de voix

**Ce qu’ils font.** Voix vers texte (transcription) et texte vers voix (synthèse). Certains nouveaux modèles traitent la voix directement, de bout en bout.

**Le piège.** Accents et dialectes comptent énormément. Testez avec les vraies voix de vos utilisateurs.

## 8. La génération d’images

Les générateurs d’images utilisent surtout la **diffusion**, une technologie différente des LLM : ils partent du bruit et l’affinent jusqu’à une image. Ils sont souvent associés à un LLM qui écrit ou réécrit le prompt. Bon à savoir quand quelqu’un appelle tout « un LLM ».

## Dans les grands modèles actuels

Deux idées expliquent beaucoup de lancements récents.

![Dense contre mixture of experts, et comment les modèles de raisonnement dépensent des tokens de réflexion avant de répondre](/blog/llm-landscape-03-kinds-of-models/moe.fr.svg)

### Mixture of experts (MoE)

Dans un modèle **dense** classique, tous les poids travaillent sur chaque token. Dans un modèle **mixture of experts**, les couches sont découpées en nombreux « experts », et un petit **routeur** envoie chaque token vers quelques-uns seulement.

C’est pour ça que les fiches de modèles affichent deux chiffres : les **paramètres totaux** (tous les experts, souvent des centaines de milliards ou plus) et les **paramètres actifs** (ceux utilisés par token, bien moins nombreux). Un modèle avec mille milliards de paramètres au total et quelques dizaines de milliards actifs peut savoir autant qu’un géant, pour un coût proche d’un modèle moyen.

**Ce que ça change pour vous :** les paramètres actifs déterminent la vitesse et le coût par token ; les paramètres totaux, la mémoire nécessaire pour l’héberger. Auto-héberger un grand MoE demande toujours beaucoup de mémoire GPU.

### Les budgets de réflexion

Les modèles de raisonnement vous laissent échanger coût et latence contre qualité : un budget de réflexion plus grand donne souvent de meilleures réponses sur les problèmes durs, et gaspille de l’argent sur les faciles. Beaucoup d’API permettent de régler l’effort à chaque requête. Servez-vous-en.

## Les erreurs fréquentes

- **Un modèle pour tout.** Des embeddings pour chercher, un petit modèle pour router, un modèle fort pour l’étape difficile.
- **La réflexion activée par défaut.** Activez-la là où vos évals montrent qu’elle aide.
- **Juger un modèle à ses paramètres totaux.** Regardez les paramètres actifs, les résultats sur votre tâche et le prix.
- **Mélanger les modèles d’embeddings.** Un index, un modèle d’embeddings.

## Votre fiche récap

![Fiche récap : types de modèles, raisonnement, petit, multimodal, embedding, code, MoE](/blog/llm-landscape-03-kinds-of-models/recap.fr.jpg)

### Ce que vous avez appris

- Les modèles de raisonnement réfléchissent avant de répondre ; la réflexion se paie.
- Les petits modèles tournent en local et gèrent les tâches ciblées à gros volume.
- Les modèles multimodaux lisent images, audio et documents ; testez sur vos vrais fichiers.
- Les embeddings font la recherche ; les rerankers trient les résultats.
- Mixture of experts : paramètres totaux ≠ paramètres actifs.

### Exercice

Dessinez votre fonctionnalité IA actuelle ou prévue sous forme de boîtes. Pour chaque boîte, écrivez le *type* de modèle nécessaire (chat, raisonnement, petit, embedding, reranker, voix). Si le même gros modèle est dans toutes les boîtes, trouvez une boîte qu’un modèle plus petit ou différent pourrait prendre.

## Dans la suite de la série

**Partie 4 : au-delà de l’anglais.** Pourquoi l’arabe et ses dialectes sont plus difficiles pour les LLM, les modèles pensés pour l’arabe, et comment tester dans la langue que vos utilisateurs écrivent vraiment.
